"""Test end-to-end del flusso verticale: import diagrammi -> verifica UC-requisiti -> dashboard."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from speccheck.cli import main
from speccheck.compare.verify import verify_traceability
from speccheck.ingest.diagrams import (
    load_use_cases_from_source,
    parse_mermaid_use_cases,
    parse_uc_markdown,
    parse_xmi_use_cases,
)
from speccheck.ingest.requirements_markdown import load_requirements, parse_requirements
from speccheck.report.dashboard import render_terminal_dashboard

ROOT = Path(__file__).resolve().parents[1]


def _validate_records(records: list[dict]) -> list[str]:
    schema = json.loads(
        (ROOT / "speccheck" / "schema" / "uc.schema.json").read_text(encoding="utf-8-sig")
    )
    validator = Draft202012Validator(schema)
    return [
        f"{record.get('id', '?')}: {error.json_path}: {error.message}"
        for record in records
        for error in validator.iter_errors(record)
    ]


def test_import_mermaid_diagram_matches_uc_schema() -> None:
    mmd_path = ROOT / "docs" / "diagrammi" / "generated" / "UC-EA-012.mmd"
    records = parse_mermaid_use_cases(mmd_path.read_text(encoding="utf-8"), mmd_path, ROOT)

    assert len(records) == 1
    record = records[0]
    assert record["id"] == "UC-EA-012"
    assert record["name"] == "ModificaEMailAmministratore"
    assert record["actors"]["primary"] == ["ACT-AMMINISTRATORE"]
    assert record["includes"] == ["UC-EA-138", "UC-EA-139"]
    assert record["diagram"]["format"] == "mermaid"
    assert _validate_records(records) == []


def test_import_mermaid_usecase_beta_syntax_matches_uc_schema() -> None:
    mmd = """\
usecase-beta
direction LR
actor Customer("Authorized Customer")
systemBoundary Service["Service Portal"]@{ type: package }:::system
  SignIn("Sign in")
  CreateAccount("Create account")
  ReviewApplication("Review application")
end
Customer --> SignIn
Customer --> CreateAccount
CreateAccount ..> : include SignIn
ReviewApplication ..> : extend CreateAccount
"""

    records = parse_mermaid_use_cases(mmd, Path("external_usecases.mmd"))
    by_name = {record["name"]: record for record in records}

    assert set(by_name) == {"Sign in", "Create account", "Review application"}
    assert by_name["Sign in"]["actors"]["system"] == "Service Portal"
    assert by_name["Sign in"]["actors"]["primary"] == ["ACT-AUTHORIZED-CUSTOMER"]
    assert by_name["Create account"]["includes"] == ["UC-IMP-001"]
    assert by_name["Review application"]["extends"] == ["UC-IMP-002"]
    assert _validate_records(records) == []


def test_import_xmi_with_markdown_docs_matches_uc_schema() -> None:
    xmi_path = ROOT / "docs" / "diagrammi" / "xmi" / "eanci_dev.xmi"
    docs_dir = ROOT / "docs" / "uc_markdown"
    records = load_use_cases_from_source(xmi_path, docs_dir=docs_dir)

    assert len(records) == 12
    assert _validate_records(records) == []
    by_id = {record["id"]: record for record in records}
    assert by_id["UC-EA-006"]["quality_reqs"]
    assert len(by_id["UC-EA-032"]["main_flow"]) == 4
    assert by_id["UC-EA-032"]["diagram"]["format"] == "xmi"


def test_import_xmi_accepts_alternate_prefixes_and_direct_uml_elements() -> None:
    xmi = """\
<xmi:XMI xmlns:xmi="http://www.omg.org/spec/XMI/20131001"
         xmlns:UML="http://www.omg.org/spec/UML/20131001">
  <UML:Model xmi:id="model" name="Sistema esterno">
    <packagedElement xmi:type="UML:Actor" xmi:id="actor" name="ACT-CITTADINO"/>
    <UML:UseCase xmi:id="login" name="UC-EXT-001 — Login">
      <UML:Include xmi:id="include" addition="verify"/>
    </UML:UseCase>
    <UML:UseCase xmi:id="verify" name="UC-EXT-002 — Verifica"/>
    <UML:Association xmi:id="association">
      <UML:ownedEnd xmi:id="actor-end" type="actor"/>
      <UML:ownedEnd xmi:id="use-case-end" type="login"/>
    </UML:Association>
  </UML:Model>
</xmi:XMI>
"""

    records = parse_xmi_use_cases(
        xmi,
        Path("external_export.xmi"),
        base_dir=ROOT,
        include_stubs=True,
    )
    by_id = {record["id"]: record for record in records}

    assert set(by_id) == {"UC-EXT-001", "UC-EXT-002"}
    assert by_id["UC-EXT-001"]["actors"]["system"] == "Sistema esterno"
    assert by_id["UC-EXT-001"]["actors"]["primary"] == ["ACT-CITTADINO"]
    assert by_id["UC-EXT-001"]["includes"] == ["UC-EXT-002"]
    assert _validate_records(records) == []


def test_parse_uc_markdown_extracts_full_structure() -> None:
    md_path = ROOT / "docs" / "uc_markdown" / "UC-EA-019.md"
    record = parse_uc_markdown(md_path.read_text(encoding="utf-8"), md_path, ROOT)

    assert record["id"] == "UC-EA-019"
    assert record["actors"]["primary"] == ["ACT-CITTADINO"]
    assert len(record["main_flow"]) == 4
    assert len(record["quality_reqs"]) == 2
    assert _validate_records([record]) == []


def test_verify_ignores_editorial_omission_notes_and_detects_gold_plating() -> None:
    ucs = load_use_cases_from_source(
        ROOT / "docs" / "diagrammi" / "xmi" / "eanci_dev.xmi",
        docs_dir=ROOT / "docs" / "uc_markdown",
    )
    reqs = load_requirements(
        ROOT / "dataset" / "eanci" / "benchmark" / "dev_requirements_anomalies.md"
    )
    truth = json.loads(
        (ROOT / "dataset" / "eanci" / "benchmark" / "dev_anomalies_truth.json").read_text(
            encoding="utf-8-sig"
        )
    )
    expected = {row["uc_id"]: row["expected_anomalous_status"] for row in truth["use_cases"]}

    report = verify_traceability(ucs, reqs)
    actual = {row["uc_id"]: row["status"] for row in report["use_cases"]}

    assert actual == expected
    untraced_ids = {item["req_id"] for item in report["untraced_requirements"]}
    assert untraced_ids == {"RF-GP-01", "RNF-GP-02"}


def test_verify_with_hostile_nli_on_unrelated_requirements_does_not_flip_covered() -> None:
    class HostileUnrelatedScorer:
        """Simula mDeBERTa che produce contraddizioni su coppie fuori contesto."""

        def score_many(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
            results = []
            for premise, hypothesis in pairs:
                if "modifica e-mail" in premise.lower() or "aggiornamento" in premise.lower():
                    results.append({"entailment": 0.95, "contradiction": 0.01, "neutral": 0.04})
                else:
                    results.append({"entailment": 0.01, "contradiction": 0.98, "neutral": 0.01})
            return results

    mmd_path = ROOT / "docs" / "diagrammi" / "generated" / "UC-EA-012.mmd"
    ucs = load_use_cases_from_source(mmd_path, docs_dir=ROOT / "docs" / "uc_markdown")
    reqs = parse_requirements(
        "### RF-DEV-02 — Aggiornamento indirizzo e-mail Amministratore\n"
        "Un amministratore autenticato deve poter accedere al form di modifica e-mail, "
        "inserire il nuovo indirizzo e confermare l'aggiornamento; il sistema salva la "
        "nuova e-mail e gestisce errori tramite `DatiErrati` o `ServizioNonDisponibile`.\n\n"
        "### RF-OTHER-99 — Rifiuto Carta d'Identità\n"
        "Il cittadino rifiuta la pratica senza inviare notifiche.\n"
    )

    report = verify_traceability(ucs, reqs, scorer=HostileUnrelatedScorer(), nli_threshold=0.7)
    assert report["use_cases"][0]["status"] == "COVERED"
    assert [m["id"] for m in report["use_cases"][0]["matched_requirements"]] == ["RF-DEV-02"]
    assert [u["req_id"] for u in report["untraced_requirements"]] == ["RF-OTHER-99"]


def test_terminal_dashboard_renders_discrepancies_and_untraced() -> None:
    ucs = load_use_cases_from_source(
        ROOT / "docs" / "diagrammi" / "xmi" / "eanci_dev.xmi",
        docs_dir=ROOT / "docs" / "uc_markdown",
    )
    reqs = load_requirements(
        ROOT / "dataset" / "eanci" / "benchmark" / "dev_requirements_anomalies.md"
    )
    report = verify_traceability(ucs, reqs)
    text = render_terminal_dashboard(report, use_color=False)

    assert "SPECCHECK" in text
    assert "UC-EA-032" in text
    assert "CONTRADICTION" in text
    assert "UC-EA-041" in text
    assert "MISSING" in text
    assert "RF-GP-01" in text
    assert "RNF-GP-02" in text


def test_cli_vertical_flow_import_verify_and_dashboard(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    monkeypatch.chdir(ROOT)
    imported_jsonl = tmp_path / "imported_uc.jsonl"
    report_json = tmp_path / "report.json"

    monkeypatch.setattr(
        "sys.argv",
        [
            "speccheck",
            "import-diagrams",
            "--input",
            "docs/diagrammi/xmi/eanci_dev.xmi",
            "--docs",
            "docs/uc_markdown",
            "--out",
            str(imported_jsonl),
        ],
    )
    assert main() == 0
    assert imported_jsonl.exists()

    monkeypatch.setattr(
        "sys.argv",
        [
            "speccheck",
            "verify-uc-req",
            "--input",
            str(imported_jsonl),
            "--requirements",
            "dataset/eanci/benchmark/dev_requirements_anomalies.md",
            "--truth",
            "dataset/eanci/benchmark/dev_anomalies_truth.json",
            "--truth-field",
            "matched_reqs_anomalous",
            "--out",
            str(report_json),
            "--no-color",
            "--fail-on-discrepancies",
        ],
    )
    assert main() == 3
    captured = capsys.readouterr().out
    assert "DISCREPANZE RILEVATE" in captured
    assert "RF-GP-01" in captured
    assert report_json.exists()

    monkeypatch.setattr(
        "sys.argv",
        ["speccheck", "dashboard", "--report", str(report_json), "--no-color"],
    )
    assert main() == 0
    dash_out = capsys.readouterr().out
    assert "UC-EA-037" in dash_out
