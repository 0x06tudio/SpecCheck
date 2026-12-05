"""Conversione RTF -> testo per il dataset eANCI.

Verificato su 140 file reali:
- striprtf gestisce header, escape esadecimali e continuazioni di riga;
- resta un glifo Wingdings U+F0D8 (area private use) da rimuovere;
- l'encoding dichiarato nel file e' cp1252.
"""

from __future__ import annotations

import re

from striprtf.striprtf import rtf_to_text

PUA = re.compile(r"[\ue000-\uf8ff]")


def to_text(raw: bytes, encoding: str = "cp1252") -> str:
    source = raw.decode(encoding, errors="replace")
    text = rtf_to_text(source, encoding=encoding)
    text = PUA.sub("", text)
    lines = [" ".join(line.split()) for line in text.splitlines()]
    text = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def assert_clean(text: str, name: str) -> None:
    if "\\'" in text:
        raise ValueError(f"escape RTF residuo in {name}")
    if "\\\\" in text:
        raise ValueError(f"doppio backslash residuo in {name}")
    if "{" in text or "}" in text:
        raise ValueError(f"graffe RTF residue in {name}")
