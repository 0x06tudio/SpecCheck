"""Importazione di diagrammi dei casi d'uso (Mermaid, XMI) e schede Markdown."""

from __future__ import annotations

import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from ..normalize.extract import slug

UC_ID_RE = re.compile(r"\b(UC-[A-Z]+-\d{3})\b")
ARTIFACT_FROM_UC_RE = re.compile(r"^UC-([A-Z]+)-0*(\d+)$")
MERMAID_FENCE_RE = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
SUBGRAPH_RE = re.compile(r'^\s*subgraph\s+\S+\s*(?:\["([^"]+)"\]|\[([^\]]+)\])?')
MERMAID_NODE_RE = re.compile(
    r'^\s*([A-Za-z0-9_]+)\s*(?:\(\[(.*?)\]\)|\(\s*"?(.*?)"?\s*\)|\[\s*"?(.*?)"?\s*\])\s*$'
)
MERMAID_EDGE_RE = re.compile(
    r"^\s*([A-Za-z0-9_]+)\s*(-\.->|-->|==>)\s*(?:\|([^|]*)\|\s*)?([A-Za-z0-9_]+)"
)
MERMAID_BETA_ACTOR_RE = re.compile(
    r'^\s*actor\s+([A-Za-z0-9_]+)(?:\s*\(\s*"?(.*?)"?\s*\))?\s*$',
    re.IGNORECASE,
)
MERMAID_BETA_SYSTEM_RE = re.compile(
    r'^\s*systemBoundary\s+\S+\s*\[\s*"([^"]+)"\s*\]',
    re.IGNORECASE,
)
MERMAID_BETA_RELATION_RE = re.compile(
    r"^\s*([A-Za-z0-9_]+)\s+\.\.>\s*:\s*(include|extend)\s+([A-Za-z0-9_]+)\s*$",
    re.IGNORECASE,
)
STEP_LINE_RE = re.compile(
    r"^\s*(\d+)\.\s*(?:\*\*\[([^\]]+)\]\*\*\s*)?(.+?)\s*$"
)
ALT_LINE_RE = re.compile(
    r"^\s*-\s*`?(UC-[A-Z]+-\d{3}\.A\d{2})`?\s*(?:→|->)\s*`?([^:`]+)`?:\s*(.+?)\s*$"
)
QR_LINE_RE = re.compile(
    r"^\s*-\s*`?(QR-\d{2})`?\s*`?\[([^\]]*)\]`?:\s*(.+?)\s*$"
)
ACTOR_ID_RE = re.compile(r"^ACT-[A-Z0-9-]+$")
QUALITY_CHECK_ENUM = {
    "format",
    "length",
    "range",
    "unique",
    "existence",
    "cross-field",
    "performance",
    "manual",
}


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _portable_path(path: Path, base_dir: Path | None = None) -> str:
    resolved = path.resolve()
    roots = [base_dir.resolve()] if base_dir is not None else []
    roots.append(Path.cwd().resolve())
    for root in roots:
        try:
            rel = resolved.relative_to(root).as_posix()
            if rel:
                return rel
        except ValueError:
            continue
    return path.name


def _uc_id_to_artifact_id(uc_id: str) -> str:
    match = ARTIFACT_FROM_UC_RE.match(uc_id)
    if match:
        return f"{match.group(1)}{int(match.group(2))}"
    return re.sub(r"[^A-Za-z0-9_-]", "_", uc_id)


def _normalize_uc_id(raw: str, fallback_index: int = 1) -> str:
    match = UC_ID_RE.search(raw)
    if match:
        return match.group(1)
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", raw.upper()).strip("-")
    if cleaned.startswith("UC-"):
        return cleaned
    return f"UC-IMP-{fallback_index:03d}"


def _normalize_actor_id(raw: str) -> str:
    cleaned = raw.strip().strip("`")
    if ACTOR_ID_RE.match(cleaned):
        return cleaned
    if cleaned.upper().startswith("ACT_"):
        candidate = "ACT-" + cleaned[4:].upper().replace("_", "-")
        if ACTOR_ID_RE.match(candidate):
            return candidate
    if cleaned.upper().startswith("ACT-"):
        candidate = re.sub(r"[^A-Z0-9-]+", "-", cleaned.upper()).strip("-")
        if ACTOR_ID_RE.match(candidate):
            return candidate
    return f"ACT-{slug(cleaned)}"


def _split_uc_label(label: str, node_key: str, fallback_index: int) -> tuple[str, str]:
    text = re.sub(r"<br\s*/?>", "\n", label, flags=re.IGNORECASE).strip()
    lines = [part.strip() for part in text.splitlines() if part.strip()]
    match = UC_ID_RE.search(text)
    if match:
        uc_id = match.group(1)
        if len(lines) >= 2:
            name = " ".join(lines[1:]).strip()
        else:
            remainder = UC_ID_RE.sub("", text, count=1).strip(" :-—–\n\t")
            name = remainder or uc_id
        return uc_id, name
    key_match = UC_ID_RE.search(node_key.replace("_", "-"))
    if key_match:
        uc_id = key_match.group(1)
        return uc_id, text or uc_id
    return _normalize_uc_id(node_key, fallback_index), text or node_key


def parse_mermaid_use_cases(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
) -> list[dict]:
    """Estrae record UC strutturati da un diagramma Mermaid."""
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)

    system_name = "Sistema"
    nodes: dict[str, str] = {}
    actor_nodes: dict[str, str] = {}
    edges: list[tuple[str, str, str, str]] = []

    lines = text.splitlines()
    usecase_beta = any(line.strip().lower() == "usecase-beta" for line in lines)
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith(
            ("flowchart", "graph", "%%", "end")
        ):
            continue
        if usecase_beta:
            if stripped.lower() in {"usecase-beta", "direction"} or stripped.lower().startswith(
                "direction "
            ):
                continue
            beta_actor = MERMAID_BETA_ACTOR_RE.match(line)
            if beta_actor:
                actor_key = beta_actor.group(1)
                actor_label = beta_actor.group(2) or actor_key
                actor_nodes[actor_key] = _normalize_actor_id(actor_label)
                nodes[actor_key] = actor_label
                continue
            beta_system = MERMAID_BETA_SYSTEM_RE.match(line)
            if beta_system:
                system_name = beta_system.group(1).strip()
                continue
            beta_relation = MERMAID_BETA_RELATION_RE.match(line)
            if beta_relation:
                src, rel_label, dst = (
                    beta_relation.group(1),
                    beta_relation.group(2).lower(),
                    beta_relation.group(3),
                )
                edges.append((src, "..>", rel_label, dst))
                nodes.setdefault(src, src)
                nodes.setdefault(dst, dst)
                continue
        sub = SUBGRAPH_RE.match(line)
        if sub:
            label = (sub.group(1) or sub.group(2) or "").strip()
            if label:
                system_name = label
            continue
        edge = MERMAID_EDGE_RE.match(line)
        if edge:
            src, arrow, rel_label, dst = (
                edge.group(1),
                edge.group(2),
                (edge.group(3) or "").strip().lower(),
                edge.group(4),
            )
            edges.append((src, arrow, rel_label, dst))
            nodes.setdefault(src, src)
            nodes.setdefault(dst, dst)
            continue
        node = MERMAID_NODE_RE.match(line)
        if node:
            nid = node.group(1)
            raw_label = next(
                (group for group in node.groups()[1:] if group is not None),
                nid,
            ).strip()
            nodes[nid] = raw_label
            if "([ " in line or "([" in line or nid.upper().startswith("ACT_"):
                actor_nodes[nid] = _normalize_actor_id(raw_label or nid)

    for src, arrow, rel_label, dst in edges:
        if arrow == "-->" and not rel_label and (
            src in actor_nodes or src.upper().startswith("ACT_")
        ):
            actor_nodes.setdefault(src, _normalize_actor_id(nodes.get(src, src)))

    uc_nodes: dict[str, tuple[str, str]] = {}
    idx = 1
    for nid, label in nodes.items():
        if nid in actor_nodes:
            continue
        uc_id, name = _split_uc_label(label, nid, idx)
        idx += 1
        uc_nodes[nid] = (uc_id, name)

    actors_by_uc: dict[str, list[str]] = {nid: [] for nid in uc_nodes}
    includes_by_uc: dict[str, list[str]] = {nid: [] for nid in uc_nodes}
    extends_by_uc: dict[str, list[str]] = {nid: [] for nid in uc_nodes}
    referenced_targets: set[str] = set()

    for src, arrow, rel_label, dst in edges:
        if src in actor_nodes and dst in uc_nodes:
            actor_id = actor_nodes[src]
            if actor_id not in actors_by_uc[dst]:
                actors_by_uc[dst].append(actor_id)
        elif src in uc_nodes and dst in uc_nodes:
            target_uc_id = uc_nodes[dst][0]
            referenced_targets.add(dst)
            if "extend" in rel_label or "estend" in rel_label:
                if target_uc_id not in extends_by_uc[src]:
                    extends_by_uc[src].append(target_uc_id)
            else:
                if target_uc_id not in includes_by_uc[src]:
                    includes_by_uc[src].append(target_uc_id)

    primary_nids = [
        nid
        for nid in uc_nodes
        if actors_by_uc[nid]
        or includes_by_uc[nid]
        or extends_by_uc[nid]
        or nid not in referenced_targets
    ]
    if not primary_nids:
        primary_nids = list(uc_nodes)

    records: list[dict] = []
    for nid in primary_nids:
        uc_id, name = uc_nodes[nid]
        primary_actors = actors_by_uc[nid]
        default_subject = primary_actors[0] if primary_actors else "SISTEMA"
        records.append(
            {
                "id": uc_id,
                "artifact_id": _uc_id_to_artifact_id(uc_id),
                "name": name,
                "formality": "L2",
                "source": {"path": rel_path, "sha256": digest},
                "actors": {
                    "primary": primary_actors,
                    "secondary": [],
                    "system": system_name,
                },
                "trigger": None,
                "preconditions": [],
                "main_flow": [
                    {
                        "step": 1,
                        "subject": default_subject,
                        "action": f"Esegue il caso d'uso {name}.",
                    }
                ],
                "alternatives": [],
                "postconditions": [],
                "quality_reqs": [],
                "includes": includes_by_uc[nid],
                "extends": extends_by_uc[nid],
                "diagram": {
                    "format": "mermaid",
                    "origin": origin,
                    "path": rel_path,
                },
                "notes": ["importato da diagramma Mermaid"],
            }
        )
    return records


def _xmi_attr(elem: ET.Element, suffix: str) -> str:
    for key, value in elem.attrib.items():
        if key == suffix or key.endswith(f"}}{suffix}") or key.endswith(f":{suffix}"):
            return value
    return ""


def _xmi_kind(elem: ET.Element) -> str:
    declared_type = _xmi_attr(elem, "type")
    if declared_type:
        return declared_type.rsplit(":", 1)[-1]
    return elem.tag.rsplit("}", 1)[-1]


def parse_xmi_use_cases(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
    include_stubs: bool = False,
) -> list[dict]:
    """Estrae record UC strutturati da un documento UML/XMI 2.1."""
    root = ET.fromstring(text)
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)

    system_name = "Sistema"
    actors_by_xmi_id: dict[str, str] = {}
    uc_meta: dict[str, tuple[str, str]] = {}
    includes_by_xmi: dict[str, list[str]] = {}
    extends_by_xmi: dict[str, list[str]] = {}
    associations: list[tuple[str, str]] = []
    target_stubs: set[str] = set()

    fallback_idx = 1
    for elem in root.iter():
        kind = _xmi_kind(elem)
        eid = _xmi_attr(elem, "id")
        if kind == "Model" and elem.attrib.get("name"):
            system_name = elem.attrib["name"].strip()
        elif kind == "Component" and elem.attrib.get("name"):
            system_name = elem.attrib["name"].strip()
        elif kind == "Actor" and eid:
            actors_by_xmi_id[eid] = _normalize_actor_id(
                elem.attrib.get("name") or eid
            )
        elif kind == "UseCase" and eid:
            raw_name = elem.attrib.get("name") or eid
            uc_id, name = _split_uc_label(raw_name, eid, fallback_idx)
            fallback_idx += 1
            uc_meta[eid] = (uc_id, name)
            includes_by_xmi.setdefault(eid, [])
            extends_by_xmi.setdefault(eid, [])
            for child in elem:
                ckind = _xmi_kind(child)
                if ckind == "Include":
                    addition = child.attrib.get("addition", "")
                    if addition:
                        includes_by_xmi[eid].append(addition)
                        target_stubs.add(addition)
                elif ckind == "Extend":
                    extended = child.attrib.get("extendedCase", "")
                    if extended:
                        extends_by_xmi[eid].append(extended)
                        target_stubs.add(extended)
        elif kind == "Association":
            ends = [c.attrib.get("type", "") for c in elem if c.attrib.get("type")]
            if len(ends) == 2:
                associations.append((ends[0], ends[1]))

    actors_by_uc: dict[str, list[str]] = {eid: [] for eid in uc_meta}
    for end_a, end_b in associations:
        if end_a in actors_by_xmi_id and end_b in uc_meta:
            actor_id = actors_by_xmi_id[end_a]
            if actor_id not in actors_by_uc[end_b]:
                actors_by_uc[end_b].append(actor_id)
        elif end_b in actors_by_xmi_id and end_a in uc_meta:
            actor_id = actors_by_xmi_id[end_b]
            if actor_id not in actors_by_uc[end_a]:
                actors_by_uc[end_a].append(actor_id)

    records: list[dict] = []
    for eid in sorted(uc_meta, key=lambda key: uc_meta[key][0]):
        has_own_structure = bool(
            actors_by_uc[eid] or includes_by_xmi[eid] or extends_by_xmi[eid]
        )
        if not include_stubs and eid in target_stubs and not has_own_structure:
            continue
        uc_id, name = uc_meta[eid]
        primary_actors = actors_by_uc[eid]
        default_subject = primary_actors[0] if primary_actors else "SISTEMA"
        includes = [
            uc_meta[target][0] if target in uc_meta else _normalize_uc_id(target)
            for target in includes_by_xmi[eid]
        ]
        extends = [
            uc_meta[target][0] if target in uc_meta else _normalize_uc_id(target)
            for target in extends_by_xmi[eid]
        ]
        records.append(
            {
                "id": uc_id,
                "artifact_id": _uc_id_to_artifact_id(uc_id),
                "name": name,
                "formality": "L2",
                "source": {"path": rel_path, "sha256": digest},
                "actors": {
                    "primary": primary_actors,
                    "secondary": [],
                    "system": system_name,
                },
                "trigger": None,
                "preconditions": [],
                "main_flow": [
                    {
                        "step": 1,
                        "subject": default_subject,
                        "action": f"Esegue il caso d'uso {name}.",
                    }
                ],
                "alternatives": [],
                "postconditions": [],
                "quality_reqs": [],
                "includes": includes,
                "extends": extends,
                "diagram": {
                    "format": "xmi",
                    "origin": origin,
                    "path": rel_path,
                },
                "notes": ["importato da modello XMI"],
            }
        )
    return records


def _after_bold_label(line: str) -> str:
    _, _, tail = line.partition(":")
    return re.sub(r"^\*+\s*", "", tail).strip()


def _parse_bullet_actors(line: str) -> list[str]:
    raw = _after_bold_label(line)
    if not raw or raw.lower() in {"nessuno", "nessuna", "-"}:
        return []
    return [_normalize_actor_id(part) for part in raw.split(",") if part.strip()]


def parse_uc_markdown(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
) -> dict:
    """Estrae una scheda UC completa da Markdown con eventuale blocco Mermaid."""
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)

    mermaid_match = MERMAID_FENCE_RE.search(text)
    diagram_record: dict | None = None
    if mermaid_match:
        diagram_ucs = parse_mermaid_use_cases(
            mermaid_match.group(1), source_path, base_dir=base_dir, origin="extracted"
        )
        if diagram_ucs:
            diagram_record = diagram_ucs[0]

    uc_id = diagram_record["id"] if diagram_record else _normalize_uc_id(source_path.stem)
    name = diagram_record["name"] if diagram_record else source_path.stem
    artifact_id = _uc_id_to_artifact_id(uc_id)
    primary = list(diagram_record["actors"]["primary"]) if diagram_record else []
    secondary: list[str] = []
    system_name = diagram_record["actors"]["system"] if diagram_record else "Sistema"
    includes = list(diagram_record["includes"]) if diagram_record else []
    extends = list(diagram_record["extends"]) if diagram_record else []
    preconditions: list[str] = []
    main_flow: list[dict] = []
    alternatives: list[dict] = []
    postconditions: list[str] = []
    quality_reqs: list[dict] = []
    notes: list[str] = []

    section = ""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            heading = stripped[2:].strip()
            h_match = UC_ID_RE.search(heading)
            if h_match:
                uc_id = h_match.group(1)
                artifact_id = _uc_id_to_artifact_id(uc_id)
                remainder = re.split(r"[—–-]\s*", heading[h_match.end() :], maxsplit=1)
                if len(remainder) == 2 and remainder[1].strip():
                    name = remainder[1].strip()
            continue
        if stripped.startswith("## "):
            section = stripped[3:].strip().lower()
            continue
        if not stripped or stripped.startswith("```"):
            continue

        if section == "" and stripped.startswith("- **ID artefatto:**"):
            val = _after_bold_label(stripped).strip("`")
            if val:
                artifact_id = val
        elif "attori" in section:
            if stripped.startswith("- **Principali:**"):
                primary = _parse_bullet_actors(stripped)
            elif stripped.startswith("- **Secondari:**"):
                secondary = _parse_bullet_actors(stripped)
            elif stripped.startswith("- **Sistema:**"):
                system_name = _after_bold_label(stripped).strip("`") or system_name
        elif "precondizioni" in section and stripped.startswith("- "):
            item = stripped[2:].strip()
            if item.lower() not in {"nessuna", "nessuno"}:
                preconditions.append(item)
        elif "flusso principale" in section:
            step_match = STEP_LINE_RE.match(stripped)
            if step_match:
                main_flow.append(
                    {
                        "step": int(step_match.group(1)),
                        "subject": step_match.group(2),
                        "action": step_match.group(3).strip(),
                    }
                )
        elif "relazioni" in section or "alternativi" in section:
            if stripped.startswith("- **Include:**"):
                tail = _after_bold_label(stripped)
                if tail.lower() not in {"nessuna", "nessuno"}:
                    includes = [
                        token.strip().strip("`")
                        for token in tail.split(",")
                        if UC_ID_RE.search(token)
                    ]
            elif stripped.startswith("- **Estende:**"):
                tail = _after_bold_label(stripped)
                if tail.lower() not in {"nessuna", "nessuno"}:
                    extends = [
                        token.strip().strip("`")
                        for token in tail.split(",")
                        if token.strip()
                    ]
            else:
                alt_match = ALT_LINE_RE.match(line)
                if alt_match:
                    alternatives.append(
                        {
                            "id": alt_match.group(1),
                            "step": None,
                            "condition": alt_match.group(3).strip(),
                            "outcome": alt_match.group(2).strip(),
                        }
                    )
        elif "postcondizioni" in section and stripped.startswith("- "):
            item = stripped[2:].strip()
            if item.lower() not in {"nessuna", "nessuno"}:
                postconditions.append(item)
        elif "qualità" in section or "qualita" in section:
            qr_match = QR_LINE_RE.match(line)
            if qr_match:
                checks = [
                    c.strip()
                    for c in qr_match.group(2).split(",")
                    if c.strip() in QUALITY_CHECK_ENUM
                ]
                quality_reqs.append(
                    {
                        "id": qr_match.group(1),
                        "subject": None,
                        "constraint": qr_match.group(3).strip(),
                        "checks": checks or ["manual"],
                    }
                )
        elif "note" in section and stripped.startswith("- "):
            notes.append(stripped[2:].strip())

    if not main_flow:
        default_subject = primary[0] if primary else "SISTEMA"
        main_flow = [
            {
                "step": 1,
                "subject": default_subject,
                "action": f"Esegue il caso d'uso {name}.",
            }
        ]

    has_diagram = mermaid_match is not None
    return {
        "id": uc_id,
        "artifact_id": artifact_id,
        "name": name,
        "formality": "L2" if has_diagram else "L1",
        "source": {"path": rel_path, "sha256": digest},
        "actors": {
            "primary": primary,
            "secondary": secondary,
            "system": system_name,
        },
        "trigger": None,
        "preconditions": preconditions,
        "main_flow": main_flow,
        "alternatives": alternatives,
        "postconditions": postconditions,
        "quality_reqs": quality_reqs,
        "includes": includes,
        "extends": extends,
        "diagram": (
            {"format": "mermaid", "origin": "extracted", "path": rel_path}
            if has_diagram
            else None
        ),
        "notes": notes or ["importato da scheda UC Markdown"],
    }


def _enrich_with_docs(records: list[dict], docs_dir: Path, base_dir: Path | None) -> list[dict]:
    doc_by_id: dict[str, dict] = {}
    for md_path in sorted(docs_dir.glob("*.md")):
        if md_path.name.upper() == "README.MD":
            continue
        parsed = parse_uc_markdown(
            md_path.read_text(encoding="utf-8-sig"), md_path, base_dir=base_dir
        )
        doc_by_id[parsed["id"]] = parsed

    enriched: list[dict] = []
    for record in records:
        doc = doc_by_id.get(record["id"])
        if doc is None:
            enriched.append(record)
            continue
        merged = dict(record)
        merged["name"] = doc["name"] or record["name"]
        primary_actors = doc["actors"]["primary"] or record["actors"]["primary"]
        secondary_actors = [
            actor
            for actor in doc["actors"]["secondary"]
            if actor not in primary_actors
        ]
        merged["actors"] = {
            "primary": primary_actors,
            "secondary": secondary_actors,
            "system": record["actors"]["system"] or doc["actors"]["system"],
        }
        merged["preconditions"] = doc["preconditions"]
        merged["main_flow"] = doc["main_flow"]
        merged["alternatives"] = doc["alternatives"]
        merged["postconditions"] = doc["postconditions"]
        merged["quality_reqs"] = doc["quality_reqs"]
        merged["includes"] = list(dict.fromkeys(record["includes"] or doc["includes"]))
        merged["extends"] = list(dict.fromkeys(record["extends"] or doc["extends"]))
        merged["notes"] = list(
            dict.fromkeys([*record["notes"], f"arricchito da {doc['source']['path']}"])
        )
        enriched.append(merged)
    return enriched


def load_use_cases_from_source(
    source: Path,
    docs_dir: Path | None = None,
    include_stubs: bool = False,
) -> list[dict]:
    """Carica casi d'uso da JSONL, Mermaid (.mmd / dir), XMI (.xmi) o Markdown (.md / dir)."""
    if not source.exists():
        raise FileNotFoundError(f"Sorgente UC non trovata: {source}")

    if source.is_file() and source.suffix.lower() == ".jsonl":
        import json

        records = [
            json.loads(line)
            for line in source.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()
        ]
        return _enrich_with_docs(records, docs_dir, source.parent) if docs_dir else records

    records: list[dict] = []
    if source.is_dir():
        mmd_files = sorted(source.glob("*.mmd"))
        xmi_files = sorted(source.glob("*.xmi"))
        md_files = [
            path
            for path in sorted(source.glob("*.md"))
            if path.name.upper() != "README.MD"
        ]
        if mmd_files:
            for path in mmd_files:
                records.extend(
                    parse_mermaid_use_cases(
                        path.read_text(encoding="utf-8-sig"), path, base_dir=source
                    )
                )
        elif xmi_files:
            for path in xmi_files:
                records.extend(
                    parse_xmi_use_cases(
                        path.read_text(encoding="utf-8-sig"),
                        path,
                        base_dir=source,
                        include_stubs=include_stubs,
                    )
                )
        elif md_files:
            for path in md_files:
                records.append(
                    parse_uc_markdown(
                        path.read_text(encoding="utf-8-sig"), path, base_dir=source
                    )
                )
        else:
            raise ValueError(
                f"Nessun file .mmd, .xmi o .md trovato nella cartella {source}"
            )
    else:
        suffix = source.suffix.lower()
        text = source.read_text(encoding="utf-8-sig")
        if suffix == ".mmd":
            records = parse_mermaid_use_cases(text, source, base_dir=source.parent)
        elif suffix == ".xmi":
            records = parse_xmi_use_cases(
                text,
                source,
                base_dir=source.parent,
                include_stubs=include_stubs,
            )
        elif suffix == ".md":
            records = [parse_uc_markdown(text, source, base_dir=source.parent)]
        else:
            raise ValueError(f"Formato UC non supportato: {source.suffix}")

    if docs_dir is not None:
        records = _enrich_with_docs(records, docs_dir, source if source.is_dir() else source.parent)
    return records
