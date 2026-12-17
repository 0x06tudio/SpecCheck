"""Pipeline di preparazione del *toy project* eANCI (dataset di validazione).

Questo modulo NON fa parte del prodotto SpecCheck: converte il corpus COEST
eANCI (RTF, link UC → codice) nella rappresentazione intermedia, genera
diagrammi Mermaid/XMI, schede Markdown, requisiti derivati e la baseline BM25
usati per il collaudo del PoC. Il prodotto (``python -m speccheck.cli``) non
dipende da nulla di quanto definito qui.

Uso::

    python -m speccheck.datasets.eanci all --eanci <cartella eANCI>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from ...dataset.links import parse_answer_csv, parse_links, split_linked
from ...normalize.derive import derive
from ...normalize.extract import build_uc, extract_uc_relations, make_id
from ...normalize.sections import split_sections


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
    from ...ingest.rtf import assert_clean, to_text  # dipendenza (striprtf) solo del dataset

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
    from ...ingest.rtf import to_text  # dipendenza (striprtf) solo del dataset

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
    from ...retrieve.bm25 import BM25, code_document, uc_document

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


def _diagram_rel_path(out_dir: Path, uc_id: str) -> str:
    file_path = out_dir / f"{uc_id}.mmd"
    try:
        return file_path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return file_path.as_posix()


def cmd_diagram(args: argparse.Namespace) -> int:
    from ...report.mermaid import to_mermaid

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
    from ...report.markdown import build_index, to_markdown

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
    from ...report.xmi import to_xmi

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


def register(sub, legacy: bool = False) -> None:
    """Registra i sottocomandi del dataset (``legacy`` = alias nella CLI principale)."""
    tag = "[dataset eANCI] " if legacy else ""

    def common(name: str, func, help_text: str) -> argparse.ArgumentParser:
        item = sub.add_parser(name, help=tag + help_text)
        item.add_argument("--eanci", required=True)
        item.add_argument("--out", default="dataset/eanci")
        item.set_defaults(func=func)
        return item

    if not legacy:
        common("ingest", cmd_ingest, "Converte gli RTF eANCI in testo grezzo")

    normalize = common("normalize", cmd_normalize, "Normalizza i casi d'uso eANCI")
    normalize.add_argument("--strict", action="store_true")
    normalize.add_argument("--allow-incomplete", action="store_true")

    validate = sub.add_parser("validate", help=tag + "Valida i record JSONL del dataset")
    validate.add_argument("--input", default="dataset/eanci/uc.jsonl")
    validate.add_argument("--ids", default=None)
    validate.add_argument("--schema", default="speccheck/schema/uc.schema.json")
    validate.add_argument("--strict", action="store_true")
    validate.set_defaults(func=cmd_validate)

    derive_parser = sub.add_parser("derive", help=tag + "Deriva requisiti atomici dal dataset")
    derive_parser.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    derive_parser.add_argument("--out", default="dataset/eanci/req.jsonl")
    derive_parser.set_defaults(func=cmd_derive)

    links = common("links", cmd_links, "Importa i link gold UC -> codice e lo split dev/test")
    links.add_argument("--dev", type=int, default=12)
    links.add_argument("--seed", type=int, default=42)

    bench = sub.add_parser("bench", help=tag + "Baseline BM25 UC -> codice")
    bench.add_argument("--eanci", required=True)
    bench.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    bench.add_argument("--links", default="dataset/eanci/links.jsonl")
    bench.add_argument("--out", default="bench/baseline.json")
    bench.add_argument("--k", type=int, default=5)
    bench.set_defaults(func=cmd_bench)

    diagram = sub.add_parser("diagram", help=tag + "Genera i diagrammi Mermaid del dataset")
    diagram.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    diagram.add_argument("--also-update", default="dataset/eanci/uc.jsonl")
    diagram.add_argument("--out", default="docs/diagrammi/generated")
    diagram.set_defaults(func=cmd_diagram)

    export_md = sub.add_parser("export-md", help=tag + "Esporta le schede UC in Markdown")
    export_md.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    export_md.add_argument("--out", default="docs/uc_markdown")
    export_md.set_defaults(func=cmd_export_md)

    export_xmi = sub.add_parser("export-xmi", help=tag + "Esporta i modelli XMI del dataset")
    export_xmi.add_argument("--input", default="dataset/eanci/uc_valid.jsonl")
    export_xmi.add_argument("--split", default="dataset/eanci/split.json")
    export_xmi.add_argument("--out", default="docs/diagrammi/xmi")
    export_xmi.set_defaults(func=cmd_export_xmi)

    all_parser = common("all", cmd_all, "Rigenera l'intero dataset eANCI")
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


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        prog="python -m speccheck.datasets.eanci",
        description="Preparazione del toy project eANCI (non fa parte del prodotto).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    register(sub)
    args = parser.parse_args(argv)
    return args.func(args)
