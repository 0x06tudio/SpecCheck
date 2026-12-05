r"""Verifica i numeri attesi del dataset eANCI.

Eseguire da `prototype/`:
    ..\.venv-prototype\Scripts\python.exe scripts\check.py

Se un numero cambia per una modifica voluta, aggiornare `EXPECTED` e motivarlo
nel commit. Un fallimento non si "aggiusta" a mano sul dataset.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "eanci"

EXPECTED = {
    "uc": 139,
    "valid": 139,
    "manual_review": 0,
    "steps": 567,
    "includes": 181,
    "extends": 26,
    "alternatives": 168,
    "quality": 100,
    "requirements": 835,
    "links": 567,
    "link_sources": 39,
    "link_targets": 55,
    "dev": 12,
    "test": 27,
    "diagrams": 139,
    "unresolved_relations": 3,
    "evaluated_uc": 39,
}


def read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    manifest = read_json(DATA / "manifest.json")
    uc = read_jsonl(DATA / "uc.jsonl")
    valid = read_jsonl(DATA / "uc_valid.jsonl")
    requirements = read_jsonl(DATA / "req.jsonl")
    links = read_jsonl(DATA / "links.jsonl")
    split = read_json(DATA / "split.json")
    review = read_json(DATA / "manual_review.json")
    issues = read_json(DATA / "issues.json")
    baseline = read_json(ROOT / "bench" / "baseline.json")
    diagrams = list((ROOT / "docs" / "diagrammi" / "generated").glob("*.mmd"))

    actual = {
        "uc": manifest["counts"]["uc"],
        "valid": len(valid),
        "manual_review": len(review),
        "steps": sum(len(record["main_flow"]) for record in uc),
        "includes": sum(len(record["includes"]) for record in uc),
        "extends": sum(len(record["extends"]) for record in uc),
        "alternatives": sum(len(record["alternatives"]) for record in uc),
        "quality": sum(len(record["quality_reqs"]) for record in uc),
        "requirements": len(requirements),
        "links": len(links),
        "link_sources": len({link["source"] for link in links}),
        "link_targets": len({link["target"] for link in links}),
        "dev": len(split["dev"]),
        "test": len(split["test"]),
        "diagrams": len(diagrams),
        "unresolved_relations": sum(
            1
            for issue in issues
            for warning in issue["warnings"]
            if warning.startswith("relazione non risolta")
        ),
        "evaluated_uc": baseline["evaluated_uc"],
    }

    failures = 0
    for key, expected in EXPECTED.items():
        value = actual[key]
        status = "OK  " if value == expected else "FAIL"
        if value != expected:
            failures += 1
        print(f"{status} {key:22} {value:>4}  (atteso {expected})")

    unique_requirements = len({requirement["id"] for requirement in requirements})
    if unique_requirements != len(requirements):
        failures += 1
        print(
            f"FAIL id requisiti duplicati: {len(requirements) - unique_requirements}"
        )
    else:
        print(f"OK   id requisiti unici     {unique_requirements:>4}")

    error_kinds = Counter(error for issue in review for error in issue["errors"])
    if error_kinds != {}:
        failures += 1
        print(f"FAIL errori manuali: {dict(error_kinds)}")
    else:
        print("OK   errori manuali         0")

    metrics = {
        "precision_at_k": 0.5641,
        "recall_at_k": 0.2204,
        "mrr": 0.7128,
        "hit_at_1": 0.5897,
        "hit_at_k": 0.8974,
    }
    for key, expected in metrics.items():
        if baseline[key] != expected:
            failures += 1
            print(f"FAIL baseline.{key}: {baseline[key]} (atteso {expected})")
    if not failures:
        print("PASS: dataset coerente con la baseline del 1/12/2026")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
