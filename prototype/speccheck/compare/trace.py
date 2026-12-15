"""Analisi della copertura dei singoli obblighi di un caso d'uso."""

from __future__ import annotations

from collections.abc import Sequence

from ..ingest.requirements_markdown import Requirement
from ..retrieve.hybrid import HybridRetriever
from .entailment import EntailmentScorer

STATUSES = ("COVERED", "PARTIAL", "CONTRADICTION", "MISSING")
REVIEW_STATUS = "NEEDS_REVIEW"
PREDICTION_STATUSES = (*STATUSES, REVIEW_STATUS)
NLI_MARGIN = 0.05
NLI_CONTRADICTION_THRESHOLD = 0.95
NLI_CONTRADICTION_ENTAILMENT_LIMIT = 0.05
NLI_CONTRADICTION_NEUTRAL_LIMIT = 0.10
NLI_CONTRADICTION_MARGIN = 0.85


def use_case_obligations(uc: dict) -> list[dict[str, str]]:
    """Estrae obblighi verificabili mantenendo il riferimento all'origine."""
    obligations: list[dict[str, str]] = []
    for step in uc["main_flow"]:
        obligations.append(
            {"source": f"S{step['step']:02d}", "kind": "step", "text": step["action"]}
        )
    for alternative in uc["alternatives"]:
        obligations.append(
            {
                "source": alternative["id"],
                "kind": "alternative",
                "text": alternative["condition"],
            }
        )
    for index, precondition in enumerate(uc["preconditions"], start=1):
        obligations.append(
            {
                "source": f"PRE{index:02d}",
                "kind": "precondition",
                "text": precondition,
            }
        )
    for index, postcondition in enumerate(uc["postconditions"], start=1):
        obligations.append(
            {
                "source": f"POST{index:02d}",
                "kind": "postcondition",
                "text": postcondition,
            }
        )
    for quality in uc["quality_reqs"]:
        obligations.append(
            {
                "source": quality["id"],
                "kind": "quality",
                "text": quality["constraint"],
            }
        )
    return obligations


def _candidate_outcome(
    forward: dict[str, float],
    reverse: dict[str, float],
    threshold: float,
) -> tuple[str, str]:
    forward_contradiction = forward["contradiction"]
    reverse_contradiction = reverse["contradiction"]
    if (
        forward["entailment"] >= threshold
        and forward["entailment"] > forward_contradiction
        and forward["entailment"] > forward["neutral"]
        and forward["entailment"] - max(forward_contradiction, forward["neutral"]) >= NLI_MARGIN
    ):
        return "SUPPORT_CANDIDATE", "entailment"
    if (
        forward_contradiction >= NLI_CONTRADICTION_THRESHOLD
        and reverse_contradiction >= NLI_CONTRADICTION_THRESHOLD
        and forward_contradiction > forward["entailment"]
        and reverse_contradiction > reverse["entailment"]
        and forward_contradiction > forward["neutral"]
        and reverse_contradiction > reverse["neutral"]
        and forward["entailment"] <= NLI_CONTRADICTION_ENTAILMENT_LIMIT
        and reverse["entailment"] <= NLI_CONTRADICTION_ENTAILMENT_LIMIT
        and forward["neutral"] <= NLI_CONTRADICTION_NEUTRAL_LIMIT
        and reverse["neutral"] <= NLI_CONTRADICTION_NEUTRAL_LIMIT
        and forward_contradiction - max(forward["entailment"], forward["neutral"]) >= NLI_CONTRADICTION_MARGIN
        and reverse_contradiction - max(reverse["entailment"], reverse["neutral"]) >= NLI_CONTRADICTION_MARGIN
    ):
        return "CONTRADICTION_CANDIDATE", "contradiction"
    if forward_contradiction >= threshold or reverse_contradiction >= threshold:
        return "DIRECTIONAL_CONFLICT_CANDIDATE", "directional_conflict"
    return "NEUTRAL", "neutral"


def analyze_use_case(
    uc: dict,
    requirements: list[Requirement],
    retriever: HybridRetriever,
    scorer: EntailmentScorer,
    candidate_k: int = 5,
    threshold: float = 0.7,
    scoped_requirement_ids: set[str] | None = None,
) -> dict:
    if candidate_k < 1:
        raise ValueError("candidate_k deve essere almeno 1")
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold deve essere compreso tra 0 e 1")
    if not requirements:
        raise ValueError("Il corpus dei requisiti non può essere vuoto")

    requirement_by_id = {requirement.id: requirement for requirement in requirements}
    obligations = use_case_obligations(uc)
    work: list[tuple[dict[str, str], list[dict[str, float | str]]]] = []
    nli_pairs: list[tuple[str, str]] = []

    for obligation in obligations:
        ranked = retriever.rank(obligation["text"], candidate_k)
        if scoped_requirement_ids is not None:
            ranked = [
                candidate
                for candidate in ranked
                if str(candidate["id"]) in scoped_requirement_ids
            ]
        elif retriever.encoder is None:
            ranked = [
                candidate
                for candidate in ranked
                if float(candidate["bm25_score"]) > 0
            ]
        work.append((obligation, ranked))
        for candidate in ranked:
            requirement = requirement_by_id[str(candidate["id"])]
            nli_pairs.append((requirement.text, obligation["text"]))

    pair_count = len(nli_pairs)
    bidirectional_scores = scorer.score_many(
        nli_pairs
        + [(hypothesis, premise) for premise, hypothesis in nli_pairs]
    )
    if len(bidirectional_scores) != pair_count * 2:
        raise ValueError("Lo scorer NLI deve restituire un risultato per ogni coppia")

    score_index = 0
    obligation_rows = []
    for obligation, ranked in work:
        candidates = []
        for candidate in ranked:
            forward_scores = bidirectional_scores[score_index]
            reverse_scores = bidirectional_scores[pair_count + score_index]
            score_index += 1
            expected_labels = {"entailment", "contradiction", "neutral"}
            if (
                set(forward_scores) != expected_labels
                or set(reverse_scores) != expected_labels
            ):
                raise ValueError(
                    "Lo scorer NLI deve fornire entailment, contradiction e neutral"
                )
            outcome, evidence_type = _candidate_outcome(
                forward_scores, reverse_scores, threshold
            )
            requirement_id = str(candidate["id"])
            candidates.append(
                {
                    "requirement_id": requirement_id,
                    "requirement_title": requirement_by_id[requirement_id].title,
                    "retrieval_score": round(float(candidate["score"]), 6),
                    "nli": {
                        key: round(float(value), 6)
                        for key, value in forward_scores.items()
                    },
                    "reverse_nli": {
                        key: round(float(value), 6)
                        for key, value in reverse_scores.items()
                    },
                    "outcome": outcome,
                    "evidence_type": evidence_type,
                    "requirement_text": requirement_by_id[requirement_id].text,
                }
            )

        supported = [
            item for item in candidates if item["outcome"] == "SUPPORT_CANDIDATE"
        ]
        contradicted = [
            item
            for item in candidates
            if item["outcome"] == "CONTRADICTION_CANDIDATE"
        ]
        directional_conflicts = [
            item
            for item in candidates
            if item["outcome"] == "DIRECTIONAL_CONFLICT_CANDIDATE"
        ]
        if contradicted and supported:
            status = REVIEW_STATUS
            evidence = max(
                contradicted, key=lambda item: item["nli"]["contradiction"]
            )
            supporting_evidence = max(
                supported, key=lambda item: item["nli"]["entailment"]
            )
        elif contradicted:
            status = "CONTRADICTION"
            evidence = max(
                contradicted, key=lambda item: item["nli"]["contradiction"]
            )
            supporting_evidence = None
        elif directional_conflicts and not (
            supported
            and max(item["retrieval_score"] for item in supported) >= 0.7
            and max(item["retrieval_score"] for item in directional_conflicts) < 0.5
        ):
            status = REVIEW_STATUS
            evidence = max(
                directional_conflicts,
                key=lambda item: max(
                    item["nli"]["contradiction"],
                    item["reverse_nli"]["contradiction"],
                ),
            )
            supporting_evidence = (
                max(supported, key=lambda item: item["nli"]["entailment"])
                if supported
                else None
            )
        elif supported:
            status = "COVERED"
            evidence = max(supported, key=lambda item: item["nli"]["entailment"])
            supporting_evidence = evidence
        else:
            status = "MISSING"
            evidence = None
            supporting_evidence = None
        obligation_rows.append(
            {
                **obligation,
                "status": status,
                "best_evidence": evidence,
                "supporting_evidence": supporting_evidence,
                "potential_contradiction": bool(
                    contradicted or directional_conflicts
                ),
                "candidates": candidates,
            }
        )

    statuses = [row["status"] for row in obligation_rows]
    covered = statuses.count("COVERED")
    review_count = statuses.count(REVIEW_STATUS)
    contradictions = statuses.count("CONTRADICTION")
    if contradictions and review_count:
        overall = REVIEW_STATUS
    elif contradictions:
        overall = "CONTRADICTION"
    elif review_count:
        overall = REVIEW_STATUS
    elif covered == len(statuses) and statuses:
        overall = "COVERED"
    elif covered:
        overall = "PARTIAL"
    else:
        overall = "MISSING"
    return {
        "uc_id": uc["id"],
        "uc_name": uc["name"],
        "status": overall,
        "review_required": True,
        "summary": {
            "obligations": len(statuses),
            "covered": covered,
            "missing": statuses.count("MISSING"),
            "needs_review": review_count,
            "confirmed_contradictions": contradictions,
            "potential_contradictions": sum(
                row["potential_contradiction"] for row in obligation_rows
            ),
        },
        "obligations": obligation_rows,
    }


def evaluate_statuses(rows: Sequence[dict]) -> dict | None:
    evaluated = [
        row for row in rows if row.get("expected_status") in STATUSES
    ]
    if not evaluated:
        return None

    confusion = {
        actual: {predicted: 0 for predicted in PREDICTION_STATUSES}
        for actual in STATUSES
    }
    for row in evaluated:
        confusion[row["expected_status"]][row["status"]] += 1

    per_class: dict[str, dict[str, float | int]] = {}
    f1_values = []
    for label in STATUSES:
        true_positive = confusion[label][label]
        false_positive = sum(
            confusion[actual][label] for actual in STATUSES if actual != label
        )
        false_negative = sum(
            confusion[label][predicted]
            for predicted in PREDICTION_STATUSES
            if predicted != label
        )
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {
            "support": sum(confusion[label].values()),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
        f1_values.append(f1)

    correct = sum(confusion[label][label] for label in STATUSES)
    abstained = sum(
        confusion[actual][REVIEW_STATUS] for actual in STATUSES
    )
    decided = len(evaluated) - abstained
    return {
        "evaluated_use_cases": len(evaluated),
        "accuracy": round(correct / len(evaluated), 4),
        "macro_f1": round(sum(f1_values) / len(f1_values), 4),
        "prediction_coverage": round(decided / len(evaluated), 4),
        "selective_accuracy": round(correct / decided, 4) if decided else None,
        "abstained_use_cases": abstained,
        "per_class": per_class,
        "confusion_matrix": confusion,
    }
