"""Acquisizione: diagrammi dei casi d'uso (Mermaid, PlantUML, XMI), schede Markdown e requisiti."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from sidecar.cli import validate_records
from sidecar.ingest.diagrams import (
    configure_ids,
    load_model,
    parse_mermaid_diagram,
    parse_plantuml_diagram,
    parse_uc_markdown,
    parse_xmi_diagram,
)
from sidecar.ingest.requirements_markdown import parse_requirements

ROOT = Path(__file__).resolve().parents[1]
EANCI = ROOT / "toy-projects" / "eanci"
ITRUST_USE_CASES = ROOT / "toy-projects" / "itrust" / "healthy" / "docs" / "use_cases"


@pytest.fixture(autouse=True)
def _default_ids():
    configure_ids(None)
    yield
    configure_ids(None)


# ---------------------------------------------------------------------------
# Diagrammi
# ---------------------------------------------------------------------------


def test_import_mermaid_diagram_matches_uc_schema() -> None:
    mmd_path = EANCI / "dataset" / "diagrams" / "mermaid" / "UC-EA-012.mmd"
    records = parse_mermaid_diagram(mmd_path.read_text(encoding="utf-8"), mmd_path, ROOT).records

    assert len(records) == 1
    record = records[0]
    assert record["id"] == "UC-EA-012"
    assert record["name"] == "ModificaEMailAmministratore"
    assert record["actors"]["primary"] == ["ACT-AMMINISTRATORE"]
    assert record["includes"] == ["UC-EA-138", "UC-EA-139"]
    assert record["diagram"]["format"] == "mermaid"
    assert validate_records(records) == []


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

    records = parse_mermaid_diagram(mmd, Path("external_usecases.mmd")).records
    by_name = {record["name"]: record for record in records}

    assert set(by_name) == {"Sign in", "Create account", "Review application"}
    assert by_name["Sign in"]["actors"]["system"] == "Service Portal"
    assert by_name["Sign in"]["actors"]["primary"] == ["ACT-AUTHORIZED-CUSTOMER"]
    assert by_name["Create account"]["includes"] == ["UC-IMP-001"]
    assert by_name["Review application"]["extends"] == ["UC-IMP-002"]
    assert validate_records(records) == []


def test_mermaid_example_from_ingestion_study() -> None:
    mmd = """flowchart LR
    Utente([Utente])
    Admin([Amministratore])
    subgraph Sistema
        UC1(UC-01 Effettua login)
        UC2(UC-02 Gestisci utenti)
    end
    Utente --> UC1
    Admin --> UC2
    UC2 -.->|include| UC1
    Admin -->|generalizza| Utente
"""
    parsed = parse_mermaid_diagram(mmd, Path("esempio.mmd"))
    by_id = {r["id"]: r for r in parsed.records}
    assert by_id["UC-01"]["name"] == "Effettua login"
    assert by_id["UC-02"]["includes"] == ["UC-01"]
    assert by_id["UC-02"]["actors"]["primary"] == ["ACT-AMMINISTRATORE"]
    assert {"source_id": "ACT-AMMINISTRATORE", "target_id": "ACT-UTENTE", "kind": "generalization"} in parsed.relations


def test_vlm_header_marks_provenance() -> None:
    mmd = "%% speccheck: extraction=vlm confidence=0.6 source=diagram.png\nflowchart LR\n  A([User])\n  U(UC-01 Login)\n  A --> U\n"
    record = parse_mermaid_diagram(mmd, Path("from_png.mmd")).records[0]
    assert record["provenance"]["extraction_method"] == "vlm"
    assert record["provenance"]["confidence"] == 0.6
    assert record["diagram"]["origin"] == "vlm"


def test_configurable_use_case_id_pattern() -> None:
    configure_ids(r"\bCU-\d{2}\b")
    parsed = parse_mermaid_diagram("flowchart LR\n  A([Cliente])\n  X(CU-07 Paga ordine)\n  A --> X\n", Path("p.mmd"))
    assert parsed.records[0]["id"] == "CU-07"


def test_plantuml_aliases_relations_and_generalization() -> None:
    parsed = parse_plantuml_diagram(
        (ITRUST_USE_CASES / "itrust_use_cases.puml").read_text(encoding="utf-8"),
        Path("itrust_use_cases.puml"),
    )
    by_id = {r["id"]: r for r in parsed.records}
    assert set(by_id) == {"UC1", "UC2", "UC3", "UC4", "UC10", "UC22", "UC28", "UC33"}
    assert by_id["UC1"]["name"] == "Create patient"
    assert by_id["UC1"]["includes"] == ["UC3"]
    assert by_id["UC3"]["actors"]["primary"] == ["ACT-PATIENT", "ACT-HCP"]
    assert by_id["UC1"]["actors"]["system"] == "iTrust Medical Records"
    assert {"source_id": "ACT-LHCP", "target_id": "ACT-HCP", "kind": "generalization"} in parsed.relations
    assert parsed.warnings == []


def test_plantuml_reports_missing_enduml() -> None:
    with pytest.raises(ValueError, match="@enduml"):
        parse_plantuml_diagram("@startuml\nactor A\n", Path("broken.puml"))


def test_import_xmi_with_markdown_docs_matches_uc_schema() -> None:
    xmi_path = EANCI / "healthy" / "docs" / "use_cases" / "eanci_dev.xmi"
    docs_dir = EANCI / "dataset" / "uc_markdown"
    records = load_model(xmi_path, docs_dir=docs_dir).records

    assert len(records) == 12
    assert validate_records(records) == []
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

    records = parse_xmi_diagram(
        xmi,
        Path("external_export.xmi"),
        base_dir=ROOT,
        include_stubs=True,
    ).records
    by_id = {record["id"]: record for record in records}

    assert set(by_id) == {"UC-EXT-001", "UC-EXT-002"}
    assert by_id["UC-EXT-001"]["actors"]["system"] == "Sistema esterno"
    assert by_id["UC-EXT-001"]["actors"]["primary"] == ["ACT-CITTADINO"]
    assert by_id["UC-EXT-001"]["includes"] == ["UC-EXT-002"]
    assert validate_records(records) == []


# ---------------------------------------------------------------------------
# Schede Markdown e cartelle miste
# ---------------------------------------------------------------------------


def test_parse_uc_markdown_extracts_full_structure() -> None:
    md_path = EANCI / "dataset" / "uc_markdown" / "UC-EA-019.md"
    record = parse_uc_markdown(md_path.read_text(encoding="utf-8"), md_path, ROOT)

    assert record["id"] == "UC-EA-019"
    assert record["actors"]["primary"] == ["ACT-CITTADINO"]
    assert len(record["main_flow"]) == 4
    assert len(record["quality_reqs"]) == 2
    assert validate_records([record]) == []


def test_english_markdown_use_case_card() -> None:
    record = parse_uc_markdown(
        (ITRUST_USE_CASES / "UC10.md").read_text(encoding="utf-8"),
        Path("UC10.md"),
    )
    assert record["id"] == "UC10"
    assert record["actors"]["primary"] == ["ACT-HCP"]
    assert len(record["main_flow"]) == 3
    assert [alt["id"] for alt in record["alternatives"]] == ["UC10.E1", "UC10.E2"]
    assert record["description"].startswith("The HCP enters")


def test_directory_merges_diagram_and_cards_and_keeps_going_on_errors(tmp_path: Path) -> None:
    project = tmp_path / "uc"
    shutil.copytree(ITRUST_USE_CASES, project)
    (project / "broken.xmi").write_text("<xmi:XMI", encoding="utf-8")
    (project / "photo.png").write_bytes(b"\x89PNG")
    result = load_model(project)
    assert len(result.records) == 8
    assert result.errors and "broken.xmi" in result.errors[0]
    assert any("immagine" in w for w in result.warnings)
    uc3 = next(r for r in result.records if r["id"] == "UC3")
    assert uc3["diagram"]["format"] == "plantuml"
    assert len(uc3["main_flow"]) == 4  # arricchito dalla scheda Markdown


# ---------------------------------------------------------------------------
# Requisiti
# ---------------------------------------------------------------------------


def test_parse_requirements_preserves_markdown_body_and_ids() -> None:
    parsed = parse_requirements(
        "# Spec\n\n## Area\n\n"
        "### RF-DEV-01 — Accesso\nIl sistema autentica l'impiegato.\n\n"
        "### RNF-DEV-01 — Password\n- Lunghezza minima di otto caratteri.\n"
    )

    assert [requirement.id for requirement in parsed] == [
        "RF-DEV-01",
        "RNF-DEV-01",
    ]
    assert parsed[0].title == "Accesso"
    assert "autentica l'impiegato" in parsed[0].text
    assert "Lunghezza minima" in parsed[1].document


def test_parse_requirements_rejects_duplicate_ids() -> None:
    with pytest.raises(ValueError, match="duplicato"):
        parse_requirements(
            "### RF-DEV-01 — Primo\nTesto.\n### RF-DEV-01 — Duplicato\nAltro testo."
        )


def test_requirement_formats_and_declared_traces() -> None:
    reqs = parse_requirements(
        "# SRS\n## Functional\n"
        "### FR-1: Login\nThe user logs in.\n- **Source:** UC-01, UC-02\n- **Priority:** Must\n"
        "## Non-functional requirements\n"
        "### PERF-2 — Response time\nPages load in 2 seconds.\nFonte: UC-01\n"
        "- **R-03** — Logout: the user logs out.\n"
    )
    by_id = {r.id: r for r in reqs}
    assert by_id["FR-1"].traces == ("UC-01", "UC-02")
    assert "Source" not in by_id["FR-1"].text
    assert by_id["FR-1"].metadata["priority"] == "Must"
    assert by_id["PERF-2"].is_nonfunctional  # dalla sezione
    assert by_id["PERF-2"].traces == ("UC-01",)
    assert by_id["R-03"].title == "Logout" and by_id["R-03"].text == "the user logs out."
