"""Dataset eANCI versionato (``toy-projects/eanci/dataset/``): numeri attesi, schema e completezza.

Non richiede il corpus originale. Se un numero cambia per una modifica voluta
al convertitore, aggiornare il valore atteso e motivarlo nel commit: il dataset
non si corregge a mano.
"""

from __future__ import annotations

import json
from pathlib import Path, PureWindowsPath

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "toy-projects" / "eanci" / "dataset"
CONVERTER = ROOT / "toy-projects" / "eanci" / "converter"


def read_json(name: str):
    return json.loads((DATASET / name).read_text(encoding="utf-8-sig"))


def read_jsonl(name: str) -> list[dict]:
    return [
        json.loads(line)
        for line in (DATASET / name).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def test_dataset_counts_match_the_reference_conversion() -> None:
    records = read_jsonl("uc.jsonl")
    requirements = read_jsonl("req.jsonl")
    links = read_jsonl("links.jsonl")
    split = read_json("split.json")
    issues = read_json("issues.json")
    warnings = [warning for issue in issues for warning in issue["warnings"]]

    actual = {
        "uc": len(records),
        "steps": sum(len(r["main_flow"]) for r in records),
        "includes": sum(len(r["includes"]) for r in records),
        "extends": sum(len(r["extends"]) for r in records),
        "alternatives": sum(len(r["alternatives"]) for r in records),
        "quality": sum(len(r["quality_reqs"]) for r in records),
        "requirements": len(requirements),
        "unique_requirement_ids": len({r["id"] for r in requirements}),
        "links": len(links),
        "link_sources": len({link["source"] for link in links}),
        "link_targets": len({link["target"] for link in links}),
        "dev": len(split["dev"]),
        "test": len(split["test"]),
        "mermaid_diagrams": len(list((DATASET / "diagrams" / "mermaid").glob("*.mmd"))),
        "xmi_models": len(list((DATASET / "diagrams" / "xmi").glob("*.xmi"))),
        "markdown_cards": len(list((DATASET / "uc_markdown").glob("UC-*.md"))),
        "step_gaps": sum(1 for w in warnings if "buchi" in w or "vuoto, saltato" in w),
        "unresolved_relations": sum(1 for w in warnings if w.startswith("relazione non risolta")),
        "manual_overrides": len(list((CONVERTER / "overrides").glob("*.json"))),
    }
    assert actual == {
        "uc": 139,
        "steps": 584,
        "includes": 203,
        "extends": 40,
        "alternatives": 192,
        "quality": 100,
        "requirements": 876,
        "unique_requirement_ids": 876,
        "links": 567,
        "link_sources": 39,
        "link_targets": 55,
        "dev": 12,
        "test": 27,
        "mermaid_diagrams": 139,
        "xmi_models": 1,
        "markdown_cards": 139,
        "step_gaps": 0,
        "unresolved_relations": 2,
        "manual_overrides": 33,
    }


def test_retrieval_baseline_is_unchanged() -> None:
    baseline = read_json("retrieval_baseline/baseline.json")
    assert baseline == {
        "config": {"model": "bm25", "k1": 1.5, "b": 0.75, "k": 5},
        "evaluated_uc": 39,
        "precision_at_k": 0.5641,
        "recall_at_k": 0.2204,
        "mrr": 0.7128,
        "hit_at_1": 0.5897,
        "hit_at_k": 0.8974,
    }


def test_all_records_match_the_sidecar_schema() -> None:
    schema = json.loads((ROOT / "sidecar" / "schema" / "uc.schema.json").read_text(encoding="utf-8-sig"))
    validator = Draft202012Validator(schema)
    errors = [
        f"{record.get('id', '?')}: {error.message}"
        for record in read_jsonl("uc.jsonl")
        for error in validator.iter_errors(record)
    ]
    assert errors == []


def test_every_record_is_l2_with_diagram_and_card() -> None:
    for record in read_jsonl("uc.jsonl"):
        assert record["formality"] == "L2"
        assert record["diagram"]["format"] == "mermaid"
        assert (DATASET / record["diagram"]["path"]).is_file()
        assert (DATASET / "uc_markdown" / f"{record['id']}.md").is_file()
        steps = [s["step"] for s in record["main_flow"]]
        assert steps == list(range(1, len(steps) + 1)), record["artifact_id"]


def test_metadata_is_portable_and_nothing_is_pending_review() -> None:
    manifest = read_json("manifest.json")
    source = manifest["source"]
    assert source == "eANCI (dataset esterno)"
    assert not Path(source).is_absolute() and not PureWindowsPath(source).is_absolute()
    assert manifest["counts"]["uc"] == 139
    assert read_json("manual_review.json") == []
