"""Algoritmi semantici: retrieval ibrido, diagnosi NLI per obbligo e metriche di classificazione."""

from __future__ import annotations

import json
from contextlib import nullcontext
from types import SimpleNamespace

from sidecar.compare.trace import analyze_use_case, evaluate_statuses
from sidecar.compare.verify import StemmedBM25, verify_use_case
from sidecar.compare.entailment import TransformersNliScorer, resolve_device
from sidecar.ingest.requirements_markdown import parse_requirements
from sidecar.retrieve.hybrid import HybridRetriever


class FakeCuda:
    def __init__(self, available: bool) -> None:
        self.available = available

    def is_available(self) -> bool:
        return self.available


class FakeTorch:
    def __init__(self, cuda_available: bool) -> None:
        self.cuda = FakeCuda(cuda_available)


def test_auto_device_uses_cuda_when_available_and_cpu_otherwise() -> None:
    assert resolve_device(FakeTorch(cuda_available=True), "auto") == "cuda"
    assert resolve_device(FakeTorch(cuda_available=False), "auto") == "cpu"
    assert resolve_device(FakeTorch(cuda_available=True), "cuda") == "cuda"
    assert resolve_device(FakeTorch(cuda_available=True), "cpu") == "cpu"


def test_explicit_cuda_fails_clearly_when_unavailable() -> None:
    import pytest

    with pytest.raises(RuntimeError, match="torch.cuda.is_available"):
        resolve_device(FakeTorch(cuda_available=False), "cuda")


def test_nli_model_and_input_tensors_move_to_selected_device(monkeypatch) -> None:
    moved_model_to: list[str] = []
    moved_tensor_to: list[str] = []

    class FakeTensor:
        def to(self, device: str):
            moved_tensor_to.append(device)
            return self

    class FakeProbabilities:
        def tolist(self):
            return [[0.1, 0.2, 0.7]]

    class FakeTorchRuntime(FakeTorch):
        def inference_mode(self):
            return nullcontext()

        def softmax(self, logits, dim: int):
            return FakeProbabilities()

    class FakeTokenizer:
        def __call__(self, premises, hypotheses, **kwargs):
            return {"input_ids": FakeTensor()}

    class FakeModel:
        config = SimpleNamespace(
            id2label={
                0: "CONTRADICTION",
                1: "NEUTRAL",
                2: "ENTAILMENT",
            }
        )

        def to(self, device: str):
            moved_model_to.append(device)
            return self

        def eval(self):
            return self

        def __call__(self, **tokens):
            return SimpleNamespace(logits=object())

    fake_transformers = SimpleNamespace(
        AutoTokenizer=SimpleNamespace(
            from_pretrained=lambda *args, **kwargs: FakeTokenizer()
        ),
        AutoModelForSequenceClassification=SimpleNamespace(
            from_pretrained=lambda *args, **kwargs: FakeModel()
        ),
    )
    fake_torch = FakeTorchRuntime(cuda_available=True)
    monkeypatch.setattr(
        "sidecar.compare.entailment.import_module",
        lambda name: {"torch": fake_torch, "transformers": fake_transformers}[name],
    )

    scorer = TransformersNliScorer("fake-model", device="auto")
    scores = scorer.score_many([("requirement", "obligation")])

    assert scorer.device == "cuda"
    assert moved_model_to == ["cuda"]
    assert moved_tensor_to == ["cuda"]
    assert scores == [
        {"contradiction": 0.1, "neutral": 0.2, "entailment": 0.7}
    ]


class FixedScorer:
    def __init__(self, mode: str) -> None:
        self.mode = mode

    def score_many(
        self, pairs: list[tuple[str, str]]
    ) -> list[dict[str, float]]:
        results = []
        obligations = {
            "Il cittadino inserisce richiesta.",
            "Il sistema verifica richiesta.",
        }
        for premise, hypothesis in pairs:
            obligation = (
                hypothesis
                if hypothesis in obligations
                else premise
                if premise in obligations
                else ""
            )
            if self.mode == "partial" and "verifica" in obligation.lower():
                results.append(
                    {"entailment": 0.05, "contradiction": 0.05, "neutral": 0.9}
                )
            elif self.mode == "contradiction":
                results.append(
                    {"entailment": 0.001, "contradiction": 0.995, "neutral": 0.004}
                )
            elif self.mode == "neutral":
                results.append(
                    {"entailment": 0.05, "contradiction": 0.05, "neutral": 0.9}
                )
            else:
                results.append(
                    {"entailment": 0.92, "contradiction": 0.03, "neutral": 0.05}
                )
        return results


def setup_analysis():
    requirements = parse_requirements(
        "### RF-DEV-01 — Inserimento richiesta\n"
        "Il cittadino inserisce richiesta e il sistema registra la pratica.\n\n"
        "### RF-DEV-02 — Verifica richiesta\n"
        "Il sistema controlla la richiesta prima di registrare la pratica.\n"
    )
    retriever = HybridRetriever(
        [requirement.id for requirement in requirements],
        [requirement.document for requirement in requirements],
    )
    uc = {
        "id": "UC-EA-001",
        "name": "Inserimento pratica",
        "main_flow": [
            {"step": 1, "action": "Il cittadino inserisce richiesta."},
            {"step": 2, "action": "Il sistema verifica richiesta."},
        ],
        "alternatives": [],
        "preconditions": [],
        "postconditions": [],
        "quality_reqs": [],
    }
    return uc, requirements, retriever


def test_diagnosis_marks_all_supported_obligations_covered() -> None:
    uc, requirements, retriever = setup_analysis()

    result = analyze_use_case(
        uc, requirements, retriever, FixedScorer("covered"), threshold=0.7
    )

    assert result["status"] == "COVERED"
    assert result["summary"] == {
        "obligations": 2,
        "covered": 2,
        "missing": 0,
        "needs_review": 0,
        "confirmed_contradictions": 0,
        "potential_contradictions": 0,
    }
    assert all(row["best_evidence"] for row in result["obligations"])
    assert result["review_required"] is True


def test_diagnosis_distinguishes_partial_missing_and_contradiction() -> None:
    uc, requirements, retriever = setup_analysis()

    partial = analyze_use_case(
        uc, requirements, retriever, FixedScorer("partial"), threshold=0.7
    )
    missing = analyze_use_case(
        uc, requirements, retriever, FixedScorer("neutral"), threshold=0.7
    )
    contradiction = analyze_use_case(
        uc, requirements, retriever, FixedScorer("contradiction"), threshold=0.7
    )

    assert partial["status"] == "PARTIAL"
    assert missing["status"] == "MISSING"
    assert contradiction["status"] == "CONTRADICTION"
    assert contradiction["summary"]["confirmed_contradictions"] == 2
    assert contradiction["summary"]["potential_contradictions"] == 2
    assert all(
        obligation["status"] == "CONTRADICTION"
        for obligation in contradiction["obligations"]
    )


def test_contradiction_candidate_does_not_override_supporting_candidate() -> None:
    class MixedScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            forward = [
                {"entailment": 0.91, "contradiction": 0.03, "neutral": 0.06},
                {"entailment": 0.001, "contradiction": 0.995, "neutral": 0.004},
            ] * (len(pairs) // 4)
            return forward + forward

    uc, requirements, retriever = setup_analysis()
    result = analyze_use_case(
        uc, requirements, retriever, MixedScorer(), threshold=0.7
    )

    assert result["status"] == "NEEDS_REVIEW"
    assert all(
        obligation["supporting_evidence"] is not None
        and obligation["potential_contradiction"]
        for obligation in result["obligations"]
    )


def test_one_directional_contradiction_is_review_not_confirmed() -> None:
    class OneWayContradictionScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            midpoint = len(pairs) // 2
            return [
                {"entailment": 0.02, "contradiction": 0.93, "neutral": 0.05}
                if index < midpoint
                else {"entailment": 0.05, "contradiction": 0.05, "neutral": 0.9}
                for index in range(len(pairs))
            ]

    uc, requirements, retriever = setup_analysis()
    result = analyze_use_case(
        uc, requirements, retriever, OneWayContradictionScorer(), threshold=0.7
    )

    assert result["status"] == "NEEDS_REVIEW"
    assert result["summary"]["confirmed_contradictions"] == 0
    assert result["summary"]["potential_contradictions"] == 2


def test_forward_entailment_is_not_overruled_by_reverse_contradiction() -> None:
    class AsymmetricScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            midpoint = len(pairs) // 2
            return [
                {"entailment": 0.995, "contradiction": 0.002, "neutral": 0.003}
                if index < midpoint
                else {"entailment": 0.001, "contradiction": 0.996, "neutral": 0.003}
                for index in range(len(pairs))
            ]

    uc, requirements, retriever = setup_analysis()
    result = analyze_use_case(
        uc, requirements, retriever, AsymmetricScorer(), threshold=0.7
    )

    assert result["status"] == "COVERED"
    assert all(
        obligation["status"] == "COVERED"
        for obligation in result["obligations"]
    )


def test_entailment_below_threshold_is_missing_not_supported() -> None:
    class NearThresholdScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            midpoint = len(pairs) // 2
            return [
                (
                    {"entailment": 0.68, "contradiction": 0.27, "neutral": 0.05}
                    if index < midpoint
                    else {"entailment": 0.66, "contradiction": 0.29, "neutral": 0.05}
                )
                for index in range(len(pairs))
            ]

    uc, requirements, retriever = setup_analysis()
    result = analyze_use_case(
        uc, requirements, retriever, NearThresholdScorer(), threshold=0.7
    )

    assert result["status"] == "MISSING"
    assert all(obligation["status"] == "MISSING" for obligation in result["obligations"])


def test_uc018_like_nli_is_not_confirmed_contradiction() -> None:
    class UC018LikeScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            results = []
            midpoint = len(pairs) // 2
            for index in range(len(pairs)):
                if index < midpoint:
                    results.append(
                        {"entailment": 0.177, "contradiction": 0.777, "neutral": 0.046}
                    )
                else:
                    results.append(
                        {"entailment": 0.001, "contradiction": 0.990, "neutral": 0.009}
                    )
            return results

    uc, requirements, retriever = setup_analysis()
    result = analyze_use_case(
        uc, requirements, retriever, UC018LikeScorer(), threshold=0.7
    )

    assert result["status"] != "CONTRADICTION"
    assert all(
        obligation["status"] != "CONTRADICTION"
        for obligation in result["obligations"]
    )


def test_verify_nli_support_overrides_opposing_nli_candidate() -> None:
    class MixedSupportScorer:
        def score_many(
            self, pairs: list[tuple[str, str]]
        ) -> list[dict[str, float]]:
            results = []
            for premise, hypothesis in pairs:
                premise_lower = premise.lower()
                hypothesis_lower = hypothesis.lower()
                if "controlla" in premise_lower and "cittadino" in hypothesis_lower:
                    results.append(
                        {"entailment": 0.03, "contradiction": 0.92, "neutral": 0.05}
                    )
                elif "controlla" in hypothesis_lower and "cittadino" in premise_lower:
                    results.append(
                        {"entailment": 0.03, "contradiction": 0.92, "neutral": 0.05}
                    )
                else:
                    results.append(
                        {"entailment": 0.92, "contradiction": 0.03, "neutral": 0.05}
                    )
            return results

    uc, requirements, _ = setup_analysis()
    bm25 = StemmedBM25(
        [requirement.document for requirement in requirements]
    )

    result = verify_use_case(
        uc,
        requirements,
        bm25,
        scorer=MixedSupportScorer(),
        nli_threshold=0.7,
    )

    assert all(
        discrepancy["kind"] != "NLI_CONTRADICTION"
        for discrepancy in result["discrepancies"]
    )


def test_status_metrics_include_confusion_matrix_and_macro_f1() -> None:
    metrics = evaluate_statuses(
        [
            {"expected_status": "COVERED", "status": "COVERED"},
            {"expected_status": "PARTIAL", "status": "MISSING"},
        ]
    )

    assert metrics is not None
    assert metrics["evaluated_use_cases"] == 2
    assert metrics["accuracy"] == 0.5
    assert metrics["confusion_matrix"]["PARTIAL"]["MISSING"] == 1
    assert metrics["per_class"]["PARTIAL"]["recall"] == 0.0
    assert metrics["prediction_coverage"] == 1.0
    assert metrics["selective_accuracy"] == 0.5
    assert metrics["macro_f1"] > 0


def test_status_metrics_count_review_as_abstention() -> None:
    metrics = evaluate_statuses(
        [{"expected_status": "COVERED", "status": "NEEDS_REVIEW"}]
    )

    assert metrics is not None
    assert metrics["accuracy"] == 0.0
    assert metrics["prediction_coverage"] == 0.0
    assert metrics["selective_accuracy"] is None
    assert metrics["abstained_use_cases"] == 1


def test_hybrid_retriever_can_rank_semantic_match_without_shared_terms() -> None:
    vectors = {
        "richiesta smarrita": [1.0, 0.0],
        "nuvola blu": [0.0, 1.0],
        "query non lessicale": [0.9, 0.1],
    }

    def encoder(texts: list[str]) -> list[list[float]]:
        return [vectors[text] for text in texts]

    retriever = HybridRetriever(
        ["R1", "R2"],
        ["richiesta smarrita", "nuvola blu"],
        encoder=encoder,
        lexical_weight=0.0,
    )
    ranked = retriever.rank("query non lessicale", limit=2)

    assert ranked[0]["id"] == "R1"
    assert ranked[0]["semantic_score"] > ranked[1]["semantic_score"]


def test_compare_uc_req_finds_all_gold_requirements_on_eanci(tmp_path, capsys) -> None:
    """Il comando sperimentale di retrieval, solo lessicale, trova tutti i requisiti attesi."""
    from pathlib import Path

    from sidecar.cli import main

    eanci = Path(__file__).resolve().parents[1] / "toy-projects" / "eanci"
    report = tmp_path / "compare.json"
    assert main([
        "compare-uc-req",
        "--input", str(eanci / "healthy" / "docs" / "use_cases"),
        "--requirements", str(eanci / "healthy" / "docs" / "requirements" / "requirements.md"),
        "--truth", str(eanci / "benchmark" / "truth.json"),
        "--truth-variant", "healthy",
        "--out", str(report),
    ]) == 0
    metrics = json.loads(report.read_text(encoding="utf-8"))["metrics"]
    assert metrics["evaluated_use_cases"] == 12
    assert metrics["recall_at_k"] == 1.0 and metrics["hit_at_k"] == 1.0
