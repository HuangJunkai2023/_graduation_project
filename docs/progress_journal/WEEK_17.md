---
title: "Progress – Week 17"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 17
period_start: "2026-12-28"
period_end: "2027-01-03"
prepared_on: "2026-12-29"
recorded_through: "2026-12-29"
word_count_rendered_whitespace: 448
status: "Draft"
published_at: null
proposal_tasks: ["T11", "T16", "T18"]
research_questions: ["RQ1", "RQ2", "RQ3"]
evidence_ids: ["E17-01", "E17-02", "E17-03"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- Review the interpretation and write your own reflection before posting. Only the text below is the draft. -->

# Progress – Week 17

## Objectives

Last week’s check ended at the original PDF. For my five-minute midterm presentation, I wanted to explain how the system found that passage and whether the December demonstration still used the November experiment settings.

## Technical Progress

- On 28 December I asked for a worked example on slide 4. The revised diagram follows one question, “How do I tighten the bolt?” BM25 can match “bolt” directly. The clause says “apply torque” where the question says “tighten”. I can use that difference to explain why Dense search also compares meaning.
- Slide 5 shows a recorded query and its citation. I can point to clause 3.4 on PDF page 6 of TB/T 2074-2020 and show where the instruction to apply torque slowly comes from.
- On 29 December an offline check verified the frozen dataset and found 100 distinct question IDs. Of 20 development questions, 16 were answerable. Of 80 test questions, 64 were answerable. No group ID appeared in both sets.

## Problems and Approaches

Why give keyword and semantic search equal weight? In the November development trials, each semantic weight (0.25, 0.50 and 0.75) ranked a reference passage first for all 16 answerable questions. The agreed tie rule selected 0.50. This tie tells me little about which weight would work best on new questions.

## Engineering Decisions

Of the 12 threshold pairs, the highest mean passage F1 came from accepting a passage with word coverage of at least 0.20 or cosine similarity of at least 0.50.

The local search settings and system prompt matched the archive, but 11 of the 22 files in the original manifest had changed, including the answer pipeline. I will show the current interface and use the archived runs for comparisons. The answer grades still need human review.

## Reflection

While preparing the diagram, I wondered whether the program simply threw away words such as “how”. The check below changed how I would explain it. BM25 can use all three words. The Evidence Gate counts only two when measuring word overlap. In my example only “bolt” matches, yet the phrase describes the action correctly. The overlap score alone cannot tell me whether the instruction is right.

## Plan for Next Week

I will check all five sets of first attempts against the frozen questions and trace how retries affect the failure count. For the Leeds Symposium I will prepare a separate example showing why a citation still needs checking.

## Evidence

Table 1. Local check on 29 December using the slide 4 question and a short example phrase.

| Step | Observed output |
| --- | --- |
| Jieba word split | 螺栓 (bolt), 怎么 (how), 拧紧 (tighten) |
| Words counted for coverage | 螺栓 and 拧紧 |
| Example phrase 螺栓缓慢施加紧固力矩 | Only 螺栓 matched, giving 1/2 coverage |
