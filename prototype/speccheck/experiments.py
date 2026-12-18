"""Comandi sperimentali di benchmark (retrieval ibrido e diagnosi NLI).

Servono a misurare gli algoritmi di confronto sul golden dataset; il flusso
di prodotto è ``verify-uc-req``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .compare.entailment import TransformersNliScorer
from .compare.trace import analyze_use_case, evaluate_statuses
from .compare.verify import (
    StemmedBM25,
    effective_requirement_text,
    scope_requirements_for_uc,
    strip_extension_preamble,
)
from .ingest.requirements_markdown import load_requirements
from .retrieve.bm25 import tokenize
from .retrieve.hybrid import HybridRetriever, SentenceTransformerEncoder


def read_jsonl(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _uc_fragments(uc: dict) -> list[dict[str, str]]:
    fragments = [{"source": "name", "text": uc["name"]}]
    for actor in uc["actors"]["primary"] + uc["actors"]["secondary"]:
        fragments.append({"source": "actor", "text": actor})
    for step in uc["main_flow"]:
        fragments.append({"source": f"S{step['step']:02d}", "text": step["action"]})
    for alternative in uc["alternatives"]:
        fragments.append({"source": alternative["id"], "text": alternative["condition"]})
    for precondition in uc["preconditions"]:
        fragments.append({"source": "precondition", "text": precondition})
    for postcondition in uc["postconditions"]:
        fragments.append({"source": "postcondition", "text": postcondition})
    for quality in uc["quality_reqs"]:
        fragments.append({"source": quality["id"], "text": quality["constraint"]})
    return fragments


def _evaluate_requirement_retrieval(
    rows: list[dict], k: int, corpus_size: int
) -> dict | None:
    eligible = [row for row in rows if row["gold_requirement_ids"]]
    if not eligible:
        return None

    precision = recall = reciprocal_rank = 0.0
    hit_at_k = 0
    denominator = min(k, corpus_size)
    for row in eligible:
        ranked = [candidate["id"] for candidate in row["candidates"][:k]]
        gold = set(row["gold_requirement_ids"])
        hits = len(set(ranked) & gold)
        precision += hits / denominator
        recall += hits / len(gold)
        hit_at_k += int(hits > 0)
        reciprocal_rank += next(
            (1 / position for position, identifier in enumerate(ranked, 1) if identifier in gold),
            0.0,
        )
    count = len(eligible)
    return {
        "evaluated_use_cases": count,
        "precision_at_k": round(precision / count, 4),
        "recall_at_k": round(recall / count, 4),
        "mrr": round(reciprocal_rank / count, 4),
        "hit_at_k": round(hit_at_k / count, 4),
    }


def cmd_compare_uc_req(args: argparse.Namespace) -> int:
    requirements = load_requirements(Path(args.requirements))
    encoder = SentenceTransformerEncoder(args.semantic_model) if args.semantic_model else None
    retriever = HybridRetriever(
        [requirement.id for requirement in requirements],
        [requirement.document for requirement in requirements],
        encoder=encoder,
        lexical_weight=args.lexical_weight,
    )

    use_cases = read_jsonl(Path(args.input))
    requirement_by_id = {requirement.id: requirement for requirement in requirements}
    truth_by_id: dict[str, dict] = {}
    missing_requirements: set[str] = set()
    if args.truth:
        truth = json.loads(Path(args.truth).read_text(encoding="utf-8-sig"))
        truth_by_id = {row["uc_id"]: row for row in truth["use_cases"]}
        input_ids = {uc["id"] for uc in use_cases}
        missing_use_cases = set(truth_by_id) - input_ids
        if missing_use_cases:
            raise ValueError(
                "Ground truth contiene UC assenti dall'input: "
                + ", ".join(sorted(missing_use_cases))
            )
        missing_requirements = {
            requirement_id
            for row in truth_by_id.values()
            for requirement_id in row.get(args.truth_field, [])
            if requirement_id not in requirement_by_id
        }
        use_cases = [uc for uc in use_cases if uc["id"] in truth_by_id]

    if args.truth and missing_requirements:
        raise ValueError(
            "Ground truth contiene requisiti assenti dalla specifica: "
            + ", ".join(sorted(missing_requirements))
        )
    report_rows = []
    for uc in use_cases:
        fragments = _uc_fragments(uc)
        query = " ".join(fragment["text"] for fragment in fragments)
        ranked = retriever.rank(query, args.k)
        truth_row = truth_by_id.get(uc["id"], {})
        gold_ids = truth_row.get(args.truth_field, [])
        candidates = []
        for candidate in ranked:
            requirement = requirement_by_id[str(candidate["id"])]
            matched_terms = sorted(
                set(tokenize(query)) & set(tokenize(requirement.document))
            )
            candidates.append(
                {
                    "id": requirement.id,
                    "title": requirement.title,
                    "score": round(float(candidate["score"]), 6),
                    "bm25_score": round(float(candidate["bm25_score"]), 6),
                    "semantic_score": (
                        round(float(candidate["semantic_score"]), 6)
                        if "semantic_score" in candidate
                        else None
                    ),
                    "matched_terms": matched_terms,
                    "evidence": {
                        "use_case_fragments": fragments,
                        "requirement_text": requirement.text,
                    },
                }
            )
        report_row = {
            "uc_id": uc["id"],
            "uc_name": uc["name"],
            "candidates": candidates,
        }
        if truth_row:
            report_row["gold_requirement_ids"] = gold_ids
            report_row["expected_status"] = truth_row.get(
                "expected_clean_status"
                if args.truth_field == "matched_reqs_clean"
                else "expected_anomalous_status"
            )
        report_rows.append(report_row)

    result = {
        "analysis_only": True,
        "config": {
            "retrieval": "bm25+embeddings" if encoder else "bm25",
            "semantic_model": args.semantic_model,
            "lexical_weight": args.lexical_weight if encoder else 1.0,
            "k": args.k,
        },
        "metrics": _evaluate_requirement_retrieval(
            report_rows, args.k, len(requirements)
        )
        if args.truth
        else None,
        "use_cases": report_rows,
    }
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"metrics": result["metrics"], "out": str(output)}, ensure_ascii=False, indent=2))
    return 0


def cmd_diagnose_uc_req(args: argparse.Namespace) -> int:
    requirements = load_requirements(Path(args.requirements))
    encoder = SentenceTransformerEncoder(args.semantic_model) if args.semantic_model else None
    retriever = HybridRetriever(
        [requirement.id for requirement in requirements],
        [requirement.document for requirement in requirements],
        encoder=encoder,
        lexical_weight=args.lexical_weight,
    )
    scorer = TransformersNliScorer(
        args.nli_model,
        local_files_only=args.local_files_only,
        batch_size=args.batch_size,
        device=args.device,
    )
    print(
        f"[diagnose-uc-req] NLI device: {scorer.device}",
        file=sys.stderr,
        flush=True,
    )

    use_cases = read_jsonl(Path(args.input))
    truth_by_id: dict[str, dict] = {}
    if args.truth:
        truth = json.loads(Path(args.truth).read_text(encoding="utf-8-sig"))
        truth_by_id = {row["uc_id"]: row for row in truth["use_cases"]}
        input_ids = {uc["id"] for uc in use_cases}
        missing_use_cases = set(truth_by_id) - input_ids
        if missing_use_cases:
            raise ValueError(
                "Ground truth contiene UC assenti dall'input: "
                + ", ".join(sorted(missing_use_cases))
            )
        use_cases = [uc for uc in use_cases if uc["id"] in truth_by_id]

    expected_status_key = (
        "expected_clean_status"
        if args.truth_field == "matched_reqs_clean"
        else "expected_anomalous_status"
    )
    scope_bm25 = StemmedBM25(
        [
            f"{req.title} {strip_extension_preamble(effective_requirement_text(req.text))}"
            for req in requirements
        ]
    )
    report_rows = []
    for index, uc in enumerate(use_cases, start=1):
        print(
            f"[diagnose-uc-req] {index}/{len(use_cases)} {uc['id']}: analisi in corso",
            file=sys.stderr,
            flush=True,
        )
        scoped, _ = scope_requirements_for_uc(uc, requirements, scope_bm25)
        scoped_ids = {item.requirement.id for item in scoped}
        analysis = analyze_use_case(
            uc,
            requirements,
            retriever,
            scorer,
            candidate_k=args.candidate_k,
            threshold=args.threshold,
            scoped_requirement_ids=scoped_ids,
        )
        print(
            f"[diagnose-uc-req] {index}/{len(use_cases)} {uc['id']}: "
            f"{analysis['summary']['obligations']} obblighi, esito {analysis['status']}",
            file=sys.stderr,
            flush=True,
        )
        truth_row = truth_by_id.get(uc["id"])
        if truth_row is not None:
            analysis["expected_status"] = truth_row[expected_status_key]
            analysis["gold_requirement_ids"] = truth_row[args.truth_field]
            analysis["injected_defects"] = truth_row.get("injected_defects", [])
        report_rows.append(analysis)

    result = {
        "analysis_only": True,
        "config": {
            "retrieval": "bm25+embeddings" if encoder else "bm25",
            "semantic_model": args.semantic_model,
            "nli_model": args.nli_model,
            "device": scorer.device,
            "threshold": args.threshold,
            "candidate_k": args.candidate_k,
            "batch_size": args.batch_size,
            "local_files_only": args.local_files_only,
        },
        "metrics": evaluate_statuses(report_rows) if args.truth else None,
        "use_cases": report_rows,
        "limitations": [
            "Gli esiti sono suggerimenti basati su NLI, non una verifica formale.",
            "Un esito MISSING indica assenza di evidenza nei candidati recuperati, non prova di assenza nella specifica.",
            "Ogni risultato richiede revisione umana.",
        ],
    }
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {"metrics": result["metrics"], "out": str(output)},
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def register(sub) -> None:
    compare = sub.add_parser("compare-uc-req", help="[sperimentale] Retrieval UC -> requisiti con metriche")
    compare.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    compare.add_argument(
        "--requirements",
        default="dataset/eanci/benchmark/dev_requirements_clean.md",
    )
    compare.add_argument(
        "--truth",
        default=None,
        help="Ground truth JSON opzionale; se impostato, analizza solo gli UC annotati.",
    )
    compare.add_argument(
        "--truth-field",
        choices=("matched_reqs_clean", "matched_reqs_anomalous"),
        default="matched_reqs_clean",
    )
    compare.add_argument("--semantic-model", default=None)
    compare.add_argument("--lexical-weight", type=float, default=0.5)
    compare.add_argument("--k", type=int, default=5)
    compare.add_argument("--out", default="bench/uc_req_report.json")
    compare.set_defaults(func=cmd_compare_uc_req)

    diagnose = sub.add_parser("diagnose-uc-req", help="[sperimentale] Diagnosi NLI per obbligo")
    diagnose.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    diagnose.add_argument(
        "--requirements",
        default="dataset/eanci/benchmark/dev_requirements_clean.md",
    )
    diagnose.add_argument(
        "--truth",
        default=None,
        help="Ground truth JSON opzionale per valutare la classificazione.",
    )
    diagnose.add_argument(
        "--truth-field",
        choices=("matched_reqs_clean", "matched_reqs_anomalous"),
        default="matched_reqs_clean",
    )
    diagnose.add_argument("--nli-model", required=True)
    diagnose.add_argument("--semantic-model", default=None)
    diagnose.add_argument(
        "--device",
        choices=("auto", "cpu", "cuda"),
        default="auto",
        help="auto usa CUDA se disponibile; altrimenti CPU.",
    )
    diagnose.add_argument("--local-files-only", action="store_true")
    diagnose.add_argument("--lexical-weight", type=float, default=0.5)
    diagnose.add_argument("--candidate-k", type=int, default=5)
    diagnose.add_argument("--threshold", type=float, default=0.7)
    diagnose.add_argument("--batch-size", type=int, default=16)
    diagnose.add_argument("--out", default="bench/uc_req_diagnosis.json")
    diagnose.set_defaults(func=cmd_diagnose_uc_req)

