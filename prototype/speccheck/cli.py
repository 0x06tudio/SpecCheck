"""CLI del prototipo: ingest -> normalize -> validate -> derive -> links -> split."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from .dataset.links import parse_answer_csv, parse_links, split_linked
from .compare.entailment import TransformersNliScorer
from .compare.trace import analyze_use_case, evaluate_statuses
from .compare.verify import (
    StemmedBM25,
    effective_requirement_text,
    scope_requirements_for_uc,
    strip_extension_preamble,
    verify_traceability,
)
from .ingest.diagrams import load_use_cases_from_source
from .ingest.rtf import assert_clean, to_text
from .ingest.requirements_markdown import load_requirements
from .normalize.derive import derive
from .normalize.extract import build_uc, extract_uc_relations, make_id
from .normalize.sections import split_sections
from .report.dashboard import render_terminal_dashboard
from .retrieve.bm25 import tokenize
from .retrieve.hybrid import HybridRetriever, SentenceTransformerEncoder


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8-sig")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def cmd_ingest(args: argparse.Namespace) -> int:
    eanci = Path(args.eanci)
    out = Path(args.out)
    raw_dir = out / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for path in sorted((eanci / "uc").glob("EA*.txt")):
        text = to_text(path.read_bytes())
        assert_clean(text, path.name)
        (raw_dir / path.name).write_text(text, encoding="utf-8")
        records.append(
            {
                "artifact_id": path.stem,
                "kind": "intro" if path.stem == "EAnic-first" else "uc",
                "path": f"uc/{path.name}",
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }
        )

    for path in sorted((eanci / "cc").glob("EA*.txt")):
        records.append(
            {
                "artifact_id": path.stem,
                "kind": "cc",
                "path": f"cc/{path.name}",
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }
        )

    links = parse_links(eanci / "answer_req_code.xml")
    csv_links = parse_answer_csv(eanci / "AnswerSet.csv")
    if sorted(links) != sorted(csv_links):
        print("ERRORE: XML e CSV non coincidono", file=sys.stderr)
        return 2

    uc_count = sum(1 for record in records if record["kind"] == "uc")
    cc_count = sum(1 for record in records if record["kind"] == "cc")
    linked_uc_count = len({source for source, _ in links})
    manifest = {
        "source": "eANCI (dataset esterno)",
        "counts": {"uc": uc_count, "intro": 1, "cc": cc_count, "links": len(links)},
        "gold_links_coverage": {
            "linked_uc": linked_uc_count,
            "unlinked_uc": uc_count - linked_uc_count,
            "total_uc": uc_count,
            "classes": cc_count,
            "links": len(links),
        },
        "known_duplicates": [
            {"name": "RegistrazioneCittadino", "artifacts": ["EA22", "EA23"]},
            {"name": "Modulistica", "artifacts": ["EA124", "EA136"]},
        ],
        "artifacts": records,
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"ingest: {uc_count} UC + 1 intro + {cc_count} classi + {len(links)} link")
    expected = (139, 55, 567)
    actual = (uc_count, cc_count, len(links))
    if actual != expected:
        print(f"ERRORE: attesi {expected}, ottenuti {actual}", file=sys.stderr)
        return 2
    return 0


def cmd_normalize(args: argparse.Namespace) -> int:
    eanci = Path(args.eanci)
    out = Path(args.out)

    texts: dict[str, str] = {}
    for path in sorted((eanci / "uc").glob("EA*.txt")):
        if path.stem == "EAnic-first":
            continue
        texts[path.stem] = to_text(path.read_bytes())

    name_index: dict[str, list[str]] = {}
    for artifact_id, text in texts.items():
        sections = split_sections(text)
        name = (sections.get("name") or [""])[0]
        name_index.setdefault(name, []).append(make_id(artifact_id))

    manual_path = out / "manual_includes.json"
    manual_includes = (
        json.loads(manual_path.read_text(encoding="utf-8-sig"))
        if manual_path.exists()
        else {}
    )

    records, issues = [], []
    record_errors: dict[str, list[str]] = {}
    overrides_dir = out / "overrides"
    for artifact_id, text in texts.items():
        record, warnings, errors = build_uc(
            artifact_id,
            text,
            f"uc/{artifact_id}.txt",
            sha256(eanci / "uc" / f"{artifact_id}.txt"),
            name_index,
            manual_includes,
        )

        override_path = overrides_dir / f"{artifact_id}.json"
        if override_path.exists():
            override = json.loads(override_path.read_text(encoding="utf-8"))
            for key in (
                "main_flow",
                "preconditions",
                "postconditions",
                "quality_reqs",
                "includes",
                "extends",
                "alternatives",
                "actors",
            ):
                if key in override:
                    record[key] = override[key]

            recompute_relations = any(
                key in override
                for key in ("main_flow", "preconditions", "postconditions", "quality_reqs")
            )
            if recompute_relations:
                sections = split_sections(text)
                inc, ext, alts, rel_warnings, rel_notes = extract_uc_relations(
                    record["id"],
                    record["preconditions"],
                    record["postconditions"],
                    record["main_flow"],
                    sections.get("quality", []),
                    name_index,
                    manual_includes,
                )
                if "includes" not in override:
                    record["includes"] = inc
                if "extends" not in override:
                    record["extends"] = ext
                if "alternatives" not in override:
                    record["alternatives"] = alts
                record["notes"] = rel_notes
                warnings = [
                    w
                    for w in warnings
                    if not w.startswith(("S", "numerazione", "relazione "))
                ]
                warnings.extend(w for w in rel_warnings if w not in warnings)

            record["notes"].append(f"override manuale: {override_path.name}")
            errors = [error for error in errors if error != "flusso principale vuoto"]
            warnings = [w for w in warnings if not w.startswith("numerazione")]

        records.append(record)
        record_errors[artifact_id] = errors
        if warnings or errors:
            issues.append(
                {"artifact_id": artifact_id, "warnings": warnings, "errors": errors}
            )

    write_jsonl(out / "uc.jsonl", records)
    valid = [record for record in records if not record_errors.get(record["artifact_id"])]
    write_jsonl(out / "uc_valid.jsonl", valid)
    (out / "issues.json").write_text(
        json.dumps(issues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    review = [issue for issue in issues if issue["errors"]]
    (out / "manual_review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    warning_count = sum(len(issue["warnings"]) for issue in issues)
    error_count = sum(len(issue["errors"]) for issue in issues)
    print(
        f"normalize: {len(records)} UC, {warning_count} warning, {error_count} errori, "
        f"{len(review)} UC da correggere manualmente"
    )
    if error_count and not args.allow_incomplete:
        return 2
    if args.strict and warning_count:
        return 2
    return 0


def semantic_errors(record: dict, known_ids: set[str]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    steps = [step["step"] for step in record["main_flow"]]
    if steps != sorted(steps) or len(set(steps)) != len(steps):
        errors.append(f"passi non monotoni: {steps}")
    elif steps and steps != list(range(1, len(steps) + 1)):
        warnings.append(f"passi con buchi: {steps}")
    for step in record["main_flow"]:
        subject = step["subject"]
        if subject is not None and subject != "SISTEMA" and not subject.startswith("ACT-"):
            errors.append(f"S{step['step']:02d}: soggetto non valido {subject!r}")
    for include in record["includes"]:
        if include not in known_ids:
            errors.append(f"include non risolto: {include}")
    if record["formality"] == "L2" and not record["diagram"]:
        errors.append("L2 senza diagramma")
    return errors, warnings


def cmd_validate(args: argparse.Namespace) -> int:
    import jsonschema

    schema = json.loads(Path(args.schema).read_text(encoding="utf-8-sig"))
    validator = jsonschema.Draft202012Validator(schema)
    records = read_jsonl(Path(args.input))
    ids_path = Path(args.ids) if args.ids else Path(args.input).with_name("uc.jsonl")
    if ids_path.exists():
        known_ids = {record["id"] for record in read_jsonl(ids_path)}
    else:
        known_ids = {record["id"] for record in records}

    errors = 0
    warnings = 0
    for record in records:
        for error in validator.iter_errors(record):
            errors += 1
            print(f"{record.get('id', '?')}: schema {error.json_path}: {error.message}")
        sem_errors, sem_warnings = semantic_errors(record, known_ids)
        for message in sem_errors:
            errors += 1
            print(f"{record.get('id', '?')}: {message}")
        for message in sem_warnings:
            warnings += 1
            print(f"{record.get('id', '?')}: warning: {message}")

    print(f"validate: {len(records)} record, {errors} errori, {warnings} warning")
    if errors:
        return 2
    if args.strict and warnings:
        return 2
    return 0


def cmd_derive(args: argparse.Namespace) -> int:
    records = read_jsonl(Path(args.input))
    requirements = [req for record in records for req in derive(record)]
    write_jsonl(Path(args.out), requirements)
    print(f"derive: {len(requirements)} requisiti da {len(records)} UC")
    return 0


def cmd_links(args: argparse.Namespace) -> int:
    eanci = Path(args.eanci)
    out = Path(args.out)
    links = parse_links(eanci / "answer_req_code.xml")
    rows = [
        {"source": source, "target": target, "source_id": make_id(source)}
        for source, target in links
    ]
    write_jsonl(out / "links.jsonl", rows)
    split = split_linked(links, dev_size=args.dev, seed=args.seed)
    (out / "split.json").write_text(
        json.dumps(split, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"links: {len(rows)} link, {len({r['source'] for r in rows})} UC sorgente, "
        f"{len({r['target'] for r in rows})} classi target, dev/test {len(split['dev'])}/{len(split['test'])}"
    )
    return 0


def cmd_bench(args: argparse.Namespace) -> int:
    from .retrieve.bm25 import BM25, code_document, uc_document

    ucs = read_jsonl(Path(args.input))
    by_artifact = {uc["artifact_id"]: uc for uc in ucs}

    cc_paths = sorted((Path(args.eanci) / "cc").glob("EA*.txt"))
    code_ids = [path.stem for path in cc_paths]
    model = BM25([code_document(path) for path in cc_paths])

    by_source: dict[str, set[str]] = defaultdict(set)
    for link in read_jsonl(Path(args.links)):
        by_source[link["source"]].add(link["target"])

    precision = recall = mrr = 0.0
    hit1 = hitk = evaluated = 0
    for source, gold in sorted(by_source.items()):
        uc = by_artifact.get(source)
        if uc is None:
            continue
        ranking = [
            code_ids[index] for _, index in model.rank(uc_document(uc))[: args.k]
        ]
        hits = len(set(ranking) & gold)
        precision += hits / args.k
        recall += hits / len(gold)
        evaluated += 1
        if ranking and ranking[0] in gold:
            hit1 += 1
        if hits:
            hitk += 1
        for position, code_id in enumerate(ranking, start=1):
            if code_id in gold:
                mrr += 1 / position
                break

    result = {
        "config": {"model": "bm25", "k1": 1.5, "b": 0.75, "k": args.k},
        "evaluated_uc": evaluated,
        "precision_at_k": round(precision / evaluated, 4),
        "recall_at_k": round(recall / evaluated, 4),
        "mrr": round(mrr / evaluated, 4),
        "hit_at_1": round(hit1 / evaluated, 4),
        "hit_at_k": round(hitk / evaluated, 4),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))
    return 0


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


def cmd_import_diagrams(args: argparse.Namespace) -> int:
    import jsonschema

    docs_dir = Path(args.docs) if args.docs else None
    records = load_use_cases_from_source(
        Path(args.input),
        docs_dir=docs_dir,
        include_stubs=args.include_stubs,
    )
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8-sig"))
    validator = jsonschema.Draft202012Validator(schema)
    validation_errors = 0
    for record in records:
        for error in validator.iter_errors(record):
            validation_errors += 1
            print(
                f"{record.get('id', '?')}: schema {error.json_path}: {error.message}",
                file=sys.stderr,
            )
    if validation_errors:
        return 2

    out_path = Path(args.out)
    write_jsonl(out_path, records)
    print(f"import-diagrams: {len(records)} UC importati e validati in {out_path}")
    return 0


def cmd_verify_uc_req(args: argparse.Namespace) -> int:
    docs_dir = Path(args.docs) if args.docs else None
    use_cases = load_use_cases_from_source(
        Path(args.input),
        docs_dir=docs_dir,
        include_stubs=args.include_stubs,
    )
    requirements = load_requirements(Path(args.requirements))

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

    encoder = SentenceTransformerEncoder(args.semantic_model) if args.semantic_model else None
    scorer = (
        TransformersNliScorer(
            args.nli_model,
            local_files_only=args.local_files_only,
            batch_size=args.batch_size,
            device=args.device,
        )
        if args.nli_model
        else None
    )

    result = verify_traceability(
        use_cases,
        requirements,
        encoder=encoder,
        scorer=scorer,
        nli_threshold=args.threshold,
    )
    result["sources"] = {
        "use_cases": str(args.input),
        "docs": str(args.docs) if args.docs else None,
        "requirements": str(args.requirements),
    }

    if truth_by_id:
        expected_key = (
            "expected_clean_status"
            if args.truth_field == "matched_reqs_clean"
            else "expected_anomalous_status"
        )
        for row in result["use_cases"]:
            truth_row = truth_by_id[row["uc_id"]]
            row["expected_status"] = truth_row[expected_key]
            row["gold_requirement_ids"] = truth_row[args.truth_field]
        result["metrics"] = evaluate_statuses(result["use_cases"])

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    use_color = (
        args.color
        if args.color is not None
        else bool(getattr(sys.stdout, "isatty", lambda: False)())
    )
    if args.format in {"terminal", "both"}:
        print(render_terminal_dashboard(result, use_color=use_color))
    if args.format in {"json", "both"}:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    if args.fail_on_discrepancies:
        has_issues = any(
            row["status"] != "COVERED" for row in result["use_cases"]
        ) or bool(result["untraced_requirements"])
        if has_issues:
            return 3
    return 0


def cmd_dashboard(args: argparse.Namespace) -> int:
    report = json.loads(Path(args.report).read_text(encoding="utf-8-sig"))
    use_color = (
        args.color
        if args.color is not None
        else bool(getattr(sys.stdout, "isatty", lambda: False)())
    )
    print(render_terminal_dashboard(report, use_color=use_color))
    return 0


def _diagram_rel_path(out_dir: Path, uc_id: str) -> str:
    file_path = out_dir / f"{uc_id}.mmd"
    try:
        return file_path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return file_path.as_posix()


def cmd_diagram(args: argparse.Namespace) -> int:
    from .report.mermaid import to_mermaid

    input_path = Path(args.input)
    records = read_jsonl(input_path)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    diagram_meta: dict[str, dict] = {}
    for record in records:
        (out / f"{record['id']}.mmd").write_text(
            to_mermaid(record), encoding="utf-8"
        )
        meta = {
            "format": "mermaid",
            "origin": "generated",
            "path": _diagram_rel_path(out, record["id"]),
        }
        record["diagram"] = meta
        record["formality"] = "L2"
        diagram_meta[record["id"]] = meta

    write_jsonl(input_path, records)
    if args.also_update:
        extra_path = Path(args.also_update)
        if extra_path.exists() and extra_path.resolve() != input_path.resolve():
            extra_records = read_jsonl(extra_path)
            for record in extra_records:
                if record["id"] in diagram_meta:
                    record["diagram"] = diagram_meta[record["id"]]
                    record["formality"] = "L2"
            write_jsonl(extra_path, extra_records)

    print(f"diagram: {len(records)} diagrammi in {out} (record aggiornati a L2)")
    return 0


def cmd_export_md(args: argparse.Namespace) -> int:
    from .report.markdown import build_index, to_markdown

    records = read_jsonl(Path(args.input))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for record in records:
        (out / f"{record['id']}.md").write_text(
            to_markdown(record), encoding="utf-8"
        )
    (out / "README.md").write_text(build_index(records), encoding="utf-8")
    print(f"export-md: {len(records)} schede Markdown + README.md in {out}")
    return 0


def cmd_export_xmi(args: argparse.Namespace) -> int:
    from .report.xmi import to_xmi

    records = read_jsonl(Path(args.input))
    by_id = {record["id"]: record for record in records}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    (out / "eanci_all.xmi").write_text(
        to_xmi(records, by_id, model_name="eANCI"), encoding="utf-8"
    )
    count_msg = f"export-xmi: eanci_all.xmi ({len(records)} UC)"

    split_path = Path(args.split) if args.split else None
    if split_path and split_path.exists():
        split = json.loads(split_path.read_text(encoding="utf-8-sig"))
        dev_set = set(split.get("dev", []))
        dev_records = [r for r in records if r["artifact_id"] in dev_set]
        (out / "eanci_dev.xmi").write_text(
            to_xmi(dev_records, by_id, model_name="eANCI_dev"), encoding="utf-8"
        )
        count_msg += f" + eanci_dev.xmi ({len(dev_records)} UC)"

    print(count_msg + f" in {out}")
    return 0


def cmd_all(args: argparse.Namespace) -> int:
    out = Path(args.out)
    base = argparse.Namespace(
        eanci=args.eanci,
        out=args.out,
        strict=args.strict,
        allow_incomplete=args.allow_incomplete,
        dev=args.dev,
        seed=args.seed,
    )
    steps = [
        ("ingest", lambda: cmd_ingest(base)),
        ("normalize", lambda: cmd_normalize(base)),
        (
            "diagram",
            lambda: cmd_diagram(
                argparse.Namespace(
                    input=str(out / "uc_valid.jsonl"),
                    also_update=str(out / "uc.jsonl"),
                    out=args.diagrams,
                )
            ),
        ),
        (
            "validate",
            lambda: cmd_validate(
                argparse.Namespace(
                    input=str(out / "uc_valid.jsonl"),
                    ids=str(out / "uc.jsonl"),
                    schema=args.schema,
                    strict=args.strict,
                )
            ),
        ),
        (
            "derive",
            lambda: cmd_derive(
                argparse.Namespace(
                    input=str(out / "uc_valid.jsonl"),
                    out=str(out / "req.jsonl"),
                )
            ),
        ),
        ("links", lambda: cmd_links(base)),
        (
            "export-md",
            lambda: cmd_export_md(
                argparse.Namespace(
                    input=str(out / "uc_valid.jsonl"),
                    out=args.markdown,
                )
            ),
        ),
        (
            "export-xmi",
            lambda: cmd_export_xmi(
                argparse.Namespace(
                    input=str(out / "uc_valid.jsonl"),
                    split=str(out / "split.json"),
                    out=args.xmi,
                )
            ),
        ),
        (
            "bench",
            lambda: cmd_bench(
                argparse.Namespace(
                    eanci=args.eanci,
                    input=str(out / "uc_valid.jsonl"),
                    links=str(out / "links.jsonl"),
                    out=args.bench,
                    k=args.k,
                )
            ),
        ),
    ]
    for _, step in steps:
        code = step()
        if code != 0:
            return code
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="speccheck")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(name: str, func) -> argparse.ArgumentParser:
        item = sub.add_parser(name)
        item.add_argument("--eanci", required=True)
        item.add_argument("--out", default="dataset/eanci")
        item.set_defaults(func=func)
        return item

    common("ingest", cmd_ingest)

    normalize = common("normalize", cmd_normalize)
    normalize.add_argument("--strict", action="store_true")
    normalize.add_argument("--allow-incomplete", action="store_true")

    validate = sub.add_parser("validate")
    validate.add_argument("--input", default="dataset/eanci/uc.jsonl")
    validate.add_argument("--ids", default=None)
    validate.add_argument("--schema", default="speccheck/schema/uc.schema.json")
    validate.add_argument("--strict", action="store_true")
    validate.set_defaults(func=cmd_validate)

    derive_parser = sub.add_parser("derive")
    derive_parser.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    derive_parser.add_argument("--out", default="dataset/eanci/req.jsonl")
    derive_parser.set_defaults(func=cmd_derive)

    links = common("links", cmd_links)
    links.add_argument("--dev", type=int, default=12)
    links.add_argument("--seed", type=int, default=42)

    bench = sub.add_parser("bench")
    bench.add_argument("--eanci", required=True)
    bench.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    bench.add_argument("--links", default="dataset/eanci/links.jsonl")
    bench.add_argument("--out", default="bench/baseline.json")
    bench.add_argument("--k", type=int, default=5)
    bench.set_defaults(func=cmd_bench)

    compare = sub.add_parser("compare-uc-req")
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

    diagnose = sub.add_parser("diagnose-uc-req")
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

    import_diag = sub.add_parser("import-diagrams")
    import_diag.add_argument("--input", required=True, help="File o cartella .mmd, .xmi o .md")
    import_diag.add_argument("--docs", default=None, help="Cartella opzionale con schede UC-*.md")
    import_diag.add_argument("--include-stubs", action="store_true")
    import_diag.add_argument("--schema", default="speccheck/schema/uc.schema.json")
    import_diag.add_argument("--out", default="dataset/imported/uc.jsonl")
    import_diag.set_defaults(func=cmd_import_diagrams)

    verify_cmd = sub.add_parser("verify-uc-req")
    verify_cmd.add_argument(
        "--input",
        default="docs/diagrammi/xmi/eanci_dev.xmi",
        help="Sorgente UC: .jsonl, .mmd (file/dir), .xmi (file/dir) o .md (file/dir).",
    )
    verify_cmd.add_argument(
        "--docs",
        default=None,
        help="Cartella opzionale con schede Markdown UC-*.md per arricchire i diagrammi.",
    )
    verify_cmd.add_argument("--include-stubs", action="store_true")
    verify_cmd.add_argument(
        "--requirements",
        default="dataset/eanci/benchmark/dev_requirements_anomalies.md",
    )
    verify_cmd.add_argument("--truth", default=None)
    verify_cmd.add_argument(
        "--truth-field",
        choices=("matched_reqs_clean", "matched_reqs_anomalous"),
        default="matched_reqs_anomalous",
    )
    verify_cmd.add_argument("--semantic-model", default=None)
    verify_cmd.add_argument("--nli-model", default=None)
    verify_cmd.add_argument(
        "--device",
        choices=("auto", "cpu", "cuda"),
        default="auto",
    )
    verify_cmd.add_argument("--local-files-only", action="store_true")
    verify_cmd.add_argument("--threshold", type=float, default=0.7)
    verify_cmd.add_argument("--batch-size", type=int, default=16)
    verify_cmd.add_argument("--out", default=None)
    verify_cmd.add_argument(
        "--format",
        choices=("terminal", "json", "both"),
        default="terminal",
    )
    verify_cmd.add_argument(
        "--color",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    verify_cmd.add_argument("--fail-on-discrepancies", action="store_true")
    verify_cmd.set_defaults(func=cmd_verify_uc_req)

    dash_cmd = sub.add_parser("dashboard")
    dash_cmd.add_argument("--report", required=True)
    dash_cmd.add_argument(
        "--color",
        action=argparse.BooleanOptionalAction,
        default=None,
    )
    dash_cmd.set_defaults(func=cmd_dashboard)

    diagram = sub.add_parser("diagram")
    diagram.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    diagram.add_argument("--also-update", default="dataset/eanci/uc.jsonl")
    diagram.add_argument("--out", default="docs/diagrammi/generated")
    diagram.set_defaults(func=cmd_diagram)

    export_md = sub.add_parser("export-md")
    export_md.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    export_md.add_argument("--out", default="docs/uc_markdown")
    export_md.set_defaults(func=cmd_export_md)

    export_xmi = sub.add_parser("export-xmi")
    export_xmi.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    export_xmi.add_argument("--split", default="dataset/eanci/split.json")
    export_xmi.add_argument("--out", default="docs/diagrammi/xmi")
    export_xmi.set_defaults(func=cmd_export_xmi)

    all_parser = common("all", cmd_all)
    all_parser.add_argument("--strict", action="store_true")
    all_parser.add_argument("--allow-incomplete", action="store_true")
    all_parser.add_argument("--schema", default="speccheck/schema/uc.schema.json")
    all_parser.add_argument("--diagrams", default="docs/diagrammi/generated")
    all_parser.add_argument("--markdown", default="docs/uc_markdown")
    all_parser.add_argument("--xmi", default="docs/diagrammi/xmi")
    all_parser.add_argument("--bench", default="bench/baseline.json")
    all_parser.add_argument("--k", type=int, default=5)
    all_parser.add_argument("--dev", type=int, default=12)
    all_parser.add_argument("--seed", type=int, default=42)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
