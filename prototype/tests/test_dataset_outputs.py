"""Test degli artefatti eANCI versionati, indipendenti dai sorgenti esterni."""

from __future__ import annotations

import json
from pathlib import Path, PureWindowsPath

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "eanci"


def read_json(name: str) -> dict | list:
    return json.loads((DATA / name).read_text(encoding="utf-8-sig"))


def read_jsonl(name: str) -> list[dict]:
    return [
        json.loads(line)
        for line in (DATA / name).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def test_committed_dataset_inventory() -> None:
    records = read_jsonl("uc.jsonl")
    valid = read_jsonl("uc_valid.jsonl")
    requirements = read_jsonl("req.jsonl")
    links = read_jsonl("links.jsonl")
    baseline = json.loads(
        (ROOT / "bench" / "baseline.json").read_text(encoding="utf-8-sig")
    )

    assert len(records) == len(valid) == 139
    assert [record["id"] for record in records] == [
        record["id"] for record in valid
    ]
    assert len(requirements) == 876
    requirement_ids = [requirement["id"] for requirement in requirements]
    assert len(requirement_ids) == len(set(requirement_ids))
    assert len(links) == 567
    assert len({link["source"] for link in links}) == 39
    assert len({link["target"] for link in links}) == 55
    assert len(list((ROOT / "docs" / "diagrammi" / "generated").glob("*.mmd"))) == 139
    assert baseline["evaluated_uc"] == 39
    assert {
        key: baseline[key]
        for key in ("precision_at_k", "recall_at_k", "mrr", "hit_at_1", "hit_at_k")
    } == {
        "precision_at_k": 0.5641,
        "recall_at_k": 0.2204,
        "mrr": 0.7128,
        "hit_at_1": 0.5897,
        "hit_at_k": 0.8974,
    }


def test_all_committed_records_match_schema() -> None:
    schema = json.loads(
        (ROOT / "speccheck" / "schema" / "uc.schema.json").read_text(
            encoding="utf-8-sig"
        )
    )
    validator = Draft202012Validator(schema)
    records = [
        record
        for name in ("uc.jsonl", "uc_valid.jsonl")
        for record in read_jsonl(name)
    ]
    errors = [
        f"{record.get('id', '?')}: {error.message}"
        for record in records
        for error in validator.iter_errors(record)
    ]
    assert errors == []


def test_dataset_metadata_is_portable_and_reviewed() -> None:
    manifest = read_json("manifest.json")
    assert isinstance(manifest, dict)
    source = manifest["source"]
    assert source == "eANCI (dataset esterno)"
    assert not Path(source).is_absolute()
    assert not PureWindowsPath(source).is_absolute()
    assert read_json("manual_review.json") == []
    assert len(list((DATA / "overrides").glob("*.json"))) == 33
    assert manifest["counts"]["uc"] == 139

def test_persisted_dataset_is_l2_and_complete() -> None:
    import json

    root = Path(__file__).resolve().parents[1]
    data = root / "dataset" / "eanci"
    rows = [
        json.loads(line)
        for line in (data / "uc_valid.jsonl").read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    assert len(rows) == 139
    for row in rows:
        assert row["formality"] == "L2"
        assert row["diagram"] is not None
        assert row["diagram"]["format"] == "mermaid"
        assert (root / row["diagram"]["path"]).exists()
        assert (root / "docs" / "uc_markdown" / f"{row['id']}.md").exists()
        steps = [s["step"] for s in row["main_flow"]]
        assert steps == list(range(1, len(steps) + 1)), row["artifact_id"]

    truth = json.loads(
        (data / "benchmark" / "dev_anomalies_truth.json").read_text(encoding="utf-8")
    )
    assert len(truth["use_cases"]) == 12
    statuses = {item["expected_anomalous_status"] for item in truth["use_cases"]}
    assert statuses == {"COVERED", "PARTIAL", "CONTRADICTION", "MISSING"}
