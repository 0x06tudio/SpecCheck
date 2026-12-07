"""Generazione di schede Caso d'Uso in formato Markdown con blocchi Mermaid."""

from __future__ import annotations

from .mermaid import to_mermaid


def to_markdown(uc: dict) -> str:
    actors = uc["actors"]
    primary = ", ".join(f"`{a}`" for a in actors["primary"]) or "nessuno"
    secondary = ", ".join(f"`{a}`" for a in actors["secondary"]) or "nessuno"
    mermaid_src = to_mermaid(uc).rstrip()

    lines = [
        f"# {uc['id']} — {uc['name']}",
        "",
        f"- **ID artefatto:** `{uc['artifact_id']}`",
        f"- **Livello formalismo:** `{uc['formality']}`",
        f"- **Sorgente:** `{uc['source']['path']}` (`sha256: {uc['source']['sha256'][:12]}...`)",
        "",
        "## Diagramma dei Casi d'Uso",
        "",
        "```mermaid",
        mermaid_src,
        "```",
        "",
        "## Attori",
        "",
        f"- **Principali:** {primary}",
        f"- **Secondari:** {secondary}",
        f"- **Sistema:** `{actors['system']}`",
        "",
        "## Precondizioni",
        "",
    ]
    if uc["preconditions"]:
        lines.extend(f"- {cond}" for cond in uc["preconditions"])
    else:
        lines.append("- Nessuna")

    lines.extend(["", "## Flusso principale", ""])
    for step in uc["main_flow"]:
        lines.append(f"{step['step']}. **[{step['subject']}]** {step['action']}")

    lines.extend(["", "## Relazioni e Flussi alternativi", ""])
    includes = ", ".join(f"`{item}`" for item in uc["includes"]) or "nessuna"
    extends = ", ".join(f"`{item}`" for item in uc["extends"]) or "nessuna"
    lines.append(f"- **Include:** {includes}")
    lines.append(f"- **Estende:** {extends}")
    if uc["alternatives"]:
        lines.append("- **Alternative:**")
        for alt in uc["alternatives"]:
            lines.append(f"  - `{alt['id']}` → `{alt['outcome']}`: {alt['condition']}")
    else:
        lines.append("- **Alternative:** nessuna")

    lines.extend(["", "## Postcondizioni", ""])
    if uc["postconditions"]:
        lines.extend(f"- {cond}" for cond in uc["postconditions"])
    else:
        lines.append("- Nessuna")

    lines.extend(["", "## Requisiti di qualità", ""])
    if uc["quality_reqs"]:
        for qr in uc["quality_reqs"]:
            checks = ", ".join(qr["checks"])
            lines.append(f"- `{qr['id']}` `[{checks}]`: {qr['constraint']}")
    else:
        lines.append("- Non previsti")

    if uc["notes"]:
        lines.extend(["", "## Note di normalizzazione", ""])
        lines.extend(f"- {note}" for note in uc["notes"])

    lines.append("")
    return "\n".join(lines)


def build_index(ucs: list[dict]) -> str:
    lines = [
        "# Indice Casi d'Uso eANCI",
        "",
        f"Totale casi d'uso normalizzati: **{len(ucs)}**",
        "",
        "| ID | Artefatto | Nome | Formalismo | Attori | Include | Estende |",
        "| :--- | :--- | :--- | :---: | :--- | :--- | :--- |",
    ]
    for uc in sorted(ucs, key=lambda item: item["id"]):
        actors = ", ".join(uc["actors"]["primary"] + uc["actors"]["secondary"])
        inc = ", ".join(uc["includes"]) or "-"
        ext = ", ".join(uc["extends"]) or "-"
        lines.append(
            f"| [{uc['id']}]({uc['id']}.md) | `{uc['artifact_id']}` | {uc['name']} | "
            f"`{uc['formality']}` | {actors} | {inc} | {ext} |"
        )
    lines.append("")
    return "\n".join(lines)
