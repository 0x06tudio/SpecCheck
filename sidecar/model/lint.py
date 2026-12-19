"""Controlli deterministici di completezza e coerenza del modello dei casi d'uso.

Implementa i controlli di UC-10 (Analisi dei Requisiti): attori collegati,
presenza di flusso/precondizioni/postcondizioni, cicli nelle relazioni di
inclusione/generalizzazione, attori isolati, riferimenti pendenti e buchi
nella numerazione dei passi. Ogni rilievo ha un livello (``ERROR`` bloccante
o ``WARNING``) e un codice stabile.
"""

from __future__ import annotations

from collections import defaultdict

from ..ingest.diagrams import PLACEHOLDER_NOTE


def _finding(level: str, code: str, target: str, message: str) -> dict:
    return {"level": level, "code": code, "target": target, "message": message}


def _find_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    cycles: list[list[str]] = []
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                cycle = stack[stack.index(nxt) :] + [nxt]
                if sorted(cycle[:-1]) not in [sorted(c[:-1]) for c in cycles]:
                    cycles.append(cycle)
            elif state.get(nxt) is None:
                visit(nxt)
        stack.pop()
        state[node] = 2

    for node in list(graph):
        if state.get(node) is None:
            visit(node)
    return cycles


def lint_model(records: list[dict], relations: list[dict] | None = None, actors: list[dict] | None = None) -> list[dict]:
    findings: list[dict] = []
    ids = {record["id"] for record in records}
    referenced: set[str] = set()

    graph: dict[str, list[str]] = defaultdict(list)
    parents: dict[str, list[str]] = defaultdict(list)
    for record in records:
        for kind in ("includes", "extends", "generalizes"):
            for target in record.get(kind, []):
                referenced.add(target)
                if target not in ids:
                    findings.append(
                        _finding(
                            "WARNING",
                            "DANGLING_REFERENCE",
                            record["id"],
                            f"{record['id']} {kind[:-1]} '{target}', assente dalle sorgenti acquisite.",
                        )
                    )
                if kind in ("includes", "generalizes"):
                    graph[record["id"]].append(target)
                # chi include/estende/specializza eredita gli attori del "genitore"
                if kind == "includes":
                    parents[target].append(record["id"])
                else:
                    parents[record["id"]].append(target)

    for cycle in _find_cycles(graph):
        findings.append(
            _finding(
                "ERROR",
                "RELATION_CYCLE",
                cycle[0],
                "Dipendenza ciclica tra casi d'uso: " + " -> ".join(cycle),
            )
        )

    by_id = {record["id"]: record for record in records}

    def has_actor(uc_id: str, seen: set[str]) -> bool:
        if uc_id in seen:
            return False
        seen.add(uc_id)
        record = by_id.get(uc_id)
        if record and (record["actors"]["primary"] or record["actors"]["secondary"]):
            return True
        return any(has_actor(parent, seen) for parent in parents.get(uc_id, []))

    for record in records:
        uc_id = record["id"]
        if not has_actor(uc_id, set()):
            findings.append(
                _finding(
                    "WARNING",
                    "NO_ACTOR",
                    uc_id,
                    f"{uc_id} non è collegato ad alcun attore (né direttamente né tramite include/extend/generalizzazione).",
                )
            )
        placeholder = PLACEHOLDER_NOTE in record.get("notes", [])
        if placeholder:
            findings.append(
                _finding(
                    "WARNING",
                    "NO_SCENARIO",
                    uc_id,
                    f"{uc_id} è descritto solo dal diagramma: manca lo scenario testuale "
                    "(aggiungere una scheda Markdown con il flusso principale).",
                )
            )
            continue
        if not record.get("preconditions"):
            findings.append(_finding("WARNING", "NO_PRECONDITIONS", uc_id, f"{uc_id} non dichiara precondizioni."))
        if not record.get("postconditions"):
            findings.append(_finding("WARNING", "NO_POSTCONDITIONS", uc_id, f"{uc_id} non dichiara postcondizioni."))
        steps = [step["step"] for step in record.get("main_flow", [])]
        if steps and steps != list(range(1, len(steps) + 1)):
            findings.append(
                _finding(
                    "WARNING",
                    "STEP_NUMBERING",
                    uc_id,
                    f"{uc_id}: numerazione dei passi non consecutiva ({steps}).",
                )
            )

    associated = {
        actor for record in records for actor in record["actors"]["primary"] + record["actors"]["secondary"]
    }
    generalized = {
        rel["source_id"] for rel in (relations or []) if rel["kind"] == "generalization"
    } | {rel["target_id"] for rel in (relations or []) if rel["kind"] == "generalization"}
    for actor in actors or []:
        if actor["id"] not in associated and actor["id"] not in generalized:
            findings.append(
                _finding(
                    "WARNING",
                    "ISOLATED_ACTOR",
                    actor["id"],
                    f"L'attore {actor['id']} non partecipa ad alcun caso d'uso.",
                )
            )
    findings.sort(key=lambda f: (f["level"] != "ERROR", f["target"], f["code"]))
    return findings
