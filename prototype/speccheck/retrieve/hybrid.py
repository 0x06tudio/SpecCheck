"""Retrieval ibrido BM25 e similarità vettoriale."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from importlib import import_module
from typing import Any

from .bm25 import BM25, tokenize

Encoder = Callable[[list[str]], Sequence[Sequence[float]]]


class SentenceTransformerEncoder:
    """Adattatore opzionale a sentence-transformers, caricato solo su richiesta."""

    def __init__(self, model_name: str) -> None:
        try:
            sentence_transformers = import_module("sentence_transformers")
        except ImportError as error:
            raise RuntimeError(
                "Per usare gli embedding installare sentence-transformers "
                "nell'ambiente Python attivo."
            ) from error
        model_type: Any = sentence_transformers.SentenceTransformer
        self.model = model_type(model_name)

    def __call__(self, texts: list[str]) -> Sequence[Sequence[float]]:
        vectors = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return vectors.tolist()


class HybridRetriever:
    def __init__(
        self,
        identifiers: list[str],
        documents: list[str],
        encoder: Encoder | None = None,
        lexical_weight: float = 0.5,
    ) -> None:
        if len(identifiers) != len(documents):
            raise ValueError("identifiers e documents devono avere la stessa lunghezza")
        if not identifiers:
            raise ValueError("Il corpus dei requisiti non può essere vuoto")
        if len(set(identifiers)) != len(identifiers):
            raise ValueError("Gli identificatori del corpus devono essere univoci")
        if not 0 <= lexical_weight <= 1:
            raise ValueError("lexical_weight deve essere compreso tra 0 e 1")

        self.identifiers = identifiers
        self.documents = documents
        self.lexical_weight = lexical_weight
        self.bm25 = BM25(documents)
        self.encoder = encoder
        self.document_vectors = self._encode(documents) if encoder else None

    def _encode(self, texts: list[str]) -> list[list[float]]:
        if self.encoder is None:
            return []
        vectors = [list(vector) for vector in self.encoder(texts)]
        if len(vectors) != len(texts):
            raise ValueError("L'encoder deve restituire un vettore per ogni testo")
        if vectors and (
            not vectors[0]
            or any(len(vector) != len(vectors[0]) for vector in vectors)
        ):
            raise ValueError("I vettori dell'encoder devono avere dimensioni coerenti")
        return vectors

    @staticmethod
    def _normalize(scores: list[float]) -> list[float]:
        if not scores:
            return []
        minimum = min(scores)
        maximum = max(scores)
        if maximum == minimum:
            return [0.0] * len(scores)
        return [(score - minimum) / (maximum - minimum) for score in scores]

    @staticmethod
    def _cosine(left: Sequence[float], right: Sequence[float]) -> float:
        left_norm = sum(value * value for value in left) ** 0.5
        right_norm = sum(value * value for value in right) ** 0.5
        if left_norm == 0 or right_norm == 0:
            raise ValueError("L'encoder non può restituire embedding nulli")
        return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)

    def rank(self, query: str, limit: int) -> list[dict[str, float | str]]:
        if limit < 1:
            raise ValueError("limit deve essere almeno 1")

        query_tokens = tokenize(query)
        lexical_scores = [
            self.bm25.score(query_tokens, index)
            for index in range(len(self.documents))
        ]
        lexical_normalized = self._normalize(lexical_scores)

        semantic_scores: list[float] | None = None
        semantic_normalized: list[float] | None = None
        if self.encoder is not None and self.document_vectors is not None:
            query_vectors = self._encode([query])
            if query_vectors and self.document_vectors:
                if len(query_vectors[0]) != len(self.document_vectors[0]):
                    raise ValueError(
                        "La dimensione dell'embedding della query non corrisponde al corpus"
                    )
                semantic_scores = [
                    self._cosine(query_vectors[0], vector)
                    for vector in self.document_vectors
                ]
                semantic_normalized = self._normalize(semantic_scores)

        rows: list[dict[str, float | str]] = []
        for index, identifier in enumerate(self.identifiers):
            if semantic_normalized is None:
                combined = lexical_normalized[index]
            else:
                combined = (
                    self.lexical_weight * lexical_normalized[index]
                    + (1 - self.lexical_weight) * semantic_normalized[index]
                )
            row: dict[str, float | str] = {
                "id": identifier,
                "document": self.documents[index],
                "score": combined,
                "bm25_score": lexical_scores[index],
            }
            if semantic_scores is not None:
                row["semantic_score"] = semantic_scores[index]
            rows.append(row)
        return sorted(
            rows,
            key=lambda row: (float(row["score"]), str(row["id"])),
            reverse=True,
        )[:limit]
