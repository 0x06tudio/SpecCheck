"""Segmentazione del testo eANCI nelle sei sezioni del caso d'uso.

Le etichette non sono sempre isolate su una riga: in alcuni file sono attaccate
al contenuto precedente o successivo (es. "...CartaD'identitaAttori partecipanti").
Per questo la segmentazione cerca le etichette in tutto il testo, non solo a
inizio riga.
"""

from __future__ import annotations

import re

LABELS = [
    ("name", r"nome\s+caso\s+d['\u2019\u00b4`]uso"),
    ("actors", r"attori\s+partecipanti"),
    ("flow", r"flusso\s+di\s+eventi"),
    ("pre", r"condizione\s+di\s+entrata"),
    ("post", r"condizioni\s+di\s+uscita"),
    ("quality", r"requisiti\s+di\s+qualit[a\u00e0]"),
]

_ALTERNATION = "|".join(f"(?P<{key}>{pattern})" for key, pattern in LABELS)
LABEL_RE = re.compile(_ALTERNATION, re.IGNORECASE)


def split_sections(text: str) -> dict[str, list[str]]:
    matches = list(LABEL_RE.finditer(text))
    out: dict[str, list[str]] = {}

    for index, match in enumerate(matches):
        key = match.lastgroup
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end]
        lines = [line.strip() for line in body.splitlines() if line.strip()]
        out.setdefault(key, []).extend(lines)

    return out
