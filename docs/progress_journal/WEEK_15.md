---
title: "Progress – Week 15"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 15
word_count_rendered_whitespace: 424
period_start: "2026-12-14"
period_end: "2026-12-20"
prepared_on: "2026-12-08"
recorded_through: "2026-12-08"
status: "Draft"
entry_basis: "Advance preparation on 8 December; no activity in the scheduled Week 15 reporting period is recorded."
published_at: null
proposal_tasks: ["T07", "T08", "T09", "T16"]
research_questions: ["RQ3"]
evidence_ids: ["E15-01", "E15-02", "E15-03"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- Advance draft. Add genuinely dated Week 15 activities once the reporting period begins. -->

# Progress – Week 15

## Objectives

I prepared this entry ahead of Week 15 using the Evidence Gate and citation checks dated 8 December. The planned focus is T09 and RQ3. I want to understand which passages are passed to generation, how a malformed citation is handled and what has to be judged against the original document.

## Technical Progress

The preparation used three synthetic passages at the frozen thresholds. The gate retained one passage at exactly 0.20 lexical coverage and another at exactly 0.50 raw cosine similarity. It removed the passage just below both thresholds, even though its normalised Dense score was 1.0. Disabling the gate retained all three. The comparison used the existing pipeline with fixed synthetic retrieval outputs.

The local test suite exercised distinct query tokens, zero coverage for an empty content-token set and the rejection of an out-of-range source number or an invented quotation. A fixture with the gate disabled still blocked an invalid citation. This confirmed that the refusal and citation checks are separate parts of the pipeline. The preparation required no external model requests.

## Problems and Approaches

A quotation can appear in a real source yet address a different component or condition. Citation validation checks the source number and the presence of the quoted text. Semantic support requires comparing the claim and its units, conditions and scope with the document. I will use that distinction when explaining unsupported answers and justified refusals.

## Engineering Decisions

I will keep edition filtering, the prompt, citation validation and error handling fixed in A2. In the archived November comparison, B3 and A2 each had one unsupported answer in 80 test slots, 14 justified refusals in 16 unanswerable questions and zero false refusals in 64 answerable questions. The fixture results describe the gate's operation. The archived comparison found the same outcome rates under both configurations.

## Reflection

The gate can reduce the evidence passed forward, but stronger claims require evidence about the answers users receive. I will keep pre-gate ranking, post-gate evidence and claim-level support visible as distinct observations.

## Plan for Next Week

During Week 15 I will retain dated evidence for any further checks. For Week 16 and T10, I will focus on the integrated query flow, including follow-ups, PDF navigation and the display of refusal or interface errors.

## Evidence

| ID | Dated preparation evidence |
| --- | --- |
| E15-01 | 8 December, gate retained two of three synthetic passages. All three were retained with the gate disabled. |
| E15-02 | 8 December, seven existing cases covered coverage, refusal, citations and error handling. |
| E15-03 | November B3/A2 archive, both recorded 1/80 unsupported and 0/64 falsely refused. |
