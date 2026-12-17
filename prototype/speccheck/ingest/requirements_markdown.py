"""Parsing delle specifiche dei requisiti scritte in Markdown.

Formati accettati (anche mescolati nello stesso documento):

* heading con identificativo: ``### RF-01 — Titolo``, ``## FR-3: Title``,
  ``#### [REQ-AUTH-02] Titolo``;
* elementi di lista in grassetto: ``- **RF-01** — Titolo: descrizione``.

L'identificativo è riconosciuto da un pattern configurabile (default: lettere
maiuscole, eventuali segmenti separati da ``-``/``_``/``.`` e almeno una cifra).
Le righe di metadati come ``- **Fonte:** UC-01, UC-02`` o ``Source: UC1``
dichiarano esplicitamente i casi d'uso da cui il requisito deriva
(tracciamento deterministico); vengono rimosse dal testo usato per il
confronto semantico.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_REQUIREMENT_ID = r"(?!UC[-_\d])[A-Z][A-Z0-9]*(?:[-_.][A-Z0-9]+)*"
DEFAULT_USE_CASE_ID = (
    r"\bUC[-_]?(?:[A-Z]{1,8}[-_])?\d{1,4}(?:\.\d{1,3})*(?:[A-Z]\d{1,3})?\b"
)

ANY_HEADING = re.compile(r"^#{1,6}\s+(?P<text>.*)$")
HORIZONTAL_RULE = re.compile(r"^\s*(?:---+|\*\*\*+|___+)\s*$")
NONFUNCTIONAL_ID = re.compile(r"^(?:RNF|NFR|NF|QR|RQ|RV)\b|[-_.](?:NF|NFR|RNF)[-_.]", re.IGNORECASE)
TRACE_LABELS = (
    # italiano
    "fonte", "fonti", "origine", "casi d'uso", "caso d'uso", "tracciato da", "deriva da",
    "riferimenti uc",
    # inglese
    "source", "sources", "origin", "traces", "traces to", "use case", "use cases",
    "derived from", "satisfies", "uc",
)


@dataclass(frozen=True)
class Requirement:
    id: str
    title: str
    text: str
    traces: tuple[str, ...] = ()
    kind: str = "functional"
    section: str = ""
    line: int = 0
    metadata: dict[str, str] = field(default_factory=dict, compare=False, hash=False)

    @property
    def document(self) -> str:
        return f"{self.id} {self.title} {self.text}"

    @property
    def is_nonfunctional(self) -> bool:
        return self.kind == "non-functional"


def _compile_patterns(requirement_id: str) -> tuple[re.Pattern[str], re.Pattern[str]]:
    heading = re.compile(
        rf"^#{{2,6}}\s+(?:\*\*)?\[?(?P<id>{requirement_id})\]?(?:\*\*)?"
        rf"\s*(?:[—–:\-.)]|\s)\s*(?P<title>.+?)\s*$"
    )
    bullet = re.compile(
        rf"^\s*[-*+]\s+\*\*\[?(?P<id>{requirement_id})\]?\*\*\s*[—–:\-.)]?\s*(?P<title>.+?)\s*$"
    )
    return heading, bullet


def _trace_line_re() -> re.Pattern[str]:
    labels = "|".join(sorted((re.escape(label) for label in TRACE_LABELS), key=len, reverse=True))
    return re.compile(
        rf"^\s*(?:[-*+]\s*)?(?:\*\*|_)?(?P<label>{labels})(?:\*\*|_)?\s*(?:\*\*)?\s*[:=]\s*(?:\*\*)?\s*(?P<value>.+)$",
        re.IGNORECASE,
    )


TRACE_LINE_RE = _trace_line_re()
META_LINE_RE = re.compile(
    r"^\s*[-*+]\s*\*\*(?P<label>[^*:]{2,30}):?\*\*\s*:?\s*(?P<value>.+)$"
)


def _has_digit(identifier: str) -> bool:
    return any(char.isdigit() for char in identifier)


def _is_nonfunctional(req_id: str, section: str, title: str) -> bool:
    if NONFUNCTIONAL_ID.search(req_id):
        return True
    lowered = f"{section} {title}".lower()
    return any(
        marker in lowered
        for marker in ("non funzional", "non-funzional", "non-functional", "non functional")
    )


def parse_requirements(
    text: str,
    requirement_id_pattern: str = DEFAULT_REQUIREMENT_ID,
    use_case_id_pattern: str = DEFAULT_USE_CASE_ID,
) -> list[Requirement]:
    heading_re, bullet_re = _compile_patterns(requirement_id_pattern)
    uc_id_re = re.compile(use_case_id_pattern)

    requirements: list[Requirement] = []
    seen_ids: set[str] = set()
    current: dict | None = None
    section = ""

    def finish() -> None:
        nonlocal current
        if current is None:
            return
        body_lines = [line.strip() for line in current["body"] if line.strip()]
        content = "\n".join(body_lines)
        if not content:
            # Requisito in forma di lista su una sola riga: il titolo è il testo.
            if current["inline"]:
                head, sep, tail = current["title"].partition(":")
                if sep and tail.strip() and len(head) <= 80:
                    current["title"] = head.strip()
                    content = tail.strip()
                else:
                    content = current["title"]
            else:
                raise ValueError(f"Il requisito {current['id']} non contiene una descrizione")
        requirements.append(
            Requirement(
                id=current["id"],
                title=current["title"],
                text=content,
                traces=tuple(dict.fromkeys(current["traces"])),
                kind=(
                    "non-functional"
                    if _is_nonfunctional(current["id"], current["section"], current["title"])
                    else "functional"
                ),
                section=current["section"],
                line=current["line"],
                metadata=dict(current["metadata"]),
            )
        )
        current = None

    def start(match: re.Match[str], line_no: int, inline: bool) -> bool:
        nonlocal current
        req_id = match.group("id")
        if not _has_digit(req_id):
            return False
        finish()
        if req_id in seen_ids:
            raise ValueError(f"ID requisito duplicato: {req_id}")
        seen_ids.add(req_id)
        title = match.group("title").strip().strip("*").strip()
        current = {
            "id": req_id,
            "title": title,
            "body": [],
            "traces": [],
            "section": section,
            "line": line_no,
            "inline": inline,
            "metadata": {},
        }
        return True

    for line_no, line in enumerate(text.splitlines(), start=1):
        heading_match = heading_re.match(line)
        if heading_match and start(heading_match, line_no, inline=False):
            continue
        any_heading = ANY_HEADING.match(line)
        if any_heading:
            finish()
            section = any_heading.group("text").strip()
            continue
        bullet_match = bullet_re.match(line)
        if bullet_match and start(bullet_match, line_no, inline=True):
            continue
        if current is None or HORIZONTAL_RULE.match(line):
            continue

        trace_match = TRACE_LINE_RE.match(line)
        if trace_match:
            ids = uc_id_re.findall(trace_match.group("value"))
            if ids:
                current["traces"].extend(ids)
                continue
        meta_match = META_LINE_RE.match(line)
        if meta_match and len(meta_match.group("value")) < 80:
            label = meta_match.group("label").strip().lower()
            if label in {"priorità", "priorita", "priority", "tipo", "type", "stato", "status"}:
                current["metadata"][label] = meta_match.group("value").strip().strip("`")
                continue
        current["body"].append(line)

    finish()
    if not requirements:
        raise ValueError(
            "Nessun requisito trovato: attesi heading '### RF-01 — Titolo' "
            "o elementi '- **RF-01** — Titolo'"
        )
    return requirements


def load_requirements(
    path: Path,
    requirement_id_pattern: str = DEFAULT_REQUIREMENT_ID,
    use_case_id_pattern: str = DEFAULT_USE_CASE_ID,
) -> list[Requirement]:
    """Carica i requisiti da un file Markdown o da tutti i ``.md`` di una cartella."""
    if path.is_dir():
        files = [p for p in sorted(path.rglob("*.md")) if p.name.upper() != "README.MD"]
        if not files:
            raise ValueError(f"Nessun file Markdown di requisiti trovato in {path}")
        collected: list[Requirement] = []
        seen: set[str] = set()
        for file in files:
            try:
                reqs = parse_requirements(
                    file.read_text(encoding="utf-8-sig"),
                    requirement_id_pattern,
                    use_case_id_pattern,
                )
            except ValueError as exc:
                if "Nessun requisito trovato" in str(exc):
                    continue
                raise
            for req in reqs:
                if req.id in seen:
                    raise ValueError(f"ID requisito duplicato tra file: {req.id} ({file})")
                seen.add(req.id)
                collected.append(req)
        if not collected:
            raise ValueError(f"Nessun requisito trovato nei file Markdown di {path}")
        return collected
    if not path.exists():
        raise FileNotFoundError(f"File dei requisiti non trovato: {path}")
    return parse_requirements(
        path.read_text(encoding="utf-8-sig"), requirement_id_pattern, use_case_id_pattern
    )
