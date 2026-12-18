"""Acquisizione dei casi d'uso da diagrammi (Mermaid, PlantUML, XMI) e schede Markdown.

Ogni parser produce record conformi a ``schema/uc.schema.json`` (un record per
caso d'uso) e, per la rappresentazione intermedia di progetto, l'elenco degli
attori e delle relazioni (associazione, include, extend, generalizzazione).

Gli identificativi dei casi d'uso sono riconosciuti da un pattern
configurabile (:func:`configure_ids`); il default accetta le forme più comuni
(``UC-01``, ``UC1``, ``UC-EA-001``, ``UC_3.2``, ``UC10S1``).
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .requirements_markdown import DEFAULT_USE_CASE_ID

MERMAID_FENCE_RE = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
PLANTUML_FENCE_RE = re.compile(r"```(?:plantuml|puml)\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)
SUBGRAPH_RE = re.compile(r'^\s*subgraph\s+\S+\s*(?:\["([^"]+)"\]|\[([^\]]+)\])?')
SUBGRAPH_PLAIN_RE = re.compile(r"^\s*subgraph\s+([^\[\]]+?)\s*$")
MERMAID_NODE_RE = re.compile(
    r'^\s*([A-Za-z0-9_]+)\s*(?:\(\[(.*?)\]\)|\(\(\s*"?(.*?)"?\s*\)\)|\(\s*"?(.*?)"?\s*\)|\[\s*"?(.*?)"?\s*\])\s*$'
)
MERMAID_EDGE_RE = re.compile(
    r"^\s*([A-Za-z0-9_]+)(?:\s*(?:\(\[.*?\]\)|\(.*?\)|\[.*?\]))?\s*"
    r"(-\.->|-\.-|-->|---|==>|--o|--x)\s*(?:\|([^|]*)\|\s*)?([A-Za-z0-9_]+)"
)
MERMAID_BETA_ACTOR_RE = re.compile(
    r'^\s*actor\s+([A-Za-z0-9_]+)(?:\s*\(\s*"?(.*?)"?\s*\))?\s*$', re.IGNORECASE
)
MERMAID_BETA_SYSTEM_RE = re.compile(r'^\s*systemBoundary\s+\S+\s*\[\s*"([^"]+)"\s*\]', re.IGNORECASE)
MERMAID_BETA_RELATION_RE = re.compile(
    r"^\s*([A-Za-z0-9_]+)\s+\.\.>\s*:\s*(include|extend)\s+([A-Za-z0-9_]+)\s*$", re.IGNORECASE
)
VLM_HEADER_RE = re.compile(
    r"^\s*(?:%%|')\s*speccheck\s*:\s*(?P<attrs>.*)$", re.IGNORECASE | re.MULTILINE
)
STEP_LINE_RE = re.compile(r"^\s*(\d+)[.)]\s*(?:\*\*\[([^\]]+)\]\*\*\s*|\[([^\]]+)\]\s*)?(.+?)\s*$")
ALT_ARROW_RE = re.compile(
    r"^\s*[-*]\s*`?([A-Za-z0-9_.\-]+)`?\s*(?:→|->)\s*`?([^:`]+)`?:\s*(.+?)\s*$"
)
ALT_LABEL_RE = re.compile(
    r"^\s*[-*]\s*(?:\*\*)?`?(?P<id>(?:[A-Z]{1,3}\d{1,3}|\d+[a-z])(?:\.\d+)?)`?(?:\*\*)?\s*[:.)—–-]\s*(?P<cond>.+?)\s*$"
)
QR_LINE_RE = re.compile(
    r"^\s*[-*]\s*`?([A-Z]{1,5}-?\d{1,3})`?\s*(?:`?\[([^\]]*)\]`?)?\s*:\s*(.+?)\s*$"
)
ACTOR_ID_RE = re.compile(r"^ACT-[A-Z0-9-]+$")
QUALITY_CHECK_ENUM = {
    "format", "length", "range", "unique", "existence", "cross-field", "performance", "manual",
}
GENERALIZATION_LABELS = ("generaliz", "specializ", "eredit", "inherit", "is a", "is-a", "isa")
EXTEND_LABELS = ("extend", "estend", "estens")
INCLUDE_LABELS = ("include", "includ", "uses", "usa")
PLACEHOLDER_NOTE = "placeholder: flusso principale non documentato (solo diagramma)"
SUPPORTED_SUFFIXES = {".mmd", ".mermaid", ".xmi", ".uml", ".puml", ".plantuml", ".pu", ".wsd", ".md", ".jsonl"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg"}

_UC_ID_RE = re.compile(DEFAULT_USE_CASE_ID)


def configure_ids(use_case_pattern: str | None = None) -> None:
    """Imposta il pattern degli identificativi dei casi d'uso (da configurazione)."""
    global _UC_ID_RE
    _UC_ID_RE = re.compile(use_case_pattern or DEFAULT_USE_CASE_ID)


def uc_id_regex() -> re.Pattern[str]:
    return _UC_ID_RE


# ---------------------------------------------------------------------------
# Utilità comuni
# ---------------------------------------------------------------------------


def _fold(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def slug(value: str) -> str:
    value = _fold(value)
    value = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-")
    return value.upper()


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
    match = re.match(r"^UC-([A-Z]+)-0*(\d+)$", uc_id)
    if match:
        return f"{match.group(1)}{int(match.group(2))}"
    return re.sub(r"[^A-Za-z0-9_-]", "_", uc_id)


def _find_uc_id(text: str) -> str | None:
    match = _UC_ID_RE.search(text)
    if match:
        return match.group(0)
    match = _UC_ID_RE.search(text.replace("_", "-"))
    return match.group(0) if match else None


def _normalize_uc_id(raw: str, fallback_index: int = 1) -> str:
    found = _find_uc_id(raw)
    if found:
        return found
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", raw.upper()).strip("-")
    if re.match(r"^UC-?[A-Z0-9]", cleaned):
        return cleaned
    return f"UC-IMP-{fallback_index:03d}"


def _normalize_actor_id(raw: str) -> str:
    cleaned = raw.strip().strip("`").strip('"').strip(":")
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
    return f"ACT-{slug(cleaned) or 'ANONIMO'}"


def _split_uc_label(label: str, node_key: str, fallback_index: int) -> tuple[str, str]:
    text = re.sub(r"<br\s*/?>", "\n", label, flags=re.IGNORECASE).strip()
    lines = [part.strip() for part in text.splitlines() if part.strip()]
    found = _find_uc_id(text)
    if found and text.find(found) <= 3:
        if len(lines) >= 2 and _find_uc_id(lines[0]) == found and lines[0].strip() == found:
            name = " ".join(lines[1:]).strip()
        else:
            remainder = text.replace(found, "", 1).strip(" :-—–\n\t.")
            name = remainder or found
        return found, " ".join(name.split())
    key_id = _find_uc_id(node_key)
    if key_id:
        return key_id, " ".join(text.split()) or key_id
    return _normalize_uc_id(node_key, fallback_index), " ".join(text.split()) or node_key


def _parse_vlm_header(text: str) -> dict[str, str]:
    match = VLM_HEADER_RE.search(text)
    if not match:
        return {}
    attrs: dict[str, str] = {}
    for part in re.split(r"[\s,;]+", match.group("attrs").strip()):
        if "=" in part:
            key, value = part.split("=", 1)
            attrs[key.strip().lower()] = value.strip()
    return attrs


def _provenance(fmt: str, text: str) -> dict:
    attrs = _parse_vlm_header(text)
    method = attrs.get("extraction", attrs.get("method", "parser"))
    if method not in {"parser", "vlm", "manual"}:
        method = "parser"
    try:
        confidence = float(attrs.get("confidence", "1.0" if method == "parser" else "0.5"))
    except ValueError:
        confidence = 0.5
    prov = {
        "format": fmt,
        "extraction_method": method,
        "confidence": max(0.0, min(1.0, confidence)),
    }
    if attrs.get("source"):
        prov["derived_from"] = attrs["source"]
    return prov


def _placeholder_flow(name: str, subject: str) -> list[dict]:
    return [{"step": 1, "subject": subject, "action": f"Esegue il caso d'uso {name}."}]


def _base_record(
    uc_id: str,
    name: str,
    rel_path: str,
    digest: str,
    actors: list[str],
    system_name: str,
    includes: list[str],
    extends: list[str],
    generalizes: list[str],
    fmt: str,
    origin: str,
    provenance: dict,
    note: str,
) -> dict:
    subject = actors[0] if actors else "SISTEMA"
    return {
        "id": uc_id,
        "artifact_id": _uc_id_to_artifact_id(uc_id),
        "name": name,
        "formality": "L2",
        "source": {"path": rel_path, "sha256": digest},
        "actors": {"primary": actors, "secondary": [], "system": system_name},
        "trigger": None,
        "preconditions": [],
        "main_flow": _placeholder_flow(name, subject),
        "alternatives": [],
        "postconditions": [],
        "quality_reqs": [],
        "includes": includes,
        "extends": extends,
        "generalizes": generalizes,
        "diagram": {
            "format": fmt,
            "origin": "vlm" if provenance.get("extraction_method") == "vlm" else origin,
            "path": rel_path,
        },
        "provenance": provenance,
        "notes": [note, PLACEHOLDER_NOTE],
    }


@dataclass
class ParsedDiagram:
    records: list[dict]
    actors: dict[str, str] = field(default_factory=dict)  # actor id -> display name
    relations: list[dict] = field(default_factory=list)
    system_name: str | None = None
    warnings: list[str] = field(default_factory=list)


def _relation_kind(label: str, arrow: str) -> str:
    lowered = label.lower()
    if any(token in lowered for token in GENERALIZATION_LABELS):
        return "generalization"
    if any(token in lowered for token in EXTEND_LABELS):
        return "extend"
    if any(token in lowered for token in INCLUDE_LABELS):
        return "include"
    if arrow in {"-.->", "-.-"}:
        return "include"
    return "association"


def _assemble(
    nodes: dict[str, str],
    actor_nodes: dict[str, str],
    edges: list[tuple[str, str, str]],
    system_name: str,
    rel_path: str,
    digest: str,
    fmt: str,
    origin: str,
    provenance: dict,
    note: str,
    keep_targets: bool = False,
) -> ParsedDiagram:
    """Costruisce i record a partire da nodi/archi già classificati (Mermaid, PlantUML)."""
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
    general_by_uc: dict[str, list[str]] = {nid: [] for nid in uc_nodes}
    referenced_targets: set[str] = set()
    relations: list[dict] = []
    warnings: list[str] = []

    for src, kind, dst in edges:
        if src in actor_nodes and dst in uc_nodes:
            actor_id = actor_nodes[src]
            if actor_id not in actors_by_uc[dst]:
                actors_by_uc[dst].append(actor_id)
            relations.append({"source_id": actor_id, "target_id": uc_nodes[dst][0], "kind": "association"})
        elif dst in actor_nodes and src in uc_nodes and kind == "association":
            actor_id = actor_nodes[dst]
            if actor_id not in actors_by_uc[src]:
                actors_by_uc[src].append(actor_id)
            relations.append({"source_id": actor_id, "target_id": uc_nodes[src][0], "kind": "association"})
        elif src in actor_nodes and dst in actor_nodes:
            relations.append(
                {"source_id": actor_nodes[src], "target_id": actor_nodes[dst], "kind": "generalization"}
            )
        elif src in uc_nodes and dst in uc_nodes:
            target_uc_id = uc_nodes[dst][0]
            referenced_targets.add(dst)
            bucket = {
                "extend": extends_by_uc,
                "generalization": general_by_uc,
            }.get(kind, includes_by_uc)
            if target_uc_id not in bucket[src]:
                bucket[src].append(target_uc_id)
            relations.append(
                {
                    "source_id": uc_nodes[src][0],
                    "target_id": target_uc_id,
                    "kind": kind if kind != "association" else "include",
                }
            )
        else:
            warnings.append(f"{rel_path}: arco non interpretabile {src} -> {dst}")

    primary_nids = [
        nid
        for nid in uc_nodes
        if keep_targets
        or actors_by_uc[nid]
        or includes_by_uc[nid]
        or extends_by_uc[nid]
        or general_by_uc[nid]
        or nid not in referenced_targets
    ]
    if not primary_nids:
        primary_nids = list(uc_nodes)

    records = [
        _base_record(
            uc_nodes[nid][0],
            uc_nodes[nid][1],
            rel_path,
            digest,
            actors_by_uc[nid],
            system_name,
            includes_by_uc[nid],
            extends_by_uc[nid],
            general_by_uc[nid],
            fmt,
            origin,
            provenance,
            note,
        )
        for nid in primary_nids
    ]
    actors = {actor_id: nodes.get(nid, actor_id) for nid, actor_id in actor_nodes.items()}
    return ParsedDiagram(records, actors, relations, system_name, warnings)


# ---------------------------------------------------------------------------
# Mermaid
# ---------------------------------------------------------------------------


def parse_mermaid_diagram(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
) -> ParsedDiagram:
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)
    provenance = _provenance("mermaid", text)

    system_name = "Sistema"
    nodes: dict[str, str] = {}
    actor_nodes: dict[str, str] = {}
    raw_edges: list[tuple[str, str, str, str]] = []

    lines = text.splitlines()
    usecase_beta = any(line.strip().lower() == "usecase-beta" for line in lines)
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith(("flowchart", "graph", "%%", "classDef", "style ", "class ")):
            continue
        if stripped == "end":
            continue
        if usecase_beta:
            lowered = stripped.lower()
            if lowered in {"usecase-beta", "direction"} or lowered.startswith("direction "):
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
                src, rel_label, dst = beta_relation.groups()
                raw_edges.append((src, "..>", rel_label.lower(), dst))
                nodes.setdefault(src, src)
                nodes.setdefault(dst, dst)
                continue
        sub = SUBGRAPH_RE.match(line)
        if sub and (sub.group(1) or sub.group(2)):
            system_name = (sub.group(1) or sub.group(2)).strip()
            continue
        plain_sub = SUBGRAPH_PLAIN_RE.match(line)
        if plain_sub:
            system_name = plain_sub.group(1).strip()
            continue
        if stripped.lower().startswith("subgraph"):
            continue
        edge = MERMAID_EDGE_RE.match(line)
        if edge:
            src, arrow, rel_label, dst = edge.groups()
            # Eventuali definizioni inline del nodo sorgente: A([Attore]) --> B
            inline = MERMAID_NODE_RE.match(line.split(arrow, 1)[0])
            if inline:
                label = next((g for g in inline.groups()[1:] if g is not None), src).strip()
                nodes[src] = label
                if "([" in line.split(arrow, 1)[0]:
                    actor_nodes[src] = _normalize_actor_id(label or src)
            raw_edges.append((src, arrow, (rel_label or "").strip().lower(), dst))
            nodes.setdefault(src, src)
            nodes.setdefault(dst, dst)
            continue
        node = MERMAID_NODE_RE.match(line)
        if node:
            nid = node.group(1)
            raw_label = next((g for g in node.groups()[1:] if g is not None), nid).strip()
            nodes[nid] = raw_label
            if "([" in line or "((" in line or nid.upper().startswith("ACT_"):
                actor_nodes[nid] = _normalize_actor_id(raw_label or nid)

    for src, arrow, rel_label, dst in raw_edges:
        if arrow in {"-->", "---"} and not rel_label and src.upper().startswith("ACT_"):
            actor_nodes.setdefault(src, _normalize_actor_id(nodes.get(src, src)))

    edges = [(src, _relation_kind(label, arrow), dst) for src, arrow, label, dst in raw_edges]
    return _assemble(
        nodes,
        actor_nodes,
        edges,
        system_name,
        rel_path,
        digest,
        "mermaid",
        origin,
        provenance,
        "importato da diagramma Mermaid",
    )


def parse_mermaid_use_cases(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
) -> list[dict]:
    """Estrae record UC strutturati da un diagramma Mermaid."""
    return parse_mermaid_diagram(text, source_path, base_dir, origin).records


# ---------------------------------------------------------------------------
# PlantUML
# ---------------------------------------------------------------------------

PUML_ACTOR_RE = re.compile(
    r'^\s*(?:actor\s+(?:"(?P<q>[^"]+)"|:(?P<c>[^:]+):|(?P<w>[\w\-]+))(?:\s+as\s+(?P<alias>[\w\-]+))?'
    r'|:(?P<c2>[^:]+):\s*(?:as\s+(?P<alias2>[\w\-]+))?)\s*(?:<<[^>]*>>)?\s*$',
    re.IGNORECASE,
)
PUML_USECASE_RE = re.compile(
    r'^\s*(?:usecase\s+(?:"(?P<q>[^"]+)"|\((?P<p>[^)]+)\)|(?P<w>[\w\-.]+))(?:\s+as\s+(?P<alias>[\w\-.]+))?'
    r'|\((?P<p2>[^)]+)\)\s*(?:as\s+(?P<alias2>[\w\-.]+))?)\s*(?:<<[^>]*>>)?\s*$',
    re.IGNORECASE,
)
PUML_CONTAINER_RE = re.compile(
    r'^\s*(?:rectangle|package|frame|node|folder|cloud)\s+(?:"(?P<q>[^"]+)"|(?P<w>[\w\-]+))'
    r"(?:\s+as\s+[\w\-]+)?\s*(?:<<[^>]*>>)?\s*\{?\s*$",
    re.IGNORECASE,
)
PUML_ELEMENT = r'(?:\((?P<{n}p>[^)]+)\)|:(?P<{n}c>[^:]+):|"(?P<{n}q>[^"]+)"|(?P<{n}w>[\w\-.]+))'
PUML_REL_RE = re.compile(
    r"^\s*" + PUML_ELEMENT.format(n="a") + r"\s*(?P<arrow>[<]?[|]?[-.]+(?:left|right|up|down)?[-.]*[|]?[>]?)\s*"
    + PUML_ELEMENT.format(n="b") + r"\s*(?::\s*(?P<label>.+))?$",
    re.IGNORECASE,
)


def _puml_pick(match: re.Match[str], prefix: str) -> tuple[str, str]:
    for kind in ("p", "c", "q", "w"):
        value = match.group(f"{prefix}{kind}")
        if value:
            return kind, value.strip()
    return "w", ""


def parse_plantuml_diagram(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
) -> ParsedDiagram:
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)
    provenance = _provenance("plantuml", text)
    body = text
    block = re.search(r"@startuml.*?\n(.*?)@enduml", text, re.DOTALL | re.IGNORECASE)
    if block:
        body = block.group(1)
    elif "@startuml" in text.lower():
        raise ValueError(f"{rel_path}: delimitatore @enduml mancante")

    system_name = "Sistema"
    nodes: dict[str, str] = {}
    actor_nodes: dict[str, str] = {}
    aliases: dict[str, str] = {}
    edges: list[tuple[str, str, str]] = []
    warnings: list[str] = []

    def key_for(kind: str, value: str) -> str:
        if value in aliases:
            return aliases[value]
        if kind == "c":  # :Attore:
            key = f"ACTOR::{value}"
            nodes.setdefault(key, value)
            actor_nodes.setdefault(key, _normalize_actor_id(value))
            aliases[value] = key
            return key
        if kind == "p" or kind == "q":
            key = f"UC::{value}"
            nodes.setdefault(key, value)
            aliases[value] = key
            return key
        return value

    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith(("'", "skinparam", "left to right", "top to bottom", "title", "note", "end note", "hide", "!")):
            continue
        if line == "}":
            continue
        container = PUML_CONTAINER_RE.match(line)
        if container:
            system_name = (container.group("q") or container.group("w")).strip()
            continue
        actor = PUML_ACTOR_RE.match(line)
        if actor and (line.lower().startswith("actor") or line.startswith(":")):
            label = actor.group("q") or actor.group("c") or actor.group("w") or actor.group("c2")
            alias = actor.group("alias") or actor.group("alias2") or label
            nodes[alias] = label
            actor_nodes[alias] = _normalize_actor_id(label)
            aliases[label] = alias
            continue
        usecase = PUML_USECASE_RE.match(line)
        if usecase and (line.lower().startswith("usecase") or line.startswith("(")) and "--" not in line and ".." not in line and "->" not in line:
            label = usecase.group("q") or usecase.group("p") or usecase.group("w") or usecase.group("p2")
            alias = usecase.group("alias") or usecase.group("alias2") or label
            nodes[alias] = label
            aliases[label] = alias
            continue
        rel = PUML_REL_RE.match(line)
        if rel:
            a_kind, a_val = _puml_pick(rel, "a")
            b_kind, b_val = _puml_pick(rel, "b")
            arrow = rel.group("arrow")
            label = (rel.group("label") or "").strip().lower()
            src, dst = key_for(a_kind, a_val), key_for(b_kind, b_val)
            for key in (src, dst):
                if key not in nodes:
                    warnings.append(f"{rel_path}: alias non dichiarato '{key}'")
                    nodes[key] = key
            if "<|" in arrow or "|>" in arrow:
                child, parent = (dst, src) if "<|" in arrow else (src, dst)
                edges.append((child, "generalization", parent))
                continue
            kind = _relation_kind(label, "-.->" if "." in arrow else "-->")
            if arrow.startswith("<") and not arrow.endswith(">"):
                src, dst = dst, src
            edges.append((src, kind, dst))
            continue
        warnings.append(f"{rel_path}: riga PlantUML non riconosciuta: {line}")

    parsed = _assemble(
        nodes,
        actor_nodes,
        edges,
        system_name,
        rel_path,
        digest,
        "plantuml",
        origin,
        provenance,
        "importato da diagramma PlantUML",
    )
    parsed.warnings = warnings + parsed.warnings
    return parsed


def parse_plantuml_use_cases(
    text: str, source_path: Path, base_dir: Path | None = None, origin: str = "extracted"
) -> list[dict]:
    return parse_plantuml_diagram(text, source_path, base_dir, origin).records


# ---------------------------------------------------------------------------
# XMI
# ---------------------------------------------------------------------------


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


def parse_xmi_diagram(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
    include_stubs: bool = False,
) -> ParsedDiagram:
    rel_path = _portable_path(source_path, base_dir)
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"{rel_path}: XML malformato ({exc})") from exc
    namespaces = " ".join(
        [root.tag] + [key for key in root.attrib] + [value for value in root.attrib.values()]
    ).lower()
    if "xmi" not in namespaces and "uml" not in namespaces:
        raise ValueError(f"{rel_path}: namespace XMI/UML non riconosciuto")
    digest = _sha256_bytes(text.encode("utf-8"))
    provenance = _provenance("xmi", text)

    system_name = "Sistema"
    actors_by_xmi_id: dict[str, str] = {}
    actor_names: dict[str, str] = {}
    uc_meta: dict[str, tuple[str, str]] = {}
    includes_by_xmi: dict[str, list[str]] = {}
    extends_by_xmi: dict[str, list[str]] = {}
    general_by_xmi: dict[str, list[str]] = {}
    associations: list[tuple[str, str]] = []
    actor_generalizations: list[tuple[str, str]] = []
    target_stubs: set[str] = set()

    fallback_idx = 1
    for elem in root.iter():
        kind = _xmi_kind(elem)
        eid = _xmi_attr(elem, "id")
        if kind == "Model" and elem.attrib.get("name"):
            system_name = elem.attrib["name"].strip()
        elif kind in {"Component", "Package"} and elem.attrib.get("name") and kind == "Component":
            system_name = elem.attrib["name"].strip()
        elif kind == "Actor" and eid:
            name = elem.attrib.get("name") or eid
            actors_by_xmi_id[eid] = _normalize_actor_id(name)
            actor_names[actors_by_xmi_id[eid]] = name
            for child in elem:
                if _xmi_kind(child) == "Generalization" and child.attrib.get("general"):
                    actor_generalizations.append((eid, child.attrib["general"]))
        elif kind == "UseCase" and eid:
            raw_name = elem.attrib.get("name") or eid
            uc_id, name = _split_uc_label(raw_name, eid, fallback_idx)
            fallback_idx += 1
            uc_meta[eid] = (uc_id, name)
            includes_by_xmi.setdefault(eid, [])
            extends_by_xmi.setdefault(eid, [])
            general_by_xmi.setdefault(eid, [])
            for child in elem:
                ckind = _xmi_kind(child)
                if ckind == "Include" and child.attrib.get("addition"):
                    includes_by_xmi[eid].append(child.attrib["addition"])
                    target_stubs.add(child.attrib["addition"])
                elif ckind == "Extend" and child.attrib.get("extendedCase"):
                    extends_by_xmi[eid].append(child.attrib["extendedCase"])
                    target_stubs.add(child.attrib["extendedCase"])
                elif ckind == "Generalization" and child.attrib.get("general"):
                    general_by_xmi[eid].append(child.attrib["general"])
        elif kind == "Association":
            ends = [c.attrib.get("type", "") for c in elem if c.attrib.get("type")]
            if len(ends) == 2:
                associations.append((ends[0], ends[1]))

    if not uc_meta:
        raise ValueError(f"{rel_path}: il modello XMI non contiene elementi di tipo caso d'uso")

    actors_by_uc: dict[str, list[str]] = {eid: [] for eid in uc_meta}
    relations: list[dict] = []
    for end_a, end_b in associations:
        if end_a in actors_by_xmi_id and end_b in uc_meta:
            actor_id, uc_eid = actors_by_xmi_id[end_a], end_b
        elif end_b in actors_by_xmi_id and end_a in uc_meta:
            actor_id, uc_eid = actors_by_xmi_id[end_b], end_a
        else:
            continue
        if actor_id not in actors_by_uc[uc_eid]:
            actors_by_uc[uc_eid].append(actor_id)
            relations.append(
                {"source_id": actor_id, "target_id": uc_meta[uc_eid][0], "kind": "association"}
            )
    for child, parent in actor_generalizations:
        if child in actors_by_xmi_id and parent in actors_by_xmi_id:
            relations.append(
                {
                    "source_id": actors_by_xmi_id[child],
                    "target_id": actors_by_xmi_id[parent],
                    "kind": "generalization",
                }
            )

    def resolve(target: str) -> str:
        return uc_meta[target][0] if target in uc_meta else _normalize_uc_id(target)

    records: list[dict] = []
    for eid in sorted(uc_meta, key=lambda key: uc_meta[key][0]):
        includes = [resolve(t) for t in includes_by_xmi[eid]]
        extends = [resolve(t) for t in extends_by_xmi[eid]]
        generalizes = [resolve(t) for t in general_by_xmi[eid]]
        for kind, targets in (("include", includes), ("extend", extends), ("generalization", generalizes)):
            relations.extend(
                {"source_id": uc_meta[eid][0], "target_id": t, "kind": kind} for t in targets
            )
        has_own_structure = bool(actors_by_uc[eid] or includes or extends or generalizes)
        if not include_stubs and eid in target_stubs and not has_own_structure:
            continue
        uc_id, name = uc_meta[eid]
        records.append(
            _base_record(
                uc_id,
                name,
                rel_path,
                digest,
                actors_by_uc[eid],
                system_name,
                includes,
                extends,
                generalizes,
                "xmi",
                origin,
                provenance,
                "importato da modello XMI",
            )
        )
    return ParsedDiagram(records, actor_names, relations, system_name, [])


def parse_xmi_use_cases(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
    origin: str = "extracted",
    include_stubs: bool = False,
) -> list[dict]:
    """Estrae record UC strutturati da un documento UML/XMI 2.x."""
    return parse_xmi_diagram(text, source_path, base_dir, origin, include_stubs).records


# ---------------------------------------------------------------------------
# Schede Markdown dei casi d'uso (italiano e inglese)
# ---------------------------------------------------------------------------

SECTION_ALIASES: dict[str, tuple[str, ...]] = {
    "actors": ("attori", "actors", "actor"),
    "description": ("descrizione", "description", "summary", "sommario"),
    "preconditions": ("precondizioni", "pre-condizioni", "preconditions", "pre-conditions", "precondition"),
    "main_flow": (
        "flusso principale", "scenario principale", "flusso base", "main flow",
        "main success scenario", "basic flow", "main scenario",
    ),
    "alternatives": (
        "relazioni", "alternativi", "scenari alternativi", "estensioni", "alternative",
        "alternatives", "alternative flows", "extensions", "exceptions", "relations",
    ),
    "postconditions": ("postcondizioni", "post-condizioni", "postconditions", "post-conditions", "postcondition"),
    "quality": ("qualità", "qualita", "quality", "constraints", "vincoli"),
    "notes": ("note", "notes"),
}
LABEL_ALIASES: dict[str, tuple[str, ...]] = {
    "primary": ("principali", "principale", "primary", "primary actor", "primary actors", "attore principale"),
    "secondary": ("secondari", "secondario", "secondary", "secondary actors", "supporting", "attore secondario"),
    "system": ("sistema", "system"),
    "include": ("include", "includes", "inclusioni"),
    "extend": ("estende", "extends", "extend"),
    "artifact": ("id artefatto", "artifact id"),
}
NONE_VALUES = {"nessuno", "nessuna", "none", "n/a", "-", "—", "non previsti", "not applicable"}
BOLD_LABEL_RE = re.compile(r"^\s*[-*]\s*\*\*(?P<label>[^*]+?):?\*\*\s*:?\s*(?P<value>.*)$")


def _section_for(heading: str) -> str:
    lowered = heading.lower()
    for key, aliases in SECTION_ALIASES.items():
        if any(alias in lowered for alias in aliases):
            return key
    return ""


def _label_for(label: str) -> str:
    lowered = label.lower().strip()
    for key, aliases in LABEL_ALIASES.items():
        if lowered in aliases:
            return key
    return ""


def _split_list(value: str) -> list[str]:
    value = value.strip()
    if value.lower().strip(".") in NONE_VALUES:
        return []
    return [part.strip().strip("`").strip() for part in re.split(r"[,;]", value) if part.strip()]


def _looks_like_uc_doc(text: str) -> bool:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# ") and _find_uc_id(stripped):
            return True
        if stripped.startswith("## ") and _section_for(stripped[3:]) in {"main_flow", "actors"}:
            return True
    return False


def parse_uc_markdown(
    text: str,
    source_path: Path,
    base_dir: Path | None = None,
) -> dict:
    """Estrae una scheda UC completa da Markdown (italiano o inglese)."""
    digest = _sha256_bytes(text.encode("utf-8"))
    rel_path = _portable_path(source_path, base_dir)

    diagram_record: dict | None = None
    diagram_format = None
    mermaid_match = MERMAID_FENCE_RE.search(text)
    plantuml_match = PLANTUML_FENCE_RE.search(text)
    if mermaid_match:
        parsed = parse_mermaid_diagram(mermaid_match.group(1), source_path, base_dir)
        diagram_format = "mermaid"
    elif plantuml_match:
        parsed = parse_plantuml_diagram(plantuml_match.group(1), source_path, base_dir)
        diagram_format = "plantuml"
    else:
        parsed = None
    if parsed and parsed.records:
        diagram_record = parsed.records[0]

    uc_id = diagram_record["id"] if diagram_record else _normalize_uc_id(source_path.stem)
    name = diagram_record["name"] if diagram_record else source_path.stem
    artifact_id = _uc_id_to_artifact_id(uc_id)
    primary = list(diagram_record["actors"]["primary"]) if diagram_record else []
    secondary: list[str] = []
    system_name = diagram_record["actors"]["system"] if diagram_record else "Sistema"
    includes = list(diagram_record["includes"]) if diagram_record else []
    extends = list(diagram_record["extends"]) if diagram_record else []
    generalizes = list(diagram_record.get("generalizes", [])) if diagram_record else []
    description_lines: list[str] = []
    preconditions: list[str] = []
    main_flow: list[dict] = []
    alternatives: list[dict] = []
    postconditions: list[str] = []
    quality_reqs: list[dict] = []
    notes: list[str] = []
    trigger: str | None = None

    section = ""
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("# "):
            heading = stripped[2:].strip()
            found = _find_uc_id(heading)
            if found:
                uc_id = found
                artifact_id = _uc_id_to_artifact_id(uc_id)
                tail = heading[heading.find(found) + len(found) :]
                tail = re.sub(r"^\s*[—–:\-.]\s*", "", tail).strip()
                if tail:
                    name = tail
            elif not diagram_record:
                name = re.sub(r"^(?:use\s+case|caso\s+d['’]uso)\s*[:\-—–]?\s*", "", heading, flags=re.I) or name
            continue
        if stripped.startswith("## ") or stripped.startswith("### "):
            section = _section_for(stripped.lstrip("#").strip())
            continue
        if not stripped:
            continue

        bold = BOLD_LABEL_RE.match(stripped)
        label_key = _label_for(bold.group("label")) if bold else ""
        if label_key == "artifact":
            artifact_id = bold.group("value").strip().strip("`") or artifact_id
            continue
        if label_key in {"primary", "secondary"}:
            actors = [_normalize_actor_id(part) for part in _split_list(bold.group("value"))]
            if label_key == "primary":
                primary = actors
            else:
                secondary = actors
            continue
        if label_key == "system":
            system_name = bold.group("value").strip().strip("`") or system_name
            continue
        if label_key == "include":
            values = [v for v in _split_list(bold.group("value")) if _find_uc_id(v)]
            if values:
                includes = [_find_uc_id(v) or v for v in values]
            continue
        if label_key == "extend":
            values = _split_list(bold.group("value"))
            if values:
                extends = [_find_uc_id(v) or v for v in values]
            continue
        if bold and bold.group("label").strip().lower() in {"trigger", "evento scatenante"}:
            trigger = bold.group("value").strip() or None
            continue

        if section == "description":
            description_lines.append(stripped)
        elif section == "actors" and stripped.startswith(("-", "*")) and not bold:
            item = stripped[1:].strip().strip("`")
            if item and item.lower() not in NONE_VALUES:
                primary.append(_normalize_actor_id(item))
        elif section == "preconditions" and stripped.startswith(("-", "*")):
            item = stripped[1:].strip()
            if item.lower().strip(".") not in NONE_VALUES:
                preconditions.append(item)
        elif section == "main_flow":
            step_match = STEP_LINE_RE.match(stripped)
            if step_match:
                subject = step_match.group(2) or step_match.group(3)
                main_flow.append(
                    {
                        "step": int(step_match.group(1)),
                        "subject": subject,
                        "action": step_match.group(4).strip(),
                    }
                )
        elif section == "alternatives":
            arrow = ALT_ARROW_RE.match(line)
            labelled = ALT_LABEL_RE.match(line)
            if arrow:
                alternatives.append(
                    {
                        "id": arrow.group(1),
                        "step": None,
                        "condition": arrow.group(3).strip(),
                        "outcome": arrow.group(2).strip(),
                    }
                )
            elif labelled and not bold_label_is_relation(stripped):
                alt_local = labelled.group("id")
                step_ref = re.match(r"(\d+)", alt_local)
                alternatives.append(
                    {
                        "id": f"{uc_id}.{alt_local}",
                        "step": int(step_ref.group(1)) if step_ref else None,
                        "condition": labelled.group("cond").strip(),
                        "outcome": "alternativa",
                    }
                )
        elif section == "postconditions" and stripped.startswith(("-", "*")):
            item = stripped[1:].strip()
            if item.lower().strip(".") not in NONE_VALUES:
                postconditions.append(item)
        elif section == "quality":
            qr_match = QR_LINE_RE.match(line)
            if qr_match:
                checks = [
                    c.strip()
                    for c in (qr_match.group(2) or "").split(",")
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
        elif section == "notes" and stripped.startswith(("-", "*")):
            notes.append(stripped[1:].strip())

    has_flow = bool(main_flow)
    if not main_flow:
        default_subject = primary[0] if primary else "SISTEMA"
        main_flow = _placeholder_flow(name, default_subject)
        notes.append(PLACEHOLDER_NOTE)

    has_diagram = diagram_record is not None
    record = {
        "id": uc_id,
        "artifact_id": artifact_id,
        "name": name,
        "formality": "L2" if has_diagram and has_flow else ("L1" if has_flow else "L0"),
        "source": {"path": rel_path, "sha256": digest},
        "actors": {
            "primary": list(dict.fromkeys(primary)),
            "secondary": [a for a in dict.fromkeys(secondary) if a not in primary],
            "system": system_name,
        },
        "trigger": trigger,
        "preconditions": preconditions,
        "main_flow": main_flow,
        "alternatives": alternatives,
        "postconditions": postconditions,
        "quality_reqs": quality_reqs,
        "includes": includes,
        "extends": extends,
        "generalizes": generalizes,
        "diagram": (
            {"format": diagram_format, "origin": "extracted", "path": rel_path}
            if has_diagram
            else None
        ),
        "provenance": {"format": "markdown", "extraction_method": "parser", "confidence": 1.0},
        "notes": notes or ["importato da scheda UC Markdown"],
    }
    if description_lines:
        record["description"] = " ".join(description_lines)
    return record


def bold_label_is_relation(line: str) -> bool:
    bold = BOLD_LABEL_RE.match(line)
    return bool(bold and _label_for(bold.group("label")) in {"include", "extend"})


# ---------------------------------------------------------------------------
# Caricamento di file e cartelle (con fusione e diagnostica)
# ---------------------------------------------------------------------------


@dataclass
class LoadResult:
    records: list[dict]
    actors: dict[str, str] = field(default_factory=dict)
    relations: list[dict] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    system_name: str | None = None


def _merge_doc_into(record: dict, doc: dict) -> dict:
    merged = dict(record)
    merged["name"] = doc["name"] or record["name"]
    primary_actors = doc["actors"]["primary"] or record["actors"]["primary"]
    merged["actors"] = {
        "primary": primary_actors,
        "secondary": [a for a in doc["actors"]["secondary"] if a not in primary_actors],
        "system": record["actors"]["system"] or doc["actors"]["system"],
    }
    doc_has_flow = PLACEHOLDER_NOTE not in doc.get("notes", [])
    if doc_has_flow:
        merged["main_flow"] = doc["main_flow"]
    for key in ("preconditions", "alternatives", "postconditions", "quality_reqs"):
        merged[key] = doc[key] or record.get(key, [])
    merged["includes"] = list(dict.fromkeys(record["includes"] or doc["includes"]))
    merged["extends"] = list(dict.fromkeys(record["extends"] or doc["extends"]))
    merged["generalizes"] = list(
        dict.fromkeys(record.get("generalizes", []) or doc.get("generalizes", []))
    )
    if doc.get("description"):
        merged["description"] = doc["description"]
    if doc.get("trigger"):
        merged["trigger"] = doc["trigger"]
    notes = [n for n in record["notes"] if not (doc_has_flow and n == PLACEHOLDER_NOTE)]
    merged["notes"] = list(dict.fromkeys([*notes, f"arricchito da {doc['source']['path']}"]))
    return merged


def _enrich_with_docs(records: list[dict], docs_dir: Path, base_dir: Path | None) -> list[dict]:
    doc_by_id: dict[str, dict] = {}
    for md_path in sorted(docs_dir.rglob("*.md")):
        if md_path.name.upper() == "README.MD":
            continue
        text = md_path.read_text(encoding="utf-8-sig")
        if not _looks_like_uc_doc(text) and not MERMAID_FENCE_RE.search(text):
            continue
        parsed = parse_uc_markdown(text, md_path, base_dir=base_dir)
        doc_by_id[parsed["id"]] = parsed
    return [
        _merge_doc_into(record, doc_by_id[record["id"]]) if record["id"] in doc_by_id else record
        for record in records
    ]


def _parse_file(path: Path, base_dir: Path, include_stubs: bool) -> tuple[str, ParsedDiagram]:
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8-sig")
    if suffix in {".mmd", ".mermaid"}:
        return "diagram", parse_mermaid_diagram(text, path, base_dir)
    if suffix in {".puml", ".plantuml", ".pu", ".wsd"}:
        return "diagram", parse_plantuml_diagram(text, path, base_dir)
    if suffix in {".xmi", ".uml"}:
        return "diagram", parse_xmi_diagram(text, path, base_dir, include_stubs=include_stubs)
    if suffix == ".jsonl":
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
        return "jsonl", ParsedDiagram(rows)
    if suffix == ".md":
        if _looks_like_uc_doc(text):
            return "doc", ParsedDiagram([parse_uc_markdown(text, path, base_dir)])
        block = MERMAID_FENCE_RE.search(text)
        if block:
            return "diagram", parse_mermaid_diagram(block.group(1), path, base_dir)
        block = PLANTUML_FENCE_RE.search(text)
        if block:
            return "diagram", parse_plantuml_diagram(block.group(1), path, base_dir)
        return "skip", ParsedDiagram([], warnings=[f"{_portable_path(path, base_dir)}: nessun caso d'uso riconosciuto (ignorato)"])
    raise ValueError(f"Formato UC non supportato: {path.suffix}")


def load_model(
    source: Path,
    docs_dir: Path | None = None,
    include_stubs: bool = False,
    recursive: bool = True,
) -> LoadResult:
    """Carica casi d'uso da file o cartella, fondendo diagrammi e schede Markdown.

    Gli errori su singoli file di una cartella vengono registrati e
    l'acquisizione prosegue con i restanti (scenario 3a di UC-03).
    """
    if not source.exists():
        raise FileNotFoundError(f"Sorgente UC non trovata: {source}")

    base_dir = source if source.is_dir() else source.parent
    if source.is_dir():
        iterator = source.rglob("*") if recursive else source.glob("*")
        files = sorted(
            p
            for p in iterator
            if p.is_file()
            and p.name.upper() != "README.MD"
            and not any(part.startswith(".") for part in p.relative_to(source).parts)
        )
    else:
        files = [source]

    result = LoadResult(records=[])
    diagram_records: dict[str, dict] = {}
    doc_records: dict[str, dict] = {}
    order: list[str] = []
    supported = 0

    for path in files:
        suffix = path.suffix.lower()
        if suffix in IMAGE_SUFFIXES:
            result.warnings.append(
                f"{_portable_path(path, base_dir)}: diagramma in formato immagine; usare la skill "
                "di acquisizione sperimentale (VLM) per convertirlo in Mermaid"
            )
            continue
        if suffix not in SUPPORTED_SUFFIXES:
            if source.is_file():
                raise ValueError(f"Formato UC non supportato: {path.suffix}")
            continue
        supported += 1
        try:
            kind, parsed = _parse_file(path, base_dir, include_stubs)
        except (ValueError, ET.ParseError, json.JSONDecodeError) as exc:
            if source.is_file():
                raise
            result.errors.append(f"{_portable_path(path, base_dir)}: {exc}")
            continue
        result.warnings.extend(parsed.warnings)
        result.actors.update(parsed.actors)
        result.relations.extend(parsed.relations)
        if parsed.system_name and parsed.system_name != "Sistema":
            result.system_name = parsed.system_name
        if kind != "skip":
            result.sources.append(
                {
                    "path": _portable_path(path, base_dir),
                    "sha256": _sha256_bytes(path.read_bytes()),
                    "format": {
                        ".md": "markdown", ".jsonl": "jsonl", ".xmi": "xmi", ".uml": "xmi",
                    }.get(suffix, "mermaid" if suffix in {".mmd", ".mermaid"} else "plantuml"),
                    "use_cases": [r["id"] for r in parsed.records],
                }
            )
        target = doc_records if kind == "doc" else diagram_records
        for record in parsed.records:
            uc_id = record["id"]
            if uc_id not in order:
                order.append(uc_id)
            previous = target.get(uc_id)
            if previous is None:
                target[uc_id] = record
                continue
            if previous["name"] != record["name"] and record["name"] != uc_id and previous["name"] != uc_id:
                result.warnings.append(
                    f"Conflitto di identificativo {uc_id}: '{previous['name']}' "
                    f"({previous['source']['path']}) vs '{record['name']}' ({record['source']['path']})"
                )
            merged = dict(previous)
            for key in ("includes", "extends", "generalizes"):
                merged[key] = list(dict.fromkeys(previous.get(key, []) + record.get(key, [])))
            merged["actors"] = {
                **previous["actors"],
                "primary": list(
                    dict.fromkeys(previous["actors"]["primary"] + record["actors"]["primary"])
                ),
            }
            target[uc_id] = merged

    if source.is_dir() and supported == 0:
        raise ValueError(f"Nessun file .mmd, .puml, .xmi o .md trovato nella cartella {source}")

    for uc_id in order:
        diagram = diagram_records.get(uc_id)
        doc = doc_records.get(uc_id)
        if diagram and doc:
            result.records.append(_merge_doc_into(diagram, doc))
        elif diagram or doc:
            result.records.append(diagram or doc)

    if source.is_dir():
        result.records.sort(key=lambda r: _natural_key(r["id"]))
    if docs_dir is not None:
        result.records = _enrich_with_docs(result.records, docs_dir, base_dir)
    return result


def _natural_key(value: str) -> list:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", value)]


def load_use_cases_from_source(
    source: Path,
    docs_dir: Path | None = None,
    include_stubs: bool = False,
) -> list[dict]:
    """Carica casi d'uso da JSONL, Mermaid, PlantUML, XMI o Markdown (file o cartella)."""
    if source.is_dir():
        # Compatibilità: una cartella di diagrammi generati non va fusa con le schede
        # Markdown omonime di altre cartelle; la ricorsione resta attiva.
        return load_model(source, docs_dir=docs_dir, include_stubs=include_stubs).records
    return load_model(source, docs_dir=docs_dir, include_stubs=include_stubs).records
