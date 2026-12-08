---
title: "Progress – Week 14"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 14
word_count_rendered_whitespace: 420
period_start: "2026-12-07"
period_end: "2026-12-13"
prepared_on: "2026-12-08"
recorded_through: "2026-12-08"
status: "Draft"
published_at: null
proposal_tasks: ["T07", "T08", "T09", "T16"]
research_questions: ["RQ2"]
evidence_ids: ["E14-01", "E14-02", "E14-03"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- The 8 December checks are current-week work. The frozen experiment and results remain dated 12 November. -->

# Progress – Week 14

## Objectives

My focus for Week 14 is edition handling under T08 and RQ2. I want the system to respond predictably when a requested edition is available, absent or ambiguous. This entry records the 8 December checks against the already frozen system and relates them to the existing benchmark.

## Technical Progress

A read-only BM25 check used the admitted corpus and four queries about the TB/T 2073 family. The available 2020 edition returned two passages, both from the requested family and year. Directly requesting 2010 returned a missing-edition status and no passages. Conflicting year cues prompted clarification. A follow-up asking for the 2010 edition inherited the standard family and returned the missing-edition status.

The current regression suite passed all 109 tests. The relevant fixtures also exercised deduplication, two-edition clarification and the A1 ablation. With A1, a synthetic request for an absent year still retrieved within the requested family. The fixture deliberately included another family with similar wording, so it could detect a family-filter regression. These checks required no external model requests.

## Problems and Approaches

The admitted corpus contains 25 documents, with no family represented by two dated editions. I can therefore check the available and missing cases on real documents and the two-edition branch with fixtures. Evidence from the fixture establishes expected software behaviour. A comparison between competing formal editions would require verified source files for both editions.

## Engineering Decisions

I will keep family matching active in all configurations and treat year and edition-ambiguity handling as the A1 intervention. The November results record zero wrong-edition answers among 68 eligible requests in both B3 and A1. I will report the observed tie with its corpus constraint and keep the frozen configurations and primary output files intact.

## Reflection

An answer that names the requested year is only useful if its source carries the same edition identity. A clear missing-edition message also helps the reader understand what the collection can support. I will show source metadata alongside the response when explaining the difference.

## Plan for Next Week

For T09, I will examine which passages reach the Evidence Gate thresholds and which claims survive citation checking. I will keep functional fixture observations separate from the formal RQ3 result.

## Evidence

| ID | Dated observation |
| --- | --- |
| E14-01 | 8 December, four local BM25 cases covered availability, missing edition, conflicting cues and a year-changing follow-up. |
| E14-02 | 8 December, 109 local tests passed, including the A1 family-filter fixture. |
| E14-03 | 8 December fingerprint check, 400 primary slots matched the frozen record. The November RQ2 comparison was 0/68 for B3 and A1. |
