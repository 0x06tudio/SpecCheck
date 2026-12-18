"""Costruzione della rappresentazione intermedia (IR) di progetto.

L'IR è il contratto dati tra l'acquisizione (parser deterministici o VLM) e i
moduli di verifica: è indipendente dal formato sorgente e contiene

* ``sources``: file acquisiti con checksum SHA-256 (aggiornamento incrementale);
* ``actors`` e ``use_cases`` (record conformi a ``uc.schema.json``);
* ``relations``: association / include / extend / generalization;
* ``diagnostics``: avvisi ed errori di acquisizione.

Lo schema è in ``schema/ir.schema.json``.
"""

from __future__ import annotations

import re

from .. import __version__
from ..ingest.diagrams import LoadResult

IR_SCHEMA_VERSION = "1.0"


def _actor_display(actor_id: str) -> str:
    return actor_id[4:].replace("-", " ").title() if actor_id.startswith("ACT-") else actor_id


def build_ir(result: LoadResult, project_name: str | None = None) -> dict:
    actors: dict[str, str] = {}
    for record in result.records:
        for actor in record["actors"]["primary"] + record["actors"]["secondary"]:
            actors.setdefault(actor, result.actors.get(actor) or _actor_display(actor))
    for actor_id, name in result.actors.items():
        actors.setdefault(actor_id, name)

    relations: list[dict] = []
    seen: set[tuple[str, str, str]] = set()

    def add(source: str, target: str, kind: str) -> None:
        key = (source, target, kind)
        if key not in seen:
            seen.add(key)
            relations.append({"source_id": source, "target_id": target, "kind": kind})

    for record in result.records:
        for actor in record["actors"]["primary"] + record["actors"]["secondary"]:
            add(actor, record["id"], "association")
        for target in record.get("includes", []):
            add(record["id"], target, "include")
        for target in record.get("extends", []):
            add(record["id"], target, "extend")
        for target in record.get("generalizes", []):
            add(record["id"], target, "generalization")
    for relation in result.relations:
        if relation["kind"] == "generalization" and relation["source_id"].startswith("ACT-"):
            add(relation["source_id"], relation["target_id"], "generalization")

    system_names = {record["actors"]["system"] for record in result.records}
    system_name = result.system_name or (system_names.pop() if len(system_names) == 1 else None)
    return {
        "schema_version": IR_SCHEMA_VERSION,
        "generator": {"name": "speccheck", "version": __version__},
        "project": project_name,
        "system_name": system_name,
        "sources": result.sources,
        "actors": [{"id": key, "name": value} for key, value in sorted(actors.items())],
        "use_cases": result.records,
        "relations": relations,
        "diagnostics": {"warnings": result.warnings, "errors": result.errors},
    }


def ir_records(ir: dict) -> list[dict]:
    return list(ir.get("use_cases", []))


def _fingerprint(record: dict) -> str:
    keys = ("name", "actors", "preconditions", "main_flow", "alternatives", "postconditions",
            "quality_reqs", "includes", "extends", "generalizes")
    return re.sub(r"\s+", " ", repr([record.get(k) for k in keys]))


def diff_ir(previous: dict | None, current: dict) -> dict:
    """Confronta due IR: file invariati/modificati e casi d'uso aggiunti/modificati/rimossi."""
    if not previous:
        return {
            "unchanged_sources": [],
            "changed_sources": [s["path"] for s in current.get("sources", [])],
            "added": [r["id"] for r in current.get("use_cases", [])],
            "modified": [],
            "removed": [],
        }
    prev_sources = {s["path"]: s.get("sha256") for s in previous.get("sources", [])}
    unchanged, changed = [], []
    for source in current.get("sources", []):
        (unchanged if prev_sources.get(source["path"]) == source.get("sha256") else changed).append(
            source["path"]
        )
    prev_ucs = {r["id"]: _fingerprint(r) for r in previous.get("use_cases", [])}
    curr_ucs = {r["id"]: _fingerprint(r) for r in current.get("use_cases", [])}
    return {
        "unchanged_sources": unchanged,
        "changed_sources": changed,
        "added": sorted(set(curr_ucs) - set(prev_ucs)),
        "modified": sorted(k for k in curr_ucs if k in prev_ucs and curr_ucs[k] != prev_ucs[k]),
        "removed": sorted(set(prev_ucs) - set(curr_ucs)),
    }
