"""Collaudo sui toy project: esiti attesi per le varianti healthy, trimmed e anomalous.

Ogni toy project in ``toy-projects/<nome>/`` ha la ground truth in
``benchmark/truth.json``, che descrive per ogni variante dove si trovano casi
d'uso e requisiti e quali esiti, gold plating e tracce pendenti sono attesi.
I test eseguono la CLI del sidecar come farebbe l'utente.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sidecar.cli import main
from sidecar.compare.verify import verify_traceability
from sidecar.ingest.diagrams import load_model
from sidecar.ingest.requirements_markdown import load_requirements

ROOT = Path(__file__).resolve().parents[1]
TOY_PROJECTS = ROOT / "toy-projects"
PROJECTS = ("eanci", "itrust")

# Unico scostamento noto del motore dalla ground truth: in UC-EA-019 la
# precondizione non è riportata nei requisiti e il motore la segnala come
# omessa (PARTIAL) anche se la specifica è considerata completa.
KNOWN_DEVIATIONS = {
    ("eanci", "healthy"): {"UC-EA-019": ("COVERED", "PARTIAL")},
    ("eanci", "trimmed"): {"UC-EA-019": ("COVERED", "PARTIAL")},
}


def _truth(project: str) -> dict:
    return json.loads((TOY_PROJECTS / project / "benchmark" / "truth.json").read_text(encoding="utf-8"))


def _verify(project: str, variant: str, monkeypatch, capsys) -> dict:
    """Esegue ``verify-uc-req`` dalla cartella del progetto della variante."""
    spec = _truth(project)["variants"][variant]
    project_dir = TOY_PROJECTS / project / Path(spec["use_cases"]).parts[0]
    monkeypatch.chdir(project_dir)
    code = main([
        "verify-uc-req",
        "--requirements", str(TOY_PROJECTS / project / spec["requirements"]),
        "--truth", str(TOY_PROJECTS / project / "benchmark" / "truth.json"),
        "--truth-variant", variant,
        "--format", "json",
    ])
    assert code == 0
    return json.loads(capsys.readouterr().out)


def _variants() -> list[tuple[str, str]]:
    return [(project, variant) for project in PROJECTS for variant in _truth(project)["variants"]]


@pytest.mark.parametrize(("project", "variant"), _variants())
def test_variant_matches_ground_truth(project: str, variant: str, monkeypatch, capsys) -> None:
    spec = _truth(project)["variants"][variant]
    report = _verify(project, variant, monkeypatch, capsys)

    mismatches = {
        row["uc_id"]: (row["expected_status"], row["status"])
        for row in report["use_cases"]
        if row["expected_status"] != row["status"]
    }
    assert mismatches == KNOWN_DEVIATIONS.get((project, variant), {})
    assert [r["req_id"] for r in report["untraced_requirements"]] == [
        r["req_id"] for r in spec["expected_gold_plating"]
    ]
    assert [r["req_id"] for r in report.get("dangling_traces", [])] == [
        r["req_id"] for r in spec["expected_dangling_traces"]
    ]
    assert report["link_metrics"]["recall"] == 1.0


@pytest.mark.parametrize("project", PROJECTS)
def test_trimmed_is_healthy_minus_declared_removals(project: str) -> None:
    """La variante mozzata è una copia della sana senza gli UC e i requisiti dichiarati."""
    trimmed = _truth(project)["variants"]["trimmed"]
    root = TOY_PROJECTS / project

    healthy_ucs = {r["id"] for r in load_model(root / "healthy" / "docs" / "use_cases").records}
    trimmed_ucs = {r["id"] for r in load_model(root / "trimmed" / "docs" / "use_cases").records}
    assert trimmed_ucs == healthy_ucs - set(trimmed["removed_use_cases"])

    healthy_reqs = {r.id for r in load_requirements(root / "healthy" / "docs" / "requirements")}
    trimmed_reqs = {r.id for r in load_requirements(root / "trimmed" / "docs" / "requirements")}
    assert trimmed_reqs == healthy_reqs - set(trimmed["removed_requirements"])


@pytest.mark.parametrize("project", PROJECTS)
def test_ground_truth_references_existing_requirements(project: str) -> None:
    truth = _truth(project)
    for variant, spec in truth["variants"].items():
        ids = [r.id for r in load_requirements(TOY_PROJECTS / project / spec["requirements"])]
        assert len(ids) == len(set(ids)), f"{variant}: identificativi duplicati"
        referenced = {
            req_id for row in truth["use_cases"] for req_id in row[f"matched_reqs_{variant}"]
        }
        referenced |= {r["req_id"] for r in spec["expected_gold_plating"] + spec["expected_dangling_traces"]}
        assert referenced <= set(ids), f"{variant}: requisiti assenti {referenced - set(ids)}"


@pytest.mark.parametrize("variant", ("healthy", "anomalous"))
def test_itrust_inferred_tracing_gives_same_statuses(variant: str) -> None:
    """Ignorando le righe 'Source:' il motore deve arrivare agli stessi esiti per inferenza."""
    truth = _truth("itrust")
    spec = truth["variants"][variant]
    root = TOY_PROJECTS / "itrust"
    report = verify_traceability(
        load_model(root / spec["use_cases"]).records,
        load_requirements(root / spec["requirements"]),
        actor_aliases={"hcp": ["health care professional"]},
        use_declared_traces=False,
    )
    expected = {row["uc_id"]: row[f"expected_{variant}_status"] for row in truth["use_cases"]}
    assert {row["uc_id"]: row["status"] for row in report["use_cases"]} == expected
    assert report["language"] == "en"


def test_itrust_anomalies_use_declared_links_and_expected_discrepancy_kinds() -> None:
    root = TOY_PROJECTS / "itrust"
    report = verify_traceability(
        load_model(root / "healthy" / "docs" / "use_cases").records,
        load_requirements(root / "benchmark" / "requirements_anomalies.md"),
    )
    links = {row["uc_id"]: row["matched_requirements"] for row in report["use_cases"]}
    assert all(m["link_origin"] == "declared" for m in links["UC1"])
    kinds = {d["kind"] for row in report["use_cases"] for d in row["discrepancies"]}
    assert {"ACTOR_INVERSION", "NEGATED_OBLIGATION", "ORPHAN_USE_CASE"} <= kinds


def test_eanci_healthy_project_is_the_dev_split_of_the_dataset() -> None:
    """healthy/docs/use_cases di eANCI coincide con quanto il convertitore produce dal dataset."""
    from converter.xmi import to_xmi

    eanci = TOY_PROJECTS / "eanci"
    dataset = eanci / "dataset"
    use_cases = eanci / "healthy" / "docs" / "use_cases"
    records = [
        json.loads(line)
        for line in (dataset / "uc.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    dev = set(json.loads((dataset / "split.json").read_text(encoding="utf-8"))["dev"])
    dev_records = [r for r in records if r["artifact_id"] in dev]
    by_id = {r["id"]: r for r in records}

    assert sorted(p.stem for p in use_cases.glob("UC-*.md")) == sorted(r["id"] for r in dev_records)
    for record in dev_records:
        card = use_cases / f"{record['id']}.md"
        assert card.read_bytes() == (dataset / "uc_markdown" / card.name).read_bytes()
    expected_xmi = to_xmi(dev_records, by_id, model_name="eANCI_dev")
    assert (use_cases / "eanci_dev.xmi").read_text(encoding="utf-8") == expected_xmi
