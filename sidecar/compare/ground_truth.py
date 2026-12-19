"""Ground truth dei benchmark: esiti e collegamenti attesi per ogni variante.

Un file di ground truth descrive gli UC di un progetto di collaudo e, per ogni
variante della specifica (ad esempio ``healthy``, ``trimmed``, ``anomalous``),
riporta per ogni UC:

* ``expected_<variante>_status``: esito atteso (``null`` se l'UC è stato
  rimosso in quella variante);
* ``matched_reqs_<variante>``: requisiti che dovrebbero essere collegati;
* ``defects_<variante>`` (facoltativo): descrizione dei difetti introdotti.

È accettato anche il formato semplice con ``expected_status`` e
``matched_requirements`` per UC, senza varianti.
"""

from __future__ import annotations

import json
from pathlib import Path


def load_truth(path: Path, variant: str) -> dict[str, dict]:
    """Restituisce, per ogni UC presente nella variante, esito e collegamenti attesi."""
    truth = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    rows: dict[str, dict] = {}
    for row in truth["use_cases"]:
        if "expected_status" in row:
            expected = row["expected_status"]
            gold = row.get("matched_requirements", [])
        else:
            expected = row.get(f"expected_{variant}_status")
            gold = row.get(f"matched_reqs_{variant}", [])
        if expected is None:
            continue
        rows[row["uc_id"]] = {
            "expected_status": expected,
            "gold_requirement_ids": gold,
            "defects": row.get(f"defects_{variant}", []),
        }
    if not rows:
        raise ValueError(f"La ground truth non contiene esiti per la variante '{variant}'.")
    return rows


def check_covers_input(truth: dict[str, dict], input_ids: set[str]) -> None:
    """Gli UC della ground truth devono essere presenti tra quelli acquisiti."""
    missing = set(truth) - input_ids
    if missing:
        raise ValueError("Ground truth contiene UC assenti dall'input: " + ", ".join(sorted(missing)))


def link_metrics(rows: list[dict]) -> dict:
    """Precisione/richiamo dei collegamenti UC -> requisiti rispetto alla ground truth."""
    predicted = gold = hits = 0
    for row in rows:
        pred_ids = {m["id"] for m in row.get("matched_requirements", [])}
        gold_ids = set(row.get("gold_requirement_ids", []))
        predicted += len(pred_ids)
        gold += len(gold_ids)
        hits += len(pred_ids & gold_ids)
    return {
        "predicted_links": predicted,
        "gold_links": gold,
        "correct_links": hits,
        "precision": round(hits / predicted, 4) if predicted else 0.0,
        "recall": round(hits / gold, 4) if gold else 0.0,
    }
