---
title: "Progress – Week 15"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 15
word_count_rendered_whitespace: 437
period_start: "2026-12-14"
period_end: "2026-12-20"
prepared_on: "2026-12-08"
revised_on: "2026-12-13"
recorded_through: "2026-12-13"
status: "Draft"
entry_basis: "Advance working notes. Only prior evidence is available. No Week 15 activity has been recorded."
published_at: null
proposal_tasks: ["T07", "T08", "T09", "T16"]
research_questions: ["RQ3"]
evidence_ids: ["E15-01", "E15-02", "E15-03", "E14-09", "E15-04", "E15-05"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- Keep the actual dates. Check the Week 14 submission boundary and replace preparation with the student's dated Week 15 work and personal reflection before posting. -->

# Progress – Week 15

## Objectives

Last week's edition checks raised a further question. Even if the system finds the right edition, can a reader tell whether a quotation supports the whole answer? For RQ3, I want to separate two decisions. The Evidence Gate selects passages before generation. The citation checker then tests the references in the answer.

## Technical Progress

The following observations come from preparation on 8 and 13 December, before the Week 15 reporting period.

- A repeated query term counted once. A passage containing two of three distinct terms scored 2/3. A query containing only the standard identifier had no content terms and scored zero.
- A passage qualified at exactly 0.20 lexical coverage or 0.50 raw cosine similarity. One passage below both thresholds failed even though its normalised retrieval score was 1.0.
- A synthetic rule required blue labels for samples stored indoors. The checker rejected a reference to a missing source and an altered quotation. It accepted a genuine quotation attached to a claim that omitted the indoor condition.

## Problems and Approaches

The last example is the most revealing. Someone storing a sample outdoors could follow the answer even though the quoted rule says nothing about outdoor storage. To examine this risk, I will compare the subject and conditions of each claim with the original passage and record any disagreement separately from the software decision.

## Engineering Decisions

I will keep the development thresholds fixed. In the November experiment, B3 used the gate and A2 bypassed it. Both retained edition filtering, the generation prompt and citation checks. Each recorded one unsupported answer in 80 questions, 14 justified refusals in 16 unanswerable cases and no false refusals in 64 answerable cases.

## Reflection

The table explains why counting discarded passages can be misleading. All 22 removals came from unanswerable questions. Every candidate for the 64 answerable questions survived, including all five for the answer that confused two devices. Raising the threshold after seeing this error would compromise the comparison. A more useful check is to identify exactly which condition the reader needs.

## Plan for Next Week

For Week 16, I will trace a follow-up question through the interface, check which edition it inherits and open the cited PDF page. I will record where the system stops if that edition is missing.

## Evidence

Table 1. Replay on 13 December of the November rankings. Each row counts passage occurrences per configuration. The two saved rankings gave the same totals.

| Question group | Before gate | Retained | Removed |
| --- | ---: | ---: | ---: |
| 64 answerable | 320 | 320 | 0 |
| 16 unanswerable | 50 | 28 | 22 |

Six unanswerable questions had no candidates before the gate. The replay made no new model requests.
