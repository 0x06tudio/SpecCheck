"""Motore di verifica UC -> requisiti e dashboard a terminale."""

from __future__ import annotations

from pathlib import Path

from sidecar.compare.verify import canonical_uc_key, verify_traceability
from sidecar.ingest.diagrams import load_model
from sidecar.ingest.requirements_markdown import load_requirements, parse_requirements
from sidecar.lang import detect_language
from sidecar.report.dashboard import render_terminal_dashboard

ROOT = Path(__file__).resolve().parents[1]
EANCI = ROOT / "toy-projects" / "eanci"


def test_sidecar_has_no_project_specific_vocabulary() -> None:
    """Nessun modulo del sidecar deve contenere termini di dominio dei toy project."""
    forbidden = (
        "datierrati", "servizionondisponibile", "sportell", "cittadino", "impiegato",
        "amministratore", "eanci", "itrust", "hcp",
    )
    for path in sorted((ROOT / "sidecar").rglob("*.py")):
        text = path.read_text(encoding="utf-8").lower()
        found = [word for word in forbidden if word in text]
        # "pratica non inizializzata" era una regola specifica di eANCI nel motore
        if path.parent.name in {"compare", "lang"} and "inizializz" in text:
            found.append("inizializz")
        assert not found, f"{path.relative_to(ROOT)} contiene vocabolario di progetto: {found}"


def test_language_detection() -> None:
    assert detect_language(["The HCP enters the MID of the patient and confirms the selection."]) == "en"
    assert detect_language(["Il cittadino inserisce i dati e il sistema salva la pratica."]) == "it"


def test_canonical_use_case_keys_are_tolerant() -> None:
    assert canonical_uc_key("UC-01") == canonical_uc_key("UC1") == canonical_uc_key("uc_01")
    assert canonical_uc_key("UC-EA-003") == canonical_uc_key("UC-EA-3")
    assert canonical_uc_key("UC10") != canonical_uc_key("UC1")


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

    mmd_path = EANCI / "dataset" / "diagrams" / "mermaid" / "UC-EA-012.mmd"
    ucs = load_model(mmd_path, docs_dir=EANCI / "dataset" / "uc_markdown").records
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
    ucs = load_model(
        EANCI / "healthy" / "docs" / "use_cases" / "eanci_dev.xmi",
        docs_dir=EANCI / "dataset" / "uc_markdown",
    ).records
    reqs = load_requirements(
        EANCI / "benchmark" / "requirements_anomalies.md"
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
