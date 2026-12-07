"""Baseline di retrieval BM25 (nessuna dipendenza esterna)."""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")
TOKEN = re.compile(r"[a-z0-9]+")

STOPWORDS = set(
    """
    il lo la i gli le un uno una di da in con su per tra fra e ed a al alla allo
    ai alle agli del della dello dei delle degli che non chi cui come dove quando
    se nel nella nello nei nelle negli questo questa questi queste quello quella
    sono essere stato stata viene vengono ha hanno deve devono può possono più
    anche così già ancora quindi allora nel sul sulla sui sulle dal dalla dai
    dalle al alla ai alle
    """.split()
)


def tokenize(text: str) -> list[str]:
    text = CAMEL.sub(" ", text)
    return [token for token in TOKEN.findall(text.lower()) if token not in STOPWORDS and len(token) > 1]


def uc_document(uc: dict) -> str:
    parts = [uc["name"]]
    parts += uc["actors"]["primary"] + uc["actors"]["secondary"]
    parts += [step["action"] for step in uc["main_flow"]]
    parts += [quality["constraint"] for quality in uc["quality_reqs"]]
    parts += uc["postconditions"]
    return " ".join(parts)


def code_document(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    package = re.search(r"package\s+([\w.]+);", text)
    cls = re.search(r"public\s+(?:abstract\s+)?(?:class|interface)\s+(\w+)", text)
    javadoc = " ".join(re.findall(r"/\*\*(.*?)\*/", text, re.S))
    methods = re.findall(r"public\s+[\w<>\[\],\s]+\s+(\w+)\s*\(", text)
    return " ".join(
        filter(
            None,
            [
                package.group(1) if package else "",
                cls.group(1) if cls else path.stem,
                javadoc,
                " ".join(methods),
            ],
        )
    )


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.tokens = [tokenize(document) for document in documents]
        self.k1 = k1
        self.b = b
        self.n = len(self.tokens)
        self.avgdl = sum(len(tokens) for tokens in self.tokens) / max(1, self.n)
        self.tf = [Counter(tokens) for tokens in self.tokens]
        self.df: Counter[str] = Counter()
        for tokens in self.tokens:
            self.df.update(set(tokens))

    def idf(self, term: str) -> float:
        n = self.df.get(term, 0)
        return math.log(1 + (self.n - n + 0.5) / (n + 0.5))

    def score(self, query: list[str], index: int) -> float:
        tf = self.tf[index]
        dl = len(self.tokens[index])
        total = 0.0
        for term in query:
            frequency = tf.get(term, 0)
            if not frequency:
                continue
            total += self.idf(term) * frequency * (self.k1 + 1) / (
                frequency + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            )
        return total

    def rank(self, document: str) -> list[tuple[float, int]]:
        query = tokenize(document)
        scores = [(self.score(query, index), index) for index in range(self.n)]
        return sorted(scores, reverse=True)
