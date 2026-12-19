"""Report HTML autocontenuto (requisito opzionale "dashboard grafica").

Nessuna dipendenza esterna: un solo file con CSS e un piccolo script di
filtro, apribile offline in qualsiasi browser.
"""

from __future__ import annotations

import html
import json

STATUS_COLORS = {
    "COVERED": "#1f7a3a",
    "PARTIAL": "#a86b00",
    "CONTRADICTION": "#b42318",
    "MISSING": "#7a2e8e",
    "NEEDS_REVIEW": "#1d6f8f",
    "GOLD_PLATING": "#5b5b5b",
    "DANGLING_TRACE": "#5b5b5b",
}


def _e(value: object) -> str:
    return html.escape(str(value), quote=True)


def _pct(done: int, total: int) -> float:
    return 0.0 if not total else round(100 * done / total, 1)


def render_html_report(report: dict, title: str = "SpecCheck — Tracciabilità UC ↔ Requisiti") -> str:
    summary = report["summary"]
    statuses = summary.get("statuses", {})
    total_uc = summary.get("total_use_cases", 0)
    total_req = summary.get("total_requirements", 0)
    covered = statuses.get("COVERED", 0)
    with_reqs = summary.get("use_cases_with_requirements", 0)
    traced = summary.get("traced_requirements", 0)

    cards = "".join(
        f'<div class="card" style="border-color:{STATUS_COLORS[s]}"><span>{_e(s)}</span>'
        f"<b>{statuses.get(s, 0)}</b></div>"
        for s in ("COVERED", "PARTIAL", "CONTRADICTION", "MISSING")
    )
    bars = "".join(
        f'<div class="bar"><label>{_e(label)} <small>({done}/{total})</small></label>'
        f'<div class="track"><div class="fill" style="width:{_pct(done, total)}%"></div></div>'
        f"<span>{_pct(done, total)}%</span></div>"
        for label, done, total in (
            ("UC rilevati nelle specifiche", with_reqs, total_uc),
            ("UC coperti integralmente", covered, total_uc),
            ("Requisiti giustificati da UC", traced, total_req),
        )
    )

    rows = []
    for row in report["use_cases"]:
        reqs = ", ".join(
            _e(m["id"]) + ("<sup>D</sup>" if m.get("link_origin") == "declared" else "")
            for m in row.get("matched_requirements", [])
        ) or "—"
        disc = "".join(
            f"<li><code>{_e(d['kind'])}</code> <i>{_e(d['source'])}</i> — {_e(d['message'])}</li>"
            for d in row.get("discrepancies", [])
        )
        obligations = "".join(
            f'<tr><td>{_e(o["source"])}</td><td>{_e(o["kind"])}</td>'
            f'<td><span class="pill" style="background:{STATUS_COLORS.get(o["status"], "#444")}">{_e(o["status"])}</span></td>'
            f'<td>{_e(o["text"])}</td><td>{_e(o.get("reason", ""))}</td></tr>'
            for o in row.get("obligations", [])
        )
        s = row["status"]
        rows.append(
            f'<tbody class="uc" data-status="{_e(s)}"><tr class="head">'
            f"<td><b>{_e(row['uc_id'])}</b></td><td>{_e(row['uc_name'])}</td>"
            f'<td><span class="pill" style="background:{STATUS_COLORS.get(s, "#444")}">{_e(s)}</span></td>'
            f"<td>{row['summary']['covered']}/{row['summary']['obligations']}</td><td>{reqs}</td></tr>"
            f'<tr class="detail"><td colspan="5"><details><summary>Dettaglio obblighi e discrepanze</summary>'
            f"<ul>{disc or '<li>Nessuna discrepanza.</li>'}</ul>"
            f'<table class="obl"><tr><th>Origine</th><th>Tipo</th><th>Esito</th><th>Testo UC</th><th>Motivazione</th></tr>{obligations}</table>'
            f"</details></td></tr></tbody>"
        )

    extra = []
    for item in report.get("untraced_requirements", []) + report.get("dangling_traces", []):
        extra.append(
            f'<li><span class="pill" style="background:{STATUS_COLORS.get(item["status"], "#444")}">'
            f"{_e(item['status'])}</span> <b>{_e(item['req_id'])}</b> — {_e(item['title'])}: {_e(item['reason'])}</li>"
        )
    diag = report.get("diagnostics", {})
    notes = [*diag.get("security", []), *diag.get("model", [])]
    notes_html = "".join(f"<li><code>{_e(n['code'])}</code> {_e(n['message'])}</li>" for n in notes)
    sources = report.get("sources", {})
    meta = " · ".join(
        f"{_e(k)}: <code>{_e(v)}</code>" for k, v in sources.items() if v
    )
    data_json = _e(json.dumps(report.get("summary", {}), ensure_ascii=False))

    return f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(title)}</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f6f7f9;color:#1c1e21}}
header{{background:#1B365D;color:#fff;padding:18px 28px}} header h1{{margin:0;font-size:20px}} header p{{margin:4px 0 0;opacity:.9;font-size:13px}} header code{{background:rgba(255,255,255,.16);color:#fff}}
main{{padding:20px 28px;max-width:1200px;margin:auto}} section{{background:#fff;border-radius:10px;padding:16px 20px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
.cards{{display:flex;gap:12px;flex-wrap:wrap}} .card{{border-left:6px solid;padding:10px 16px;background:#fafafa;border-radius:6px;min-width:140px}}
.card span{{display:block;font-size:12px;color:#555}} .card b{{font-size:26px}}
.bar{{display:grid;grid-template-columns:280px 1fr 60px;align-items:center;gap:10px;margin:8px 0;font-size:14px}}
.track{{background:#e6e8eb;border-radius:6px;height:12px;overflow:hidden}} .fill{{background:#2B6CB0;height:100%}}
table{{width:100%;border-collapse:collapse;font-size:14px}} th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid #eee;vertical-align:top}}
.pill{{color:#fff;border-radius:10px;padding:2px 8px;font-size:12px;white-space:nowrap}} tr.detail td{{background:#fcfcfd}}
.obl td,.obl th{{font-size:12.5px}} details summary{{cursor:pointer;color:#2B6CB0}} .filters button{{margin-right:6px;border:1px solid #ccd;background:#fff;border-radius:6px;padding:4px 10px;cursor:pointer}}
.filters button.active{{background:#1B365D;color:#fff}} code{{background:#eef1f5;padding:1px 4px;border-radius:4px}}
</style></head><body>
<header><h1>{_e(title)}</h1><p>{meta}</p></header>
<main>
<section><h2>Stato di avanzamento</h2><div class="cards">{cards}</div>{bars}
<p><small>Verifica requisiti → codice: non ancora disponibile (perimetro del PoC).</small></p></section>
<section><h2>Casi d'uso</h2>
<div class="filters">Filtra: <button class="active" data-f="ALL">Tutti</button><button data-f="COVERED">Coperti</button><button data-f="PARTIAL">Parziali</button><button data-f="CONTRADICTION">Contraddizioni</button><button data-f="MISSING">Mancanti</button></div>
<table><thead><tr><th>ID</th><th>Caso d'uso</th><th>Esito</th><th>Obblighi</th><th>Requisiti (<sup>D</sup>=dichiarato)</th></tr></thead>
{''.join(rows)}</table></section>
<section><h2>Requisiti non tracciati e tracce pendenti</h2><ul>{''.join(extra) or '<li>Nessuno.</li>'}</ul></section>
{f'<section><h2>Avvisi sul modello e sicurezza</h2><ul>{notes_html}</ul></section>' if notes_html else ''}
</main>
<script type="application/json" id="summary">{data_json}</script>
<script>
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{{
 document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('active'));b.classList.add('active');
 const f=b.dataset.f;document.querySelectorAll('tbody.uc').forEach(t=>{{t.style.display=(f==='ALL'||t.dataset.status===f)?'':'none';}});
}}));
</script></body></html>
"""
