"""Scoring NLI locale per evidenze di entailment e contraddizione."""

from __future__ import annotations

from collections.abc import Sequence
from importlib import import_module
from typing import Any, Protocol


class EntailmentScorer(Protocol):
    def score_many(
        self, pairs: list[tuple[str, str]]
    ) -> list[dict[str, float]]: ...


def resolve_device(torch: Any, requested: str) -> str:
    if requested not in {"auto", "cpu", "cuda"}:
        raise ValueError("device deve essere 'auto', 'cpu' oppure 'cuda'")
    cuda_available = torch.cuda.is_available()
    if requested == "cuda" and not cuda_available:
        raise RuntimeError(
            "È stato richiesto CUDA ma torch.cuda.is_available() restituisce False. "
            "Installa una build di PyTorch compatibile con CUDA e verifica i driver."
        )
    if requested == "cuda" or (requested == "auto" and cuda_available):
        return "cuda"
    return "cpu"


class TransformersNliScorer:
    """Adattatore opzionale a un checkpoint NLI Hugging Face."""

    def __init__(
        self,
        model_name: str,
        local_files_only: bool = False,
        batch_size: int = 16,
        device: str = "auto",
    ) -> None:
        if batch_size < 1:
            raise ValueError("batch_size deve essere almeno 1")
        try:
            transformers = import_module("transformers")
            torch = import_module("torch")
        except ImportError as error:
            raise RuntimeError(
                "Per usare il confronto NLI installare transformers e torch."
            ) from error

        self.torch: Any = torch
        self.batch_size = batch_size
        self.device = resolve_device(torch, device)
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(
            model_name, local_files_only=local_files_only
        )
        self.model = transformers.AutoModelForSequenceClassification.from_pretrained(
            model_name, local_files_only=local_files_only
        )
        self.model.to(self.device)
        self.model.eval()

        labels = {
            int(index): str(label).lower()
            for index, label in self.model.config.id2label.items()
        }
        self.label_indices: dict[str, int] = {}
        for index, label in labels.items():
            if "entail" in label:
                self.label_indices["entailment"] = index
            elif "contrad" in label:
                self.label_indices["contradiction"] = index
            elif "neutral" in label:
                self.label_indices["neutral"] = index
        missing = {"entailment", "contradiction", "neutral"} - set(
            self.label_indices
        )
        if missing:
            raise ValueError(
                "Il modello non espone tutte le classi NLI attese; mancanti: "
                + ", ".join(sorted(missing))
            )

    def score_many(
        self, pairs: list[tuple[str, str]]
    ) -> list[dict[str, float]]:
        scores: list[dict[str, float]] = []
        for start in range(0, len(pairs), self.batch_size):
            batch = pairs[start : start + self.batch_size]
            premises = [premise for premise, _ in batch]
            hypotheses = [hypothesis for _, hypothesis in batch]
            tokens = self.tokenizer(
                premises,
                hypotheses,
                return_tensors="pt",
                padding=True,
                truncation=True,
            )
            tokens = {
                name: tensor.to(self.device) for name, tensor in tokens.items()
            }
            with self.torch.inference_mode():
                logits = self.model(**tokens).logits
                probabilities = self.torch.softmax(logits, dim=-1).tolist()
            scores.extend(
                {
                    label: float(row[index])
                    for label, index in self.label_indices.items()
                }
                for row in probabilities
            )
        return scores
