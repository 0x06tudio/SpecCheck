"""Comandi sperimentali sugli algoritmi semantici (retrieval ibrido e diagnosi NLI).

* ``compare-uc-req``: per ogni UC classifica i requisiti candidati con BM25 ed
  eventualmente embedding, e ne misura la qualità rispetto a una ground truth;
* ``diagnose-uc-req``: per ogni obbligo dell'UC valuta i candidati con un
  modello NLI (supporto, contraddizione, assenza).

Servono a misurare gli algoritmi sui benchmark dei toy project; il flusso di
prodotto è ``verify-uc-req``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .compare.entailment import TransformersNliScorer
from .compare.ground_truth import check_covers_input, load_truth
from .compare.trace import analyze_use_case, evaluate_statuses
from .compare.verify import (
    StemmedBM25,
    effective_requirement_text,
    scope_requirements_for_uc,
    strip_extension_preamble,
)
from .ingest.diagrams import load_model
from .ingest.requirements_markdown import load_requirements
from .retrieve.bm25 import tokenize
from .retrieve.hybrid import HybridRetriever, SentenceTransformerEncoder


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

    use_cases = load_model(Path(args.input)).records
    requirement_by_id = {requirement.id: requirement for requirement in requirements}
    truth_by_id: dict[str, dict] = {}
    missing_requirements: set[str] = set()
    if args.truth:
        truth_by_id = load_truth(Path(args.truth), args.truth_variant)
        check_covers_input(truth_by_id, {uc["id"] for uc in use_cases})
        missing_requirements = {
            requirement_id
            for row in truth_by_id.values()
            for requirement_id in row["gold_requirement_ids"]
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
        gold_ids = truth_row.get("gold_requirement_ids", [])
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
            report_row["expected_status"] = truth_row["expected_status"]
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
    _write_report(result, args.out)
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

    use_cases = load_model(Path(args.input)).records
    truth_by_id: dict[str, dict] = {}
    if args.truth:
        truth_by_id = load_truth(Path(args.truth), args.truth_variant)
        check_covers_input(truth_by_id, {uc["id"] for uc in use_cases})
        use_cases = [uc for uc in use_cases if uc["id"] in truth_by_id]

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
            analysis["expected_status"] = truth_row["expected_status"]
            analysis["gold_requirement_ids"] = truth_row["gold_requirement_ids"]
            analysis["defects"] = truth_row["defects"]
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
    _write_report(result, args.out)
    return 0


def _write_report(result: dict, out: str | None) -> None:
    """Salva il report completo (se richiesto) e stampa le metriche."""
    if out:
        output = Path(out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"metrics": result["metrics"], "out": out}, ensure_ascii=False, indent=2))


def register(sub) -> None:
    def common(name: str, func, help_text: str) -> argparse.ArgumentParser:
        item = sub.add_parser(name, help=help_text)
        item.add_argument("--input", required=True, help="Sorgente UC: .jsonl, .mmd, .puml, .xmi, .md o cartella")
        item.add_argument("--requirements", required=True, help="File o cartella Markdown dei requisiti")
        item.add_argument("--truth", default=None, help="Ground truth JSON: analizza solo gli UC annotati")
        item.add_argument("--truth-variant", default="healthy", help="Variante della ground truth")
        item.add_argument("--semantic-model", default=None, help="Modello di embedding (opzionale)")
        item.add_argument("--lexical-weight", type=float, default=0.5)
        item.add_argument("--out", default=None, help="Salva il report completo in JSON")
        item.set_defaults(func=func)
        return item

    compare = common("compare-uc-req", cmd_compare_uc_req, "[sperimentale] Retrieval UC -> requisiti con metriche")
    compare.add_argument("--k", type=int, default=5)

    diagnose = common("diagnose-uc-req", cmd_diagnose_uc_req, "[sperimentale] Diagnosi NLI per obbligo")
    diagnose.add_argument("--nli-model", required=True)
    diagnose.add_argument(
        "--device", choices=("auto", "cpu", "cuda"), default="auto",
        help="auto usa CUDA se disponibile; altrimenti CPU.",
    )
    diagnose.add_argument("--local-files-only", action="store_true")
    diagnose.add_argument("--candidate-k", type=int, default=5)
    diagnose.add_argument("--threshold", type=float, default=0.7)
    diagnose.add_argument("--batch-size", type=int, default=16)
