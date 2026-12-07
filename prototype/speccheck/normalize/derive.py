"""Derivazione deterministica dei requisiti da un caso d'uso."""

from __future__ import annotations


def derive(uc: dict) -> list[dict]:
    suffix = uc["id"][3:]  # UC-EA-001 -> EA-001
    out: list[dict] = []

    for step in uc["main_flow"]:
        out.append(
            {
                "id": f"REQ-F-{suffix}-{step['step']:02d}",
                "type": "functional",
                "text": step["action"],
                "derived_from": f"{uc['id']}.S{step['step']:02d}",
                "uc": uc["id"],
            }
        )

    for quality in uc["quality_reqs"]:
        out.append(
            {
                "id": f"REQ-Q-{suffix}-{quality['id'][-2:]}",
                "type": "quality",
                "text": quality["constraint"],
                "derived_from": f"{uc['id']}.{quality['id']}",
                "uc": uc["id"],
            }
        )

    # Le alternative hanno un namespace proprio: la numerazione dei passi puo'
    # avere buchi (es. [1, 2, 4]) e un contatore progressivo collisionerebbe.
    for index, alternative in enumerate(uc["alternatives"], start=1):
        out.append(
            {
                "id": f"REQ-F-{suffix}-A{index:02d}",
                "type": "functional",
                "text": alternative["condition"],
                "derived_from": alternative["id"],
                "uc": uc["id"],
            }
        )

    return out
