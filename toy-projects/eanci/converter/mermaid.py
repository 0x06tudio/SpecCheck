"""Generazione e parsing dei diagrammi Mermaid dei casi d'uso."""

from __future__ import annotations

import re

NODE = re.compile(r"^\s*([A-Za-z0-9_]+)\s*(?:\(\[|\(|\[|\{)")
EDGE = re.compile(
    r"^\s*([A-Za-z0-9_]+)\s*(-\.->|-->|==>)\s*(?:\|[^|]*\|\s*)?([A-Za-z0-9_]+)"
)


def node_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value)


def to_mermaid(uc: dict) -> str:
    actors = uc["actors"]["primary"] + uc["actors"]["secondary"]
    lines = ["flowchart LR"]
    for actor in actors:
        lines.append(f"  {node_id(actor)}([{actor}])")
    lines.append(f'  subgraph SYS["{uc["actors"]["system"]}"]')
    lines.append(f'    {node_id(uc["id"])}({uc["id"]}<br/>{uc["name"]})')
    for include in uc["includes"]:
        lines.append(f"    {node_id(include)}({include})")
    for extend in uc["extends"]:
        lines.append(f"    {node_id(extend)}({extend})")
    lines.append("  end")
    for actor in actors:
        lines.append(f"  {node_id(actor)} --> {node_id(uc['id'])}")
    for include in uc["includes"]:
        lines.append(f"  {node_id(uc['id'])} -.->|include| {node_id(include)}")
    for extend in uc["extends"]:
        lines.append(f"  {node_id(uc['id'])} -.->|extend| {node_id(extend)}")
    return "\n".join(lines) + "\n"


def parse_mermaid(text: str) -> tuple[set[str], set[tuple[str, str, str]]]:
    nodes: set[str] = set()
    edges: set[tuple[str, str, str]] = set()
    for line in text.splitlines():
        edge = EDGE.match(line)
        if edge:
            edges.add((edge.group(1), edge.group(2), edge.group(3)))
            nodes.update([edge.group(1), edge.group(3)])
            continue
        node = NODE.match(line)
        if node:
            nodes.add(node.group(1))
    return nodes, edges


def expected(uc: dict) -> tuple[set[str], set[tuple[str, str, str]]]:
    actors = uc["actors"]["primary"] + uc["actors"]["secondary"]
    nodes = {node_id(uc["id"]), *(node_id(actor) for actor in actors)}
    nodes.update(node_id(include) for include in uc["includes"])
    nodes.update(node_id(extend) for extend in uc["extends"])
    edges = {(node_id(actor), "-->", node_id(uc["id"])) for actor in actors}
    edges.update(
        (node_id(uc["id"]), "-.->", node_id(include)) for include in uc["includes"]
    )
    edges.update(
        (node_id(uc["id"]), "-.->", node_id(extend)) for extend in uc["extends"]
    )
    return nodes, edges
