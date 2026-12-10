"""Test per parsing dei requisiti e retrieval UC-requisiti."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from speccheck.ingest.requirements_markdown import parse_requirements
from speccheck.retrieve.hybrid import HybridRetriever

ROOT = Path(__file__).resolve().parents[1]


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


def test_hybrid_retriever_can_rank_semantic_match_without_shared_terms() -> None:
    vectors = {
        "richiesta smarrita": [1.0, 0.0],
        "nuvola blu": [0.0, 1.0],
        "query non lessicale": [0.9, 0.1],
    }

    def encoder(texts: list[str]) -> list[list[float]]:
        return [vectors[text] for text in texts]

    retriever = HybridRetriever(
        ["R1", "R2"],
        ["richiesta smarrita", "nuvola blu"],
        encoder=encoder,
        lexical_weight=0.0,
    )
    ranked = retriever.rank("query non lessicale", limit=2)

    assert ranked[0]["id"] == "R1"
    assert ranked[0]["semantic_score"] > ranked[1]["semantic_score"]


def test_clean_dev_benchmark_parses_all_independent_requirements() -> None:
    requirements = parse_requirements(
        (ROOT / "dataset/eanci/benchmark/dev_requirements_clean.md").read_text(
            encoding="utf-8-sig"
        )
    )
    truth = json.loads(
        (ROOT / "dataset/eanci/benchmark/dev_anomalies_truth.json").read_text(
            encoding="utf-8-sig"
        )
    )

    assert len(requirements) == 16
    assert len({requirement.id for requirement in requirements}) == 16
    assert {requirement.id for requirement in requirements} >= {
        requirement_id
        for row in truth["use_cases"]
        for requirement_id in row["matched_reqs_clean"]
    }


def test_anomalous_dev_benchmark_parses_requirements_and_gold_plating() -> None:
    requirements = parse_requirements(
        (ROOT / "dataset/eanci/benchmark/dev_requirements_anomalies.md").read_text(
            encoding="utf-8-sig"
        )
    )

    assert len(requirements) == 14
    assert {"RF-GP-01", "RNF-GP-02"} <= {
        requirement.id for requirement in requirements
    }
