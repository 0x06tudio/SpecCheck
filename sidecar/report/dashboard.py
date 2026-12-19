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
WIDTH = 92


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


def _bar(done: int, total: int, width: int = 30) -> str:
    if total <= 0:
        return "[" + "." * width + "]   n/d"
    filled = round(width * done / total)
    return f"[{'#' * filled}{'.' * (width - filled)}] {done / total:6.1%}"


def _bold(text: str, use_color: bool) -> str:
    return f"{ANSI_COLORS['BOLD']}{text}{ANSI_COLORS['RESET']}" if use_color else text


def render_terminal_dashboard(report: dict, use_color: bool = False) -> str:
    """Genera la dashboard testuale delle discrepanze UC <-> Requisiti."""
    summary = report["summary"]
    statuses = summary.get("statuses", {})
    sources = report.get("sources", {})
    total_uc = summary.get("total_use_cases", 0)
    total_req = summary.get("total_requirements", 0)

    lines: list[str] = []
    sep = "=" * WIDTH
    sub_sep = "-" * WIDTH

    lines.append(sep)
    lines.append(_bold("SPECCHECK — DASHBOARD DI TRACCIABILITA' UC <-> REQUISITI", use_color))
    lines.append(sep)
    if report.get("project"):
        lines.append(f"Progetto           : {report['project']}")
    if sources:
        lines.append(f"Sorgente UC        : {sources.get('use_cases', '-')}")
        if sources.get("docs"):
            lines.append(f"Documentazione UC  : {sources['docs']}")
        lines.append(f"Specifiche         : {sources.get('requirements', '-')}")
    if report.get("language"):
        mode = "dichiarato + inferito" if summary.get("declared_traces") else "inferito"
        lines.append(f"Lingua / tracciam. : {report['language']} / collegamenti {mode}")
    lines.append(sub_sep)

    lines.append(_bold("STATO DI AVANZAMENTO", use_color))
    covered = statuses.get("COVERED", 0)
    with_reqs = summary.get(
        "use_cases_with_requirements",
        sum(1 for row in report["use_cases"] if row.get("matched_requirements")),
    )
    lines.append(f"  UC rilevati nelle specifiche   {_bar(with_reqs, total_uc)}  ({with_reqs}/{total_uc})")
    lines.append(f"  UC coperti integralmente       {_bar(covered, total_uc)}  ({covered}/{total_uc})")
    traced = summary.get("traced_requirements", 0)
    lines.append(f"  Requisiti giustificati da UC   {_bar(traced, total_req)}  ({traced}/{total_req})")
    lines.append(
        "  Requisiti -> codice            non ancora verificato (fuori dal perimetro del PoC)"
    )
    lines.append(sub_sep)
    lines.append(
        f"UC analizzati: {total_uc}  |  Requisiti totali: {total_req}  |  "
        f"Tracciati: {traced}  |  Non tracciati (Gold Plating): {summary.get('untraced_requirements', 0)}"
        + (
            f"  |  Tracce pendenti: {summary['dangling_traces']}"
            if summary.get("dangling_traces")
            else ""
        )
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

    links = report.get("link_metrics")
    if links:
        lines.append(
            f"Collegamenti  : precision={links['precision']:.2%}  recall={links['recall']:.2%}  "
            f"({links['correct_links']}/{links['predicted_links']} corretti, {links['gold_links']} attesi)"
        )

    lines.append(sep)
    header_uc = "Caso d'Uso"
    lines.append(
        f"{'UC ID':<12} | {header_uc:<28} | {'Stato':<18} | {'Obblighi':<8} | Requisiti (D=dichiarato)"
    )
    lines.append(sub_sep)
    for row in report["use_cases"]:
        req_ids = ", ".join(
            m["id"] + ("(D)" if m.get("link_origin") == "declared" else "")
            for m in row.get("matched_requirements", [])
        ) or "-"
        obl_sum = row.get("summary", {})
        obl_txt = f"{obl_sum.get('covered', 0)}/{obl_sum.get('obligations', 0)}"
        badge = _format_status(row["status"], use_color)
        pad_extra = len(badge) - len(STATUS_BADGES.get(row["status"], row["status"]))
        lines.append(
            f"{_truncate(row['uc_id'], 12):<12} | "
            f"{_truncate(row['uc_name'], 28):<28} | "
            f"{badge:<{18 + pad_extra}} | "
            f"{obl_txt:<8} | "
            f"{_truncate(req_ids, 26)}"
        )

    with_discrepancies = [row for row in report["use_cases"] if row.get("discrepancies")]
    lines.append(sep)
    lines.append(_bold(f"DISCREPANZE RILEVATE ({len(with_discrepancies)} casi d'uso)", use_color))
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
                lines.append(f"    - [{disc['kind']}] ({disc['source']}): {disc['message']}")

    untraced = report.get("untraced_requirements", [])
    lines.append(sep)
    lines.append(_bold(f"REQUISITI NON TRACCIATI / GOLD PLATING ({len(untraced)})", use_color))
    lines.append(sub_sep)
    if not untraced:
        lines.append("Tutti i requisiti risultano collegati ad almeno un caso d'uso.")
    else:
        for req in untraced:
            lines.append(f"* {req['req_id']} — {req['title']} [{req['status']}]: {req['reason']}")

    dangling = report.get("dangling_traces", [])
    if dangling:
        lines.append(sep)
        lines.append(_bold(f"TRACCE PENDENTI ({len(dangling)})", use_color))
        lines.append(sub_sep)
        for req in dangling:
            lines.append(f"* {req['req_id']} — {req['title']} [{req['status']}]: {req['reason']}")

    diagnostics = report.get("diagnostics", {})
    notes = [*diagnostics.get("security", []), *diagnostics.get("model", [])]
    if notes:
        lines.append(sep)
        lines.append(_bold(f"AVVISI SUL MODELLO E SICUREZZA ({len(notes)})", use_color))
        lines.append(sub_sep)
        for finding in notes[:25]:
            lines.append(f"* [{finding['level']}] {finding['code']}: {finding['message']}")
        if len(notes) > 25:
            lines.append(f"  ... altri {len(notes) - 25} avvisi nel report JSON")

    lines.append(sep)
    lines.append(
        "Legenda: COVERED tutti gli obblighi coperti | PARTIAL obblighi omessi | "
        "CONTRADICTION la specifica contraddice l'UC | MISSING nessun requisito"
    )
    lines.append(sep)
    return "\n".join(lines)


def render_lint(findings: list[dict], title: str = "CONTROLLI SUL MODELLO DEI CASI D'USO") -> str:
    lines = ["=" * WIDTH, title, "=" * WIDTH]
    errors = [f for f in findings if f["level"] == "ERROR"]
    warnings = [f for f in findings if f["level"] != "ERROR"]
    lines.append(f"Errori bloccanti: {len(errors)}  |  Avvisi: {len(warnings)}")
    lines.append("-" * WIDTH)
    if not findings:
        lines.append("Nessun problema rilevato.")
    for finding in findings:
        lines.append(f"* [{finding['level']}] {finding['code']} ({finding['target']}): {finding['message']}")
    lines.append("=" * WIDTH)
    return "\n".join(lines)
