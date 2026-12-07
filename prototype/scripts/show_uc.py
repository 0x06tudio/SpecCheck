r"""Mostra un caso d'uso del dataset in forma leggibile.

Eseguire da `prototype/`:
    ..\.venv-prototype\Scripts\python.exe scripts\show_uc.py EA1
    ..\.venv-prototype\Scripts\python.exe scripts\show_uc.py EA1 --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset" / "eanci"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact_id")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in (DATA / "uc.jsonl").read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    record = next(
        (row for row in rows if row["artifact_id"] == args.artifact_id), None
    )
    if record is None:
        print(f"UC non trovato: {args.artifact_id}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return 0

    actors = record["actors"]
    print(f"{record['id']}  {record['name']}")
    print(f"attori: {', '.join(actors['primary'] + actors['secondary'])}")
    print("precondizioni:")
    for condition in record["preconditions"]:
        print(f"  - {condition}")
    print("flusso principale:")
    for step in record["main_flow"]:
        print(f"  {step['step']}. [{step['subject']}] {step['action']}")
    print("requisiti di qualita:")
    for quality in record["quality_reqs"]:
        print(f"  {quality['id']} {quality['checks']}: {quality['constraint']}")
    print(f"include: {record['includes'] or '-'}")
    print(f"estende: {record['extends'] or '-'}")
    print("alternative:")
    for alternative in record["alternatives"]:
        print(f"  {alternative['id']} -> {alternative['outcome']}")
    print(f"note: {record['notes'] or '-'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
