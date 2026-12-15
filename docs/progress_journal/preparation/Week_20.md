# Week 20 working notes — Answer quality and ablations

T12, T13 and T16 · M5 · RQ1–RQ3

First prepared on 13 December and revised on 15 December 2026. The evidence below predates Week 20. Add only work since the previous entry and replace the reflection questions with your own observations.

## Objectives

I want to explain why a high proportion of supported claims can coexist with incomplete answers. I will also check whether the Evidence Gate changed the answers readers received.

## Technical Progress

- Reconcile the 296 distinct masked records with the 400 first attempts. Preserve the original method and reviewer identity. Record any independent review separately.
- Compare the claim, quotation and relevant object for item 050. For 051, check whether the question explicitly asked for every condition in the rubric.
- Compare B3 with A1 for edition handling and B3 with A2 for evidence screening. Check timing, failed attempts and coverage alongside accuracy.
- Check that the uncertainty calculation resamples related question groups together, using seed 3801 and 2,000 draws. Report the difference and interval in percentage points.

## Problems and Approaches

An answer can cite a true fact and leave another requested fact out. The missing fact contributes no quoted claim to the citation denominator. I will therefore check complete answers against the required facts separately.

## Engineering Decisions

Retain failures in their original denominators. Where a reader disputes a judgement, keep the original score, the new interpretation and the reason for disagreement together. Mark the review as pending if nobody has independently assessed the item.

## Reflection

Which example would change your scoring guidance? For 050, ask whether the cited device matches the question. For 051, ask whether a reader could infer every required fact from the wording. Record any disagreement without editing the original scores.

Reading prompt. Compare the unit used to assess supporting evidence in ALCE with the unit used in your report. Explain how an answer could omit a required fact while every claim it does make has a source.

## Plan for Next Week

Carry one success, one failure and one unresolved limitation into the report. Check that every figure identifies the configuration, unit and denominator.

## Evidence

Table 1. November Hybrid results. Each row measures a different outcome.

| Outcome | Observed | Unit |
| --- | ---: | --- |
| Complete answer | 57/64 | Answerable questions |
| Citation support | 140/141 | Cited claims |
| Unsupported answer | 1/80 | All questions |
| Justified refusal | 14/16 | Unanswerable questions |
| False refusal | 0/64 | Answerable questions |

[Results supplement](../../../outputs/closing/Results_Supplement_EN.md) · [Paired analysis](../../../outputs/midterm-v2/research/item_checks.json) · [Review method](../../../outputs/research/PROTOCOL_ADJUSTMENT.md)

[Gao et al., ALCE, §3.3](https://aclanthology.org/2023.emnlp-main.398.pdf) · [Es et al., RAGAs](https://aclanthology.org/2024.eacl-demo.16.pdf)
