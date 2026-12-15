"""Parsing dei requisiti identificati da heading Markdown."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

REQUIREMENT_HEADING = re.compile(
    r"^#{2,4}\s+(?P<id>(?:RF|RNF|REQ)(?:-[A-Z0-9]+)*-\d{2,4})\s*[—–:-]\s*(?P<title>.+?)\s*$"
)
ANY_HEADING = re.compile(r"^#{1,4}\s+")
HORIZONTAL_RULE = re.compile(r"^\s*(?:---+|\*\*\*+|___+)\s*$")


@dataclass(frozen=True)
class Requirement:
    id: str
    title: str
    text: str

    @property
    def document(self) -> str:
        return f"{self.id} {self.title} {self.text}"


def parse_requirements(text: str) -> list[Requirement]:
    requirements: list[Requirement] = []
    current_id: str | None = None
    current_title = ""
    body: list[str] = []
    seen_ids: set[str] = set()

    def finish() -> None:
        if current_id is None:
            return
        content = "\n".join(line.strip() for line in body if line.strip())
        if not content:
            raise ValueError(f"Il requisito {current_id} non contiene una descrizione")
        requirements.append(Requirement(current_id, current_title, content))

    for line in text.splitlines():
        match = REQUIREMENT_HEADING.match(line)
        if match:
            finish()
            requirement_id = match.group("id")
            if requirement_id in seen_ids:
                raise ValueError(f"ID requisito duplicato: {requirement_id}")
            seen_ids.add(requirement_id)
            current_id = requirement_id
            current_title = match.group("title").strip()
            body = []
        elif ANY_HEADING.match(line):
            finish()
            current_id = None
            current_title = ""
            body = []
        elif current_id is not None:
            if not HORIZONTAL_RULE.match(line):
                body.append(line)

    finish()
    if not requirements:
        raise ValueError("Nessun requisito trovato: attesi heading '### RF-... — titolo'")
    return requirements


def load_requirements(path: Path) -> list[Requirement]:
    return parse_requirements(path.read_text(encoding="utf-8-sig"))