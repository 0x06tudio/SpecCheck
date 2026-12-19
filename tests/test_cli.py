"""CLI del sidecar: comandi di prodotto, codici di uscita ed errori strutturati."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from sidecar.cli import main

ROOT = Path(__file__).resolve().parents[1]
EANCI = ROOT / "toy-projects" / "eanci"
ITRUST = ROOT / "toy-projects" / "itrust"


def _copy_itrust(tmp_path: Path) -> Path:
    """Copia il toy project iTrust (healthy + benchmark) e restituisce il progetto healthy."""
    target = tmp_path / "itrust"
    shutil.copytree(ITRUST, target, ignore=shutil.ignore_patterns("ir.json", "reports"))
    return target / "healthy"


def test_cli_init_is_idempotent_and_protects_existing_config(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "AGENTS.md").write_text("# Regole esistenti\n", encoding="utf-8")
    assert main(["init", "--use-cases", "uc", "--requirements", "req.md"]) == 0
    config = json.loads((tmp_path / ".speccheck" / "config.json").read_text(encoding="utf-8"))
    assert config["paths"]["use_cases"] == "uc"
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.startswith("# Regole esistenti") and "speccheck:begin" in agents
    assert main(["init"]) == 1
    assert "E_ALREADY_INITIALIZED" in capsys.readouterr().err
    assert main(["init", "--force"]) == 0
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8").count("speccheck:begin") == 1


def test_cli_end_to_end_on_external_project(tmp_path: Path, monkeypatch, capsys) -> None:
    project = _copy_itrust(tmp_path)
    monkeypatch.chdir(project)

    assert main(["ingest", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "ok" and payload["use_cases"] == 8
    assert (project / ".speccheck" / "ir.json").exists()

    assert main(["ingest"]) == 0
    assert "9 file invariati" in capsys.readouterr().out

    assert main(["lint"]) == 0
    assert main(["show", "--id", "UC3"]) == 0
    assert "Authenticate user" in capsys.readouterr().out

    report = project / ".speccheck" / "reports" / "anomalies.json"
    html = project / ".speccheck" / "reports" / "anomalies.html"
    code = main(
        [
            "verify-uc-req",
            "--requirements", "../benchmark/requirements_anomalies.md",
            "--truth", "../benchmark/truth.json",
            "--truth-variant", "anomalous",
            "--out", str(report),
            "--html", str(html),
            "--no-color",
            "--fail-on-discrepancies",
        ]
    )
    assert code == 3
    out = capsys.readouterr().out
    assert "STATO DI AVANZAMENTO" in out and "TRACCE PENDENTI" in out
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["metrics"]["accuracy"] == 1.0
    assert data["protocol"] == "1.0" and data["language"] == "en"
    assert "<!DOCTYPE html>" in html.read_text(encoding="utf-8")

    assert main(["verify-uc-req", "--no-color", "--fail-on-discrepancies"]) == 0
    assert main(["dashboard", "--report", str(report), "--no-color"]) == 0


def test_cli_version_and_structured_errors(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["version"]) == 0
    info = json.loads(capsys.readouterr().out)
    assert info["name"] == "speccheck" and info["protocol"] == "1.0"
    assert main(["ingest", "--input", "missing", "--format", "json"]) == 1
    error = json.loads(capsys.readouterr().out)
    assert error["status"] == "error" and error["code"] == "E_INPUT_NOT_FOUND"


def test_sidecar_does_not_need_converter_dependencies() -> None:
    """Il sidecar deve rispondere anche senza le dipendenze del convertitore eANCI (striprtf)."""
    import subprocess
    import sys

    code = (
        "import sys; sys.modules['striprtf'] = None; "
        "from sidecar.cli import main; raise SystemExit(main(['version']))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["protocol"] == "1.0"


def test_cli_export_records_then_verify_and_dashboard(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(EANCI)
    records = tmp_path / "uc.jsonl"
    report = tmp_path / "report.json"

    assert main([
        "export",
        "--input", "healthy/docs/use_cases/eanci_dev.xmi",
        "--docs", "dataset/uc_markdown",
        "--out", str(records),
    ]) == 0
    assert len(records.read_text(encoding="utf-8").splitlines()) == 12

    code = main([
        "verify-uc-req",
        "--input", str(records),
        "--requirements", "benchmark/requirements_anomalies.md",
        "--truth", "benchmark/truth.json",
        "--truth-variant", "anomalous",
        "--out", str(report),
        "--no-color",
        "--fail-on-discrepancies",
    ])
    assert code == 3
    captured = capsys.readouterr().out
    assert "DISCREPANZE RILEVATE" in captured and "RF-GP-01" in captured

    assert main(["dashboard", "--report", str(report), "--no-color"]) == 0
    assert "UC-EA-037" in capsys.readouterr().out
