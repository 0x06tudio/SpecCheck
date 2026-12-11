# Analysis of NLI False Positives in SpecCheck

## Overview

The SpecCheck project implements Natural Language Inference (NLI) to determine if requirements entail or contradict use case obligations. The false positive issue occurs when the system incorrectly identifies a requirement as supporting an obligation when it actually doesn't.

## Key Components

1. **TransformersNliScorer** in `speccheck/compare/entailment.py` - Implements the core NLI scoring using HuggingFace transformers
2. **verify.py** - Uses the NLI scorer for verification and decision making
3. **analyze_use_case** function - Makes decisions based on NLI scores

## Problem Analysis

Looking at the code in `verify.py`, specifically lines 793-804, I can see how NLI decisions are made:

```python
if (
    f_scores["entailment"] >= nli_threshold
    and f_scores["entailment"] > f_scores["contradiction"]
):
    # This is considered entailment support
```

The key issues that could lead to false positives:

1. **Threshold Setting**: The threshold of 0.7 (line 704 in cli.py) might be too low for some models
2. **Model Selection**: Different NLI models may have different characteristics
3. **Bidirectional Scoring**: The system checks both forward and reverse directions but only counts as contradiction if both are contradictory
4. **Score Interpretation**: The system considers a high neutral score as insufficient evidence rather than contradiction

## Potential Sources of False Positives

1. **Low Threshold**: With a threshold of 0.7, scores like 0.71 might be considered entailment when they're actually uncertain
2. **Model Bias**: Some NLI models may have biases toward one class
3. **Semantic Similarity vs Entailment**: High similarity doesn't always mean logical entailment
4. **Context Neglect**: The system might not fully consider the full context of both premise and hypothesis

## Specific Code Issues

In `verify.py` lines 793-804, there's logic for handling NLI scores:
```python
if (
    f_scores["entailment"] >= nli_threshold
    and f_scores["entailment"] > f_scores["contradiction"]
):
    # Mark as supporting entailment
```

This can lead to false positives when:
- The entailment score is just slightly above threshold (0.71 vs 0.69)
- The contradiction score is also high (0.65 vs 0.68) but still below threshold
- The model returns scores that don't reflect true logical relationships

## Recommendation for Investigation

To find concrete false positive examples, we should look at:
1. Test cases that show NLI scores near the threshold
2. Specific test datasets with known ground truth 
3. Logs from actual runs where results seem suspicious
4. The benchmark files in the dataset to see what's expected vs what's returned

The key issue is likely that the system considers a score like 0.71 as "entailment" support when it should be treated as uncertain evidence, particularly when contradiction scores are close or when the model is unsure.