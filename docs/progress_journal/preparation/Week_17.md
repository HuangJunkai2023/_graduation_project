# Week 17 working notes — Benchmark and configuration freeze

T11, T16 and T18 · M4 · RQ1–RQ3

First prepared on 13 December and revised on 15 December 2026. The evidence below predates Week 17. Add only work since the previous entry and replace the reflection questions with your own observations.

## Objectives

I want another reader to be able to identify the exact data and settings behind each result. The main check is whether the choice of weight and thresholds can be justified without consulting the test answers.

## Technical Progress

- Inspect the 100 question identifiers and group assignments. Count 16 answerable and four unanswerable development items, then 64 and 16 in the test split. Check for shared facts and conversations across the split.
- Reconstruct the development choice from the three weights and twelve threshold pairs. Keep the original tie rule visible.
- Compare the corpus, vectors, prompt, model, tokeniser, code and review method with the November manifest. Record each difference from the demonstration system.
- Prepare one Symposium slide showing how an apparently valid reference can still omit an important condition.

## Problems and Approaches

All three development weights produced identical retrieval scores. A tie is weak evidence for the superiority of any particular weight. Looking at the test ranking to break the tie would also make the final comparison less informative.

## Engineering Decisions

Use the original tie preference of 0.50 when explaining the archived choice. Preserve the November snapshot. If a change affects the evaluation, give it a separate identity and document which comparisons remain valid.

## Reflection

Pick two weight settings with the same top result. Which lower-ranked passage changes? Explain why that observation matters for the text that reaches the model, even when the retrieval metrics tie.

Reading prompt. Compare the fusion formula with the project's min–max scaling. Which step would another researcher have to reproduce for the same weight to have the same meaning?

## Plan for Next Week

For T12, reconcile the five first-attempt files against the snapshot. Keep Symposium discussion separate from changes to the evaluation protocol.

## Evidence

Table 1. Original November development results on the 16 answerable items. Scores are proportions.

| Dense weight | Recall@5 | MRR@5 |
| ---: | ---: | ---: |
| 0.25 | 1.00 | 1.00 |
| 0.50 | 1.00 | 1.00 |
| 0.75 | 1.00 | 1.00 |

[Development trials](../../../outputs/research/closing-experiment/selection_evidence.json) · [Freeze manifest](../../../outputs/research/closing-experiment/freeze_manifest.json) · [Review method](../../../outputs/research/PROTOCOL_ADJUSTMENT.md)

[Bruch et al., An Analysis of Fusion Functions for Hybrid Retrieval](https://arxiv.org/pdf/2210.11934v1)
