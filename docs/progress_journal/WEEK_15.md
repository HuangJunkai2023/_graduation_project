---
title: "Progress – Week 15"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 15
word_count_rendered_whitespace: 469
period_start: "2026-12-14"
period_end: "2026-12-20"
prepared_on: "2026-12-08"
revised_on: "2026-12-15"
recorded_through: "2026-12-15"
status: "Draft"
entry_basis: "15 December local checks against earlier records and six synthetic variants. Original data and labels unchanged."
published_at: null
proposal_tasks: ["T07", "T09", "T16"]
research_questions: ["RQ3"]
evidence_ids: ["E15-06", "E15-07", "E15-08"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- Working draft for student review. Use only verified work since the last post. Check the interpretation, write the reflection in your own words and follow the course disclosure rules. -->

# Progress – Week 15

## Objectives

Would a label exactly 12 mm wide meet a requirement of “at least 12 mm”? It would. Change the wording to “more than 12 mm” and the same label fails. For RQ3, I want to understand how an unsupported statement can survive both the Evidence Gate and the final citation check.

## Technical Progress

- On 15 December, a local check kept one invented Chinese quotation fixed and varied the claim attached to it. The rule specified a minimum label width for Box A during refrigerated storage. Table 1 shows what the current interface would display.
- A separate check traced question 050 through the November test records. The two Hybrid runs retrieved the same five passages in the same order for this question. In B3, the gate keeps a passage if lexical coverage reaches 0.20 or raw cosine similarity reaches 0.50. Even the lowest cosine score was 0.604.
- Across the 16 unanswerable questions, B3 retained 28 of 50 candidate passages. With the gate disabled (A2), all 50 remained. Both configurations retained all 320 candidates for the 64 answerable questions.

## Problems and Approaches

The display checker blocked a changed number and a changed unit. It allowed the stricter wording, the switch to Box B and the omission of the storage condition. Question 050 exposed a similar risk. The answer included a limit for a different device, even though the value and unit looked familiar.

## Engineering Decisions

The thresholds stayed fixed because tuning them on a known test error would bias the comparison. When checking a numerical claim, I will record the device, the conditions and whether the limit includes equality alongside the value and unit.

## Reflection

Joren et al. ask whether the retrieved material contains enough information to answer a question. Gao et al. ask whether the citations support the statement actually made. That distinction changes how I interpret question 050. The right passage was available, yet the answer added a requirement for another device. Removing 22 passages elsewhere could never fix this case. It was the only unsupported answer in each set of 80.

## Plan for Next Week

For Week 16, I will follow a query from the interface to the cited PDF page, check which device the limit applies to, then change the requested year and observe how the system handles a missing edition.

## Evidence

Table 1. Local display check, 15 December 2026. The invented rule, translated from Chinese, requires labels on Box A to be at least 12 mm wide during refrigerated storage.

| Change to the claim | Interface |
| --- | --- |
| Original rule | Displayed |
| 12 mm to 13 mm | Blocked |
| 12 mm to 12 cm | Blocked |
| Box A to Box B | Displayed |
| Storage condition omitted | Displayed |
| At least to more than | Displayed |

This comparison draws on [Joren et al. (2025), §3.1](https://arxiv.org/pdf/2411.06037v3) and [Gao et al. (2023), §3.3](https://aclanthology.org/2023.emnlp-main.398.pdf).
