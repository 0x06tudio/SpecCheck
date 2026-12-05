"""Test di regressione del prototipo eANCI.

Eseguire con:
    $env:EANCI_PATH = "C:\\percorso\\a\\eANCI"
    python -m pytest tests -q
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from speccheck.ingest.rtf import to_text
from speccheck.normalize.extract import build_uc, make_id
from speccheck.normalize.sections import split_sections

EANCI = Path(os.environ.get("EANCI_PATH", "eANCI"))
pytestmark = pytest.mark.skipif(
    not (EANCI / "uc").is_dir(),
    reason="test di integrazione sul dataset eANCI esterno (impostare EANCI_PATH)",
)


@pytest.fixture(scope="module")
def records() -> dict[str, tuple[dict, list[str], list[str]]]:
    texts: dict[str, str] = {}
    for path in sorted((EANCI / "uc").glob("EA*.txt")):
        if path.stem == "EAnic-first":
            continue
        texts[path.stem] = to_text(path.read_bytes())

    name_index: dict[str, list[str]] = {}
    for stem, text in texts.items():
        name = (split_sections(text).get("name") or [""])[0]
        name_index.setdefault(name, []).append(make_id(stem))

    out: dict[str, tuple[dict, list[str], list[str]]] = {}
    for stem, text in texts.items():
        out[stem] = build_uc(
            stem,
            text,
            f"uc/{stem}.txt",
            "0" * 64,
            name_index,
            {
                "CancellaImpiegato": "UC-EA-005",
                "PagamentoMulta": "UC-EA-125",
                "PrenotazioneColloquioAnnullata": "UC-EA-070",
                "SerivizioNonDisponibile": "UC-EA-139",
                "SevizioNonDisponibile": "UC-EA-139",
                "VisualizzaPratica": "UC-EA-041",
            },
        )
    return out


def test_inventory_counts() -> None:
    assert len(list((EANCI / "uc").glob("EA*.txt"))) == 140
    assert len(list((EANCI / "cc").glob("EA*.txt"))) == 55


def test_no_rtf_residue() -> None:
    for path in sorted((EANCI / "uc").glob("EA*.txt")):
        text = to_text(path.read_bytes())
        assert "\\'" not in text, path.name
        assert "{" not in text and "}" not in text, path.name


def test_ea1(records: dict) -> None:
    record, _, errors = records["EA1"]
    assert not errors
    assert record["name"] == "AutenticazioneAmministratore"
    assert len(record["main_flow"]) == 4
    assert len(record["quality_reqs"]) == 2
    assert record["includes"] == ["UC-EA-138", "UC-EA-139"]
    assert [alternative["outcome"] for alternative in record["alternatives"]] == [
        "UC-EA-138",
        "UC-EA-139",
    ]


def test_ea22(records: dict) -> None:
    record, _, errors = records["EA22"]
    assert not errors
    assert len(record["quality_reqs"]) == 7
    assert record["includes"] == ["UC-EA-138", "UC-EA-139"]
    assert len(record["alternatives"]) == 2


def test_ea30(records: dict) -> None:
    record, _, errors = records["EA30"]
    assert not errors
    assert record["name"] == "RichiestaCartaDiIdentita"
    assert len(record["main_flow"]) == 6
    assert record["quality_reqs"] == []
    assert record["actors"]["secondary"] == ["ACT-IMPIEGATO"]
    assert record["includes"] == ["UC-EA-139"]
    assert len(record["alternatives"]) == 1


def test_extends_is_not_an_include(records: dict) -> None:
    record, _, errors = records["EA62"]
    assert not errors
    assert record["extends"] == ["UC-EA-071"]
    assert record["includes"] == []


def test_plural_include_list(records: dict) -> None:
    record, _, errors = records["EA42"]
    assert not errors
    assert len(record["includes"]) == 8
    assert "UC-EA-049" in record["includes"]
    assert "UC-EA-057" in record["includes"]


def test_include_in_postcondition(records: dict) -> None:
    record, _, errors = records["EA96"]
    assert not errors
    assert {"UC-EA-098", "UC-EA-110"} <= set(record["includes"])


def test_prose_after_relation_is_not_a_uc(records: dict) -> None:
    record, _, errors = records["EA119"]
    assert not errors
    assert record["extends"] == ["UC-EA-118"]


def test_relation_list_with_manual_alias(records: dict) -> None:
    record, _, errors = records["EA126"]
    assert not errors
    assert len(record["extends"]) == 6
    assert "UC-EA-125" in record["extends"]


def test_unresolved_relation_is_preserved(records: dict) -> None:
    for stem in ["EA4", "EA11"]:
        record, _, _ = records[stem]
        assert any("RicercaCittadino" in note for note in record["notes"]), stem


def test_requirement_ids_are_unique(records: dict) -> None:
    from speccheck.normalize.derive import derive

    requirements = [
        requirement
        for record, _, errors in records.values()
        if not errors
        for requirement in derive(record)
    ]
    ids = [requirement["id"] for requirement in requirements]
    assert len(ids) == len(set(ids))


def test_identifiers_are_unique(records: dict) -> None:
    ids = [record["id"] for record, _, _ in records.values()]
    assert len(ids) == 139
    assert len(set(ids)) == 139


def test_every_step_has_subject(records: dict) -> None:
    for record, _, _ in records.values():
        for step in record["main_flow"]:
            assert step["subject"] is not None, f"{record['id']} S{step['step']:02d}"


def test_exactly_16_uc_need_manual_fix(records: dict) -> None:
    broken = [stem for stem, (_, _, errors) in records.items() if errors]
    assert len(broken) == 16
    assert "EA25" in broken


def test_mermaid_roundtrip(records: dict) -> None:
    from speccheck.report.mermaid import expected, parse_mermaid, to_mermaid

    for stem in ["EA1", "EA22", "EA30", "EA62", "EA67"]:
        record, _, _ = records[stem]
        nodes, edges = parse_mermaid(to_mermaid(record))
        expected_nodes, expected_edges = expected(record)
        assert nodes == expected_nodes, stem
        assert edges == expected_edges, stem
