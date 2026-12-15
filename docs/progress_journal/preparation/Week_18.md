# Week 18 working notes — Symposium and controlled evaluation

T12, T16 and T18 · Symposium · RQ1–RQ3

First prepared on 13 December and revised on 15 December 2026. The evidence below predates Week 18. Add only work since the previous entry and replace the reflection questions with your own observations.

## Objectives

I want to explain how five configurations can be compared fairly when some questions stop before generation and others fail at citation checking.

## Technical Progress

- Check the actual Symposium notice. If the event takes place, record the date, contribution, a specific question, the response and any resulting action. Keep preparation and attendance separate.
- Match the 80 question IDs in each first-attempt file with the frozen test split. Identify any duplicates, missing rows and attempts belonging to recovery.
- Compare the configuration switches. A1 must retain the standard family. A2 must retain the prompt, citation validation and error handling.
- Record the difference between test slots, generation calls and billed requests. Use the dated usage ledger for spending.

## Problems and Approaches

A single question can have a failed first attempt and a successful recovery. Keeping only the final output would hide the failure a user experienced. Another question can finish without any generation call because the requested edition is missing.

## Engineering Decisions

Use first attempts for the primary comparison. Link each recovery to its initial record and retain both outcomes. A new idea from a discussion can become a follow-up experiment without changing the original scoring rules.

## Reflection

What did a listener ask, if the event took place? Record one question in your own words and explain whether the evidence answered it. If it has not taken place, describe the specific rehearsal or technical check that actually happened.

Evidence prompt. Keep the response to a Symposium question separate from any advice agreed in a supervision meeting. For the latter, record the action, owner and deadline in a separate meeting summary.

## Plan for Next Week

For Week 19, compare the ranks for the same questions and separate requests for available and missing editions.

## Evidence

Table 1. Archived execution on 12 November 2026. Recovery attempts are additional records.

| Configuration | First attempts | Recovery attempts |
| --- | ---: | ---: |
| B1 | 80 | 2 |
| B2 | 80 | 2 |
| B3 | 80 | 2 |
| A1 | 80 | 1 |
| A2 | 80 | 2 |
| Total | 400 | 9 |

[First attempts](../../../outputs/research/closing-experiment/formal_execution.json) · [Recovery](../../../outputs/research/closing-experiment/recovery_execution.json) · [Usage scope](../../../outputs/research/closing-experiment/resource_use.json)

[Meeting and action register](../SUPERVISION_LOG.md)
