---
title: "Progress – Week 16"
course: "ELEC3801 Individual Engineering Project, 2026-27"
student: "Junkai Huang, 201804121"
supervisor: "Deqing Huang"
course_week: 16
period_start: "2026-12-21"
period_end: "2026-12-27"
prepared_on: "2026-12-23"
recorded_through: "2026-12-23"
word_count_rendered_whitespace: 399
status: "Draft"
published_at: null
proposal_tasks: ["T10", "T16"]
research_questions: ["RQ2", "RQ3"]
evidence_ids: ["E16-01"]
verification_actor: "Codex"
student_review: "Pending"
actual_student_hours: null
---

<!-- Review the interpretation and write your own reflection before posting. Only the text below is the draft. -->

# Progress – Week 16

## Objectives

Last week’s example showed how a correct quotation could still refer to the wrong device. For the integration check, I wanted to see what happens one step earlier. If a reader asks about “that standard” after discussing two documents, how does the system decide which one to search?

## Technical Progress

On 23 December, an automated browser check ran 14 steps in a fresh Streamlit session using a copy of the local database. It contained 25 documents, 3,341 text chunks and 3,341 vectors.

- The first query named TB/T 2073-2020 and GB/T 32578-2016. A follow-up asking for the minimum length prompted the reader to choose a standard. After selecting TB/T 2073-2020, the Evidence Gate retained no passages.
- Clearing the conversation and repeating the follow-up removed the earlier choices. The system asked for context again.
- The edition check presented 2010 and 2020 in both orders. Each time the interface requested clarification. Selecting the 2020 edition of TB/T 2074 resumed local retrieval.

## Problems and Approaches

A request that specified 2010 without naming the standard exposed two different reasons for stopping. The system first needed the document number. Once the reader supplied TB/T 2074, the interface reported that the requested edition was missing. A generic “no result” message would leave the reader unsure whether to rephrase the question or look for another document.

## Engineering Decisions

I would record the selected standard, the edition and the evidence decision separately. That makes it possible to distinguish a successful clarification from a successful search. The checks used local retrieval and archived responses. They made no new model calls.

## Reflection

The most useful result was the empty evidence set after a valid selection. The reader had resolved the ambiguity, but the system still had no passage it could use. When demonstrating the interface, I would show that transition alongside a successful citation so the reader can see why the answer stopped.

## Plan for Next Week

For Week 17, I will compare the demonstration settings with the November experiment manifest and trace the choice of Hybrid weight back to the development results. I will record any differences before interpreting the comparisons.

## Evidence

Table 1. PDF navigation checked on 23 December. The last two rows replay earlier responses.

| Case | File page | Outcome |
| --- | ---: | --- |
| Local instrument query | 10 | Original page opened |
| Replay 003 | 6 | Answer displayed with citation |
| Replay 041 | 10 | Answer withheld for a quantity check |
