# Week 16 working notes — System integration

T07, T10 and T16 · M3 · RQ1–RQ3

First prepared on 13 December and revised on 15 December 2026. The evidence below predates Week 16. Add only work since the previous entry and replace the reflection questions with your own observations.

## Objectives

I want to follow one question from the search box to the original page. A user should be able to see which standard the system selected, which passage it used and why an answer was withheld.

## Technical Progress

- Run the application from a fresh session. Record the build, retrieval method and whether the example uses local search, an archived response or a live request.
- Ask about a known edition, then request a different year without repeating the standard number. Clear the session and try the follow-up again.
- Open the cited page and compare the object, units and condition with the displayed claim. Check whether the export preserves the source reference.
- Check the question split and note any unresolved source reviews before handing the benchmark to Week 17.

## Problems and Approaches

A page can appear as a search candidate even if the final answer has no valid citation. In the December example, the text layer misread a plus-or-minus sign. Compare the extracted text with the page image before attributing the failure to generation.

## Engineering Decisions

Keep the turn that resolves a reference, the selected edition and the final system status together. If a service times out, record an interface failure. Counting it as a justified refusal would reward an unavailable service.

## Reflection

Carry the Week 15 boundary example into the interface. If a result shows the right page but a different device, which part of the display would alert the reader? Compare the page view and exported record for one example.

Reading prompt. In the railway case study, inspect the source information a reader can use. Which detail would have helped identify the wrong device in question 050? Record your answer only after checking the paper.

## Plan for Next Week

For T11, compare the interface settings with the archived experimental settings. Record any differences before deciding whether a new snapshot is needed.

## Evidence

Table 1. Local browser checks from 12 December. The final two rows used archived responses. Add the new date and outcome in the last column.

| Check | Earlier observation | Week 16 observation |
| --- | --- | --- |
| Missing edition | Explicit missing-edition message | |
| Follow-up after choosing a family | Insufficient evidence | |
| Item 003 | File page 6, cited | |
| Item 041 | File page 10, candidate only | |

[Browser checks](../../../outputs/midterm-v2/validation/software.json) · [Local demonstration guide](../../../outputs/midterm-v2/training/现场演示.md) · [Review sample](../../../outputs/midterm-v2/research/sample_design.json)

[Russo et al., railway engineering case study, §§2.4–2.5](https://arxiv.org/pdf/2607.01244v2)
