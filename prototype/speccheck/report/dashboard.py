"""Dashboard deterministica a terminale per la tracciabilità UC <-> Requisiti."""

from __future__ import annotations

STATUS_BADGES = {
    "COVERED": "[OK] COVERED",
    "PARTIAL": "[!!] PARTIAL",
    "CONTRADICTION": "[XX] CONTRADICTION",
    "MISSING": "[--] MISSING",
    "NEEDS_REVIEW": "[??] NEEDS_REVIEW",
}

ANSI_COLORS = {
    "COVERED": "\033[32m",
    "PARTIAL": "\033[33m",
    "CONTRADICTION": "\033[31m",
    "MISSING": "\033[35m",
    "NEEDS_REVIEW": "\033[36m",
    "RESET": "\033[0m",
    "BOLD": "\033[1m",
}


def _truncate(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    return text[: max(1, width - 3)] + "..."


def _format_status(status: str, use_color: bool) -> str:
    label = STATUS_BADGES.get(status, status)
    if not use_color:
        return label
    color = ANSI_COLORS.get(status, "")
    return f"{color}{label}{ANSI_COLORS['RESET']}" if color else label


def render_terminal_dashboard(report: dict, use_color: bool = False) -> str:
    """Genera la dashboard testuale delle discrepanze UC <-> Requisiti."""
    summary = report["summary"]
    statuses = summary.get("statuses", {})
    sources = report.get("sources", {})

    lines: list[str] = []
    sep = "=" * 88
    sub_sep = "-" * 88

    lines.append(sep)
    title = "SPECCHECK — DASHBOARD DI TRACCIABILITA' UC <-> REQUISITI"
    lines.append(
        f"{ANSI_COLORS['BOLD']}{title}{ANSI_COLORS['RESET']}" if use_color else title
    )
    lines.append(sep)
    if sources:
        lines.append(f"Sorgente UC        : {sources.get('use_cases', '-')}")
        if sources.get("docs"):
            lines.append(f"Documentazione UC  : {sources['docs']}")
        lines.append(f"Specifiche         : {sources.get('requirements', '-')}")
        lines.append(sub_sep)

    lines.append(
        f"UC analizzati: {summary['total_use_cases']}  |  "
        f"Requisiti totali: {summary['total_requirements']}  |  "
        f"Tracciati: {summary['traced_requirements']}  |  "
        f"Non tracciati (Gold Plating): {summary['untraced_requirements']}"
    )
    lines.append(
        "Stati UC     : "
        f"COVERED={statuses.get('COVERED', 0)}  "
        f"PARTIAL={statuses.get('PARTIAL', 0)}  "
        f"CONTRADICTION={statuses.get('CONTRADICTION', 0)}  "
        f"MISSING={statuses.get('MISSING', 0)}"
    )

    metrics = report.get("metrics")
    if metrics:
        lines.append(
            f"Benchmark    : accuracy={metrics['accuracy']:.2%}  "
            f"macro_f1={metrics['macro_f1']:.4f}  "
            f"coverage={metrics['prediction_coverage']:.2%}"
        )

    lines.append(sep)
    lines.append(
        f"{'UC ID':<10} | {'Caso d\'Uso':<28} | {'Stato':<18} | {'Obblighi':<8} | {'Requisiti Associati'}"
    )
    lines.append(sub_sep)

    for row in report["use_cases"]:
        req_ids = ", ".join(m["id"] for m in row.get("matched_requirements", [])) or "-"
        obl_sum = row.get("summary", {})
        obl_txt = f"{obl_sum.get('covered', 0)}/{obl_sum.get('obligations', 0)}"
        badge = _format_status(row["status"], use_color)
        pad_extra = len(badge) - len(STATUS_BADGES.get(row["status"], row["status"]))
        lines.append(
            f"{row['uc_id']:<10} | "
            f"{_truncate(row['uc_name'], 28):<28} | "
            f"{badge:<{18 + pad_extra}} | "
            f"{obl_txt:<8} | "
            f"{_truncate(req_ids, 24)}"
        )

    with_discrepancies = [
        row for row in report["use_cases"] if row.get("discrepancies")
    ]
    lines.append(sep)
    lines.append(f"DISCREPANZE RILEVATE ({len(with_discrepancies)} casi d'uso)")
    lines.append(sub_sep)
    if not with_discrepancies:
        lines.append("Nessuna discrepanza rilevata.")
    else:
        for row in with_discrepancies:
            req_ids = ", ".join(m["id"] for m in row.get("matched_requirements", [])) or "nessuno"
            lines.append(
                f"* {row['uc_id']} ({row['uc_name']}) [{row['status']}] — Requisiti: {req_ids}"
            )
            for disc in row["discrepancies"]:
                lines.append(
                    f"    - [{disc['kind']}] ({disc['source']}): {disc['message']}"
                )

    untraced = report.get("untraced_requirements", [])
    lines.append(sep)
    lines.append(f"REQUISITI NON TRACCIATI / GOLD PLATING ({len(untraced)})")
    lines.append(sub_sep)
    if not untraced:
        lines.append("Tutti i requisiti risultano collegati ad almeno un caso d'uso.")
    else:
        for req in untraced:
            lines.append(
                f"* {req['req_id']} — {req['title']} [{req['status']}]: {req['reason']}"
            )

    lines.append(sep)
    return "\n".join(lines)
