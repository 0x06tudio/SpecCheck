"""Convertitore del corpus eANCI nel dataset di collaudo di SpecCheck.

Non fa parte del prodotto: legge il corpus COEST eANCI originale (casi d'uso
in RTF, classi Java, link UC → codice) e scrive

* ``dataset/``: 139 casi d'uso normalizzati, requisiti derivati, link e split,
  diagrammi Mermaid/XMI, schede Markdown, baseline di retrieval BM25;
* ``healthy/docs/use_cases/``: i 12 casi d'uso del sottoinsieme ``dev`` in
  forma di progetto (diagramma XMI + schede), usati per il collaudo.

Uso, dalla radice del repository::

    python toy-projects/eanci/converter all --eanci <cartella del corpus eANCI>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import sidecar
from sidecar.retrieve.bm25 import BM25

from .derive import derive
from .extract import build_uc, extract_uc_relations, make_id
from .links import parse_answer_csv, parse_links, split_linked
from .sections import split_sections

CONVERTER_DIR = Path(__file__).resolve().parent
EANCI_DIR = CONVERTER_DIR.parent
DATASET_DIR = EANCI_DIR / "dataset"
HEALTHY_USE_CASES_DIR = EANCI_DIR / "healthy" / "docs" / "use_cases"
OVERRIDES_DIR = CONVERTER_DIR / "overrides"
MANUAL_INCLUDES = CONVERTER_DIR / "manual_includes.json"
UC_SCHEMA = Path(sidecar.__file__).resolve().parent / "schema" / "uc.schema.json"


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


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_split(out: Path) -> set[str]:
    return set(json.loads((out / "split.json").read_text(encoding="utf-8-sig"))["dev"])


def cmd_ingest(args: argparse.Namespace) -> int:
    from .rtf import assert_clean, to_text  # striprtf serve solo qui e in normalize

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
    write_json(out / "manifest.json", manifest)

    print(f"ingest: {uc_count} UC + 1 intro + {cc_count} classi + {len(links)} link")
    expected = (139, 55, 567)
    actual = (uc_count, cc_count, len(links))
    if actual != expected:
        print(f"ERRORE: attesi {expected}, ottenuti {actual}", file=sys.stderr)
        return 2
    return 0


def cmd_normalize(args: argparse.Namespace) -> int:
    from .rtf import to_text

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

    manual_includes = json.loads(MANUAL_INCLUDES.read_text(encoding="utf-8-sig"))

    records, issues = [], []
    record_errors: dict[str, list[str]] = {}
    overrides_dir = OVERRIDES_DIR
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

    # Solo i record senza errori entrano nel dataset; gli altri restano in
    # manual_review.json finché un override in converter/overrides/ non li corregge.
    valid = [record for record in records if not record_errors.get(record["artifact_id"])]
    write_jsonl(out / "uc.jsonl", valid)
    write_json(out / "issues.json", issues)
    review = [issue for issue in issues if issue["errors"]]
    write_json(out / "manual_review.json", review)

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

    out = Path(args.out)
    schema = json.loads(UC_SCHEMA.read_text(encoding="utf-8-sig"))
    validator = jsonschema.Draft202012Validator(schema)
    records = read_jsonl(out / "uc.jsonl")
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
    out = Path(args.out)
    records = read_jsonl(out / "uc.jsonl")
    requirements = [req for record in records for req in derive(record)]
    write_jsonl(out / "req.jsonl", requirements)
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
    write_json(out / "split.json", split)
    print(
        f"links: {len(rows)} link, {len({r['source'] for r in rows})} UC sorgente, "
        f"{len({r['target'] for r in rows})} classi target, dev/test {len(split['dev'])}/{len(split['test'])}"
    )
    return 0


# Documenti testuali per la baseline BM25 UC -> codice.
def uc_document(uc: dict) -> str:
    parts = [uc["name"]]
    parts += uc["actors"]["primary"] + uc["actors"]["secondary"]
    parts += [step["action"] for step in uc["main_flow"]]
    parts += [quality["constraint"] for quality in uc["quality_reqs"]]
    parts += uc["postconditions"]
    return " ".join(parts)


def code_document(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    package = re.search(r"package\s+([\w.]+);", text)
    cls = re.search(r"public\s+(?:abstract\s+)?(?:class|interface)\s+(\w+)", text)
    javadoc = " ".join(re.findall(r"/\*\*(.*?)\*/", text, re.S))
    methods = re.findall(r"public\s+[\w<>\[\],\s]+\s+(\w+)\s*\(", text)
    return " ".join(
        filter(
            None,
            [
                package.group(1) if package else "",
                cls.group(1) if cls else path.stem,
                javadoc,
                " ".join(methods),
            ],
        )
    )


def cmd_bench(args: argparse.Namespace) -> int:
    out = Path(args.out)
    ucs = read_jsonl(out / "uc.jsonl")
    by_artifact = {uc["artifact_id"]: uc for uc in ucs}

    cc_paths = sorted((Path(args.eanci) / "cc").glob("EA*.txt"))
    code_ids = [path.stem for path in cc_paths]
    model = BM25([code_document(path) for path in cc_paths])

    by_source: dict[str, set[str]] = defaultdict(set)
    for link in read_jsonl(out / "links.jsonl"):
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
    target = out / "retrieval_baseline" / "baseline.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


def cmd_diagram(args: argparse.Namespace) -> int:
    from .mermaid import to_mermaid

    out = Path(args.out)
    records = read_jsonl(out / "uc.jsonl")
    diagrams = out / "diagrams" / "mermaid"
    diagrams.mkdir(parents=True, exist_ok=True)
    for record in records:
        (diagrams / f"{record['id']}.mmd").write_text(to_mermaid(record), encoding="utf-8")
        record["diagram"] = {
            "format": "mermaid",
            "origin": "generated",
            # percorso relativo alla cartella del dataset
            "path": f"diagrams/mermaid/{record['id']}.mmd",
        }
        record["formality"] = "L2"
    write_jsonl(out / "uc.jsonl", records)
    print(f"diagram: {len(records)} diagrammi in {diagrams} (record aggiornati a L2)")
    return 0


def cmd_export_md(args: argparse.Namespace) -> int:
    from .markdown import build_index, to_markdown

    out = Path(args.out)
    records = read_jsonl(out / "uc.jsonl")
    dev = read_split(out)
    cards = out / "uc_markdown"
    project = Path(args.project)
    cards.mkdir(parents=True, exist_ok=True)
    project.mkdir(parents=True, exist_ok=True)
    for record in records:
        card = to_markdown(record)
        (cards / f"{record['id']}.md").write_text(card, encoding="utf-8")
        if record["artifact_id"] in dev:
            (project / f"{record['id']}.md").write_text(card, encoding="utf-8")
    (cards / "README.md").write_text(build_index(records), encoding="utf-8")
    print(f"export-md: {len(records)} schede in {cards} ({len(dev)} anche in {project})")
    return 0


def cmd_export_xmi(args: argparse.Namespace) -> int:
    from .xmi import to_xmi

    out = Path(args.out)
    records = read_jsonl(out / "uc.jsonl")
    by_id = {record["id"]: record for record in records}
    dev = read_split(out)
    dev_records = [record for record in records if record["artifact_id"] in dev]
    target = out / "diagrams" / "xmi" / "eanci_all.xmi"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(to_xmi(records, by_id, model_name="eANCI"), encoding="utf-8")
    project = Path(args.project)
    project.mkdir(parents=True, exist_ok=True)
    (project / "eanci_dev.xmi").write_text(
        to_xmi(dev_records, by_id, model_name="eANCI_dev"), encoding="utf-8"
    )
    print(
        f"export-xmi: eanci_all.xmi ({len(records)} UC) in {target.parent}, "
        f"eanci_dev.xmi ({len(dev_records)} UC) in {project}"
    )
    return 0


STEPS = (
    ("ingest", "Legge gli RTF del corpus e scrive manifest.json (testo in dataset/raw/)"),
    ("normalize", "Estrae i casi d'uso strutturati in uc.jsonl applicando le correzioni manuali"),
    ("diagram", "Genera i diagrammi Mermaid e aggiorna uc.jsonl"),
    ("validate", "Valida uc.jsonl con lo schema del sidecar e controlli semantici"),
    ("derive", "Deriva i requisiti atomici (req.jsonl)"),
    ("links", "Importa i link gold UC -> codice e calcola lo split dev/test"),
    ("export-md", "Scrive le schede Markdown (tutte nel dataset, le 12 dev in healthy/)"),
    ("export-xmi", "Scrive i modelli XMI (completo nel dataset, dev in healthy/)"),
    ("bench", "Calcola la baseline di retrieval BM25 UC -> codice"),
)
NEEDS_CORPUS = {"ingest", "normalize", "links", "bench"}


def cmd_all(args: argparse.Namespace) -> int:
    for name, _ in STEPS:
        code = COMMANDS[name](args)
        if code != 0:
            return code
    return 0


COMMANDS = {
    "ingest": cmd_ingest,
    "normalize": cmd_normalize,
    "diagram": cmd_diagram,
    "validate": cmd_validate,
    "derive": cmd_derive,
    "links": cmd_links,
    "export-md": cmd_export_md,
    "export-xmi": cmd_export_xmi,
    "bench": cmd_bench,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python toy-projects/eanci/converter",
        description="Converte il corpus eANCI nel dataset di collaudo (non fa parte del prodotto).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in STEPS + (("all", "Esegue tutti i passi in ordine"),):
        item = sub.add_parser(name, help=help_text)
        item.set_defaults(
            func=cmd_all if name == "all" else COMMANDS[name],
            strict=False, allow_incomplete=False, dev=12, seed=42, k=5,
        )
        if name in NEEDS_CORPUS or name == "all":
            item.add_argument("--eanci", required=True, help="Cartella del corpus eANCI originale")
        item.add_argument("--out", default=str(DATASET_DIR), help="Cartella del dataset (default: dataset/)")
        if name in {"export-md", "export-xmi", "all"}:
            item.add_argument(
                "--project", default=str(HEALTHY_USE_CASES_DIR),
                help="Casi d'uso del progetto healthy (default: healthy/docs/use_cases/)",
            )
        if name in {"normalize", "validate", "all"}:
            item.add_argument("--strict", action="store_true", help="Tratta i warning come errori")
        if name in {"normalize", "all"}:
            item.add_argument("--allow-incomplete", action="store_true", help="Non fallisce sugli UC da correggere")
        if name in {"links", "all"}:
            item.add_argument("--dev", type=int, default=12, help="UC nello split dev")
            item.add_argument("--seed", type=int, default=42, help="Seme dello split")
        if name in {"bench", "all"}:
            item.add_argument("--k", type=int, default=5, help="Cut-off della baseline BM25")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    return args.func(args)
