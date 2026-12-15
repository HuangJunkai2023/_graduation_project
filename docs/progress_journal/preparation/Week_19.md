# Week 19 working notes — Retrieval and edition evaluation

T12 and T16 · RQ1 and RQ2

First prepared on 13 December and revised on 15 December 2026. The evidence below predates Week 19. Add only work since the previous entry and replace the reflection questions with your own observations.

## Objectives

I want to understand which questions changed when I changed the retrieval method. A second question concerns edition filtering. What can a zero wrong-edition count tell me when the collection holds one year per family?

## Technical Progress

- Use the ranking before the Evidence Gate. For each answerable question, check the first matching rank and record a miss as zero for both recall and reciprocal rank.
- Pair the Hybrid results with BM25 and Dense by question. Inspect a gain and a loss. Check whether another passage can support the same fact.
- For B3 and A1, count answered requests within the available and missing groups. Keep ambiguous requests outside the 68 explicitly dated cases.
- Inspect one changed clause and one stable clause in the separate two-edition study. Record what the search returned first.

## Problems and Approaches

In item 008 the designated passage was absent from the Hybrid top five, yet two other locations supported the required facts. I will trace the alternative evidence and record how the reference location affected the score.

## Engineering Decisions

Preserve the original reference labels. Keep the small two-edition exercise separate because it used selected passages and measured the first retrieved clause. It did not evaluate generated answers.

## Reflection

BM25 found one more reference passage than Hybrid, yet Hybrid had a slightly higher mean reciprocal rank. Pick a paired ranking that helps explain this. Which ranking would you prefer if you usually opened only the first result?

Reading prompt. Compare the retrieval tasks in BEIR with the five source documents behind the answerable test items. For edition handling, identify one type of version question that a simple year filter cannot answer.

## Plan for Next Week

Trace the retrieval examples through to the answers. For each disputed case, record the required facts, citation support and grading decision.

## Evidence

Table 1. November primary rankings on 64 answerable questions, before filtering by evidence sufficiency.

| Method | Top-five hits | MRR@5 |
| --- | ---: | ---: |
| BM25 | 62 | 0.8846 |
| Dense | 49 | 0.6503 |
| Hybrid | 61 | 0.8893 |

The November comparison recorded 0/68 wrong editions in both arms. In the separate December check with identifiers present, the first passage matched the requested edition and clause on 13/16 searches without the year filter and 16/16 with it.

[Rankings and denominators](../../../outputs/research/closing-experiment/measured_results.json) · [Alternative evidence](../../../outputs/midterm-v2/research/逐题分析与复核方案.md) · [Two-edition study](../../../outputs/midterm-v2/research/双版本条款验证.md)

[Thakur et al., BEIR](https://arxiv.org/pdf/2104.08663v4) · [Stuhlmann et al., VersionRAG](https://arxiv.org/pdf/2510.08109v2)
