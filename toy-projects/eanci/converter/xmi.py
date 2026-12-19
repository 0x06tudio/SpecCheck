"""Generazione e parsing di diagrammi dei casi d'uso in formato UML/XMI 2.1."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from .mermaid import node_id

XMI_NS = "http://schema.omg.org/spec/XMI/2.1"
UML_NS = "http://schema.omg.org/spec/UML/2.1"


def to_xmi(
    ucs: list[dict],
    all_ucs_by_id: dict[str, dict] | None = None,
    model_name: str = "eANCI",
) -> str:
    """Esporta un insieme di casi d'uso in un documento XMI 2.1 / UML 2.1."""
    by_id = all_ucs_by_id or {uc["id"]: uc for uc in ucs}
    uc_ids = {uc["id"] for uc in ucs}

    # Garantisce che ogni target referenziato da include/extend esista nel modello XMI.
    referenced_targets: dict[str, dict] = {}
    for uc in ucs:
        for rel_id in uc["includes"] + uc["extends"]:
            if rel_id not in uc_ids and rel_id not in referenced_targets:
                referenced_targets[rel_id] = by_id.get(
                    rel_id, {"id": rel_id, "name": rel_id}
                )

    actors = sorted(
        {actor for uc in ucs for actor in uc["actors"]["primary"] + uc["actors"]["secondary"]}
    )

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<xmi:XMI xmi:version="2.1" xmlns:xmi="{XMI_NS}" xmlns:uml="{UML_NS}">',
        f'  <uml:Model xmi:type="uml:Model" xmi:id="model_{node_id(model_name)}" name="{escape(model_name)}">',
    ]

    for actor in actors:
        aid = node_id(actor)
        lines.append(
            f'    <packagedElement xmi:type="uml:Actor" xmi:id="{aid}" name="{escape(actor)}"/>'
        )

    lines.append(
        f'    <packagedElement xmi:type="uml:Component" xmi:id="sys_{node_id(model_name)}" name="{escape(model_name)}">'
    )
    for uc in sorted(ucs, key=lambda item: item["id"]):
        uid = node_id(uc["id"])
        label = escape(f"{uc['id']} {uc['name']}")
        if not uc["includes"] and not uc["extends"]:
            lines.append(
                f'      <ownedUseCase xmi:type="uml:UseCase" xmi:id="{uid}" name="{label}"/>'
            )
            continue
        lines.append(
            f'      <ownedUseCase xmi:type="uml:UseCase" xmi:id="{uid}" name="{label}">'
        )
        for idx, inc in enumerate(uc["includes"], start=1):
            lines.append(
                f'        <include xmi:type="uml:Include" xmi:id="INC_{uid}_{idx:02d}" addition="{node_id(inc)}"/>'
            )
        for idx, ext in enumerate(uc["extends"], start=1):
            lines.append(
                f'        <extend xmi:type="uml:Extend" xmi:id="EXT_{uid}_{idx:02d}" extendedCase="{node_id(ext)}"/>'
            )
        lines.append("      </ownedUseCase>")

    for target_id in sorted(referenced_targets):
        target = referenced_targets[target_id]
        uid = node_id(target_id)
        label = escape(
            f"{target_id} {target['name']}" if target.get("name") != target_id else target_id
        )
        lines.append(
            f'      <ownedUseCase xmi:type="uml:UseCase" xmi:id="{uid}" name="{label}"/>'
        )

    lines.append("    </packagedElement>")

    assoc_idx = 0
    for uc in sorted(ucs, key=lambda item: item["id"]):
        uid = node_id(uc["id"])
        for actor in uc["actors"]["primary"] + uc["actors"]["secondary"]:
            assoc_idx += 1
            aid = node_id(actor)
            assoc_id = f"ASSOC_{assoc_idx:04d}"
            lines.append(
                f'    <packagedElement xmi:type="uml:Association" xmi:id="{assoc_id}" '
                f'memberEnd="{assoc_id}_a {assoc_id}_u">'
            )
            lines.append(
                f'      <ownedEnd xmi:type="uml:Property" xmi:id="{assoc_id}_a" type="{aid}" association="{assoc_id}"/>'
            )
            lines.append(
                f'      <ownedEnd xmi:type="uml:Property" xmi:id="{assoc_id}_u" type="{uid}" association="{assoc_id}"/>'
            )
            lines.append("    </packagedElement>")

    lines.append("  </uml:Model>")
    lines.append("</xmi:XMI>")
    return "\n".join(lines) + "\n"


def parse_xmi(text: str) -> tuple[set[str], set[str], set[tuple[str, str, str]]]:
    """Estrae attori, casi d'uso e relazioni tipizzate da un documento XMI 2.1."""
    root = ET.fromstring(text)
    xmi_type = f"{{{XMI_NS}}}type"
    xmi_id = f"{{{XMI_NS}}}id"

    actors: set[str] = set()
    use_cases: set[str] = set()
    relations: set[tuple[str, str, str]] = set()

    for elem in root.iter():
        kind = elem.attrib.get(xmi_type)
        eid = elem.attrib.get(xmi_id, "")
        if kind == "uml:Actor":
            actors.add(eid)
        elif kind == "uml:UseCase":
            use_cases.add(eid)
            for child in elem:
                ckind = child.attrib.get(xmi_type)
                if ckind == "uml:Include":
                    relations.add((eid, "include", child.attrib["addition"]))
                elif ckind == "uml:Extend":
                    relations.add((eid, "extend", child.attrib["extendedCase"]))
        elif kind == "uml:Association":
            ends = [c.attrib.get("type", "") for c in elem if c.attrib.get("type")]
            if len(ends) == 2:
                relations.add((ends[0], "association", ends[1]))

    return actors, use_cases, relations
