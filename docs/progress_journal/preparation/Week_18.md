# Week 18 · 英文预备稿，待当周补实

按项目周历暂排 2027 年 1 月 4–10 日，实际以课程通知为准。T12、T16、T18，RQ1–RQ3。原提纲写于 12 月 13 日，12 月 15 日修订，12 月 29 日按现有记录准备下文。

**提交前**，替换下文两处方括号，按实际工作调整时态和个人反思。交大中期答辩暂定 1 月 4 日，和 Leeds Symposium 是两项活动。分别记录实际日期和个人参与，未举行就只写已做的准备。不要把评委提问当成导师认可。只将下方英文标题起的核实后正文填入 Minerva。

**本地依据**　[首次记录](../../../outputs/research/closing-experiment/formal_execution.json) · [恢复记录](../../../outputs/research/closing-experiment/recovery_execution.json) · [调用统计范围](../../../outputs/research/closing-experiment/resource_use.json) · [首次记录核验程序](../../../project/qa_system/ocs_qa/primary.py) · [导师会议另记](../SUPERVISION_LOG.md)

12 月 29 日备稿时核对了 11 月存档中 B3 的 test-007 和 test-059。原始文件位于 `project/qa_system/runtime/research/results/` 下的 `B3.jsonl` 和 `recovery/attempt-02/B3.jsonl`。前者两题均为 `invalid_citation`，后者依次为 `answered` 和 `invalid_citation`。当周仍需核对五组全部首次记录、恢复对应关系和实际调用。下表沿用原始存档数。

# Progress – Week 18

## Objectives

Last week I checked how the search settings were chosen. This week I want to explain what counts as one test. If a reader gets no answer and a second attempt succeeds, which outcome should I report?

## Technical Progress

- [Record the date, the first-attempt files checked against the 80 frozen question IDs and what you found about missing, duplicate or retried entries.]
- [Describe your actual SWJTU midterm preparation or presentation and one specific question or change. Record the Leeds Symposium separately, including only what took place.]
- The November comparison gives me a way to explain the five settings. B1 searches by keyword, B2 by meaning and B3 combines both. A1 keeps the standard family but relaxes the edition check. A2 removes the Evidence Gate while keeping the prompt, citation checks and error handling.

## Problems and Approaches

The archived Hybrid runs illustrate why a retry can change the story. Question 007 asked about a fatigue test. Its first answer failed citation checking. A second attempt returned an answer. Question 059 asked how many measurements to take and how to summarise them. Both attempts failed citation checking. Keeping only the latest output would hide the first failure on question 007.

## Engineering Decisions

I will count each question once per setting in the main comparison and report retries separately. I will also distinguish a test from a model call. If the requested edition is missing, the system can stop before asking the model to write anything. For costs I will check the usage records, which also cover work outside the main test.

## Reflection

The word “success” needs a clear definition in my presentation. For question 007 I can say that the retry passed the citation check. To say the answer was correct, I would also need to check the test specimen, procedure and inspection requirements against the original clause. Those are different claims and need different evidence.

## Plan for Next Week

In Week 19 I will compare the ranks of reference passages for the same questions. I will separate edition requests the library could satisfy from those it could not.

## Evidence

Table 1. Archived runs from 12 November 2026. The nine retries are additional attempts on existing questions.

| Setting | First attempts | Retries |
| --- | ---: | ---: |
| B1 · Keyword | 80 | 2 |
| B2 · Dense | 80 | 2 |
| B3 · Hybrid | 80 | 2 |
| A1 · Family only | 80 | 1 |
| A2 · Gate off | 80 | 2 |
| Total | 400 | 9 |
