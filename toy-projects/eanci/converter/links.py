"""Lettura dei link gold eANCI (XML + CSV) e split dev/test."""

from __future__ import annotations

import random
import re
from pathlib import Path

LINK_RE = re.compile(
    r"<source_artifact_id>(EA\d+)</source_artifact_id>\s*"
    r"<target_artifact_id>(EA\d+)</target_artifact_id>"
)


def parse_links(xml_path: Path) -> list[tuple[str, str]]:
    text = xml_path.read_text(encoding="utf-8")
    return LINK_RE.findall(text)


def parse_answer_csv(csv_path: Path) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for line in csv_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        source, target = line.split(",")
        rows.append((source.replace(".txt", ""), target.replace(".txt", "")))
    return rows


def split_linked(
    links: list[tuple[str, str]], dev_size: int = 12, seed: int = 42
) -> dict:
    sources = sorted({source for source, _ in links})
    shuffled = sources[:]
    random.Random(seed).shuffle(shuffled)
    return {
        "seed": seed,
        "dev": sorted(shuffled[:dev_size]),
        "test": sorted(shuffled[dev_size:]),
    }
