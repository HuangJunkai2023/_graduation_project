# Week 15 evidence — checking the meaning of a numerical claim

## 15 December 2026 · current reporting period

Codex carried out the checks below against the project at revision `2bc5b71`. They are technical evidence for the [working entry](../../WEEK_15.md). The student's own interpretation, reading, time and publication have not been verified. The earlier preparation remains dated separately below.

### E15-06. One quotation, six claims

The current reader received the same invented Chinese quotation in all six calls. Each call had one claim, source 1 and a complete quotation. The original reads “冷藏时，甲盒的标签宽度不得小于12 mm。” The only changes were to the claim. The result comes from the display checker, without generating an answer or consulting a railway standard.

| Change | Returned status | What a reader should check |
| --- | --- | --- |
| Original | answered | The claim repeats the rule. |
| 13 instead of 12 | invalid_quantity | The value changed. |
| cm instead of mm | invalid_quantity | The unit changed. |
| Box B instead of Box A | answered | The source says nothing about Box B. |
| Remove the refrigeration condition | answered | The claim extends to unspecified storage conditions. |
| More than instead of at least | answered | Exactly 12 mm meets the original rule but fails the altered one. |

The [quantity check](../../../../project/qa_system/ocs_qa/grounding.py) extracts explicit number and unit pairs. These six examples demonstrate what the [display check](../../../../project/qa_system/ocs_qa/reader.py) accepted in this fixture. They do not estimate the frequency of failures on real questions.

### E15-07. Check against the earlier study

![Of 50 candidates on 16 unanswerable questions, B3 retained 28 and A2 retained all 50.](retained_passages.png)

Figure 1. Actual retained passages in the original Hybrid runs. The [plot script](draw_gate.py) uses the observed counts in the saved receipt. The six questions without candidates still count among the 16.

The [new receipt](scope_2026-12-15.json) records the November file identities, actual retained counts and hypothetical counts if the gate were applied to each list. The [original scores](../../../../outputs/research/closing-experiment/measured_results.json) and questions remain unchanged.

| Archive | Observed on 15 December |
| --- | --- |
| 20 development cases per arm | In both B3 and A2, 16 answerable items returned answers. One missing edition, two insufficient-evidence cases and one clarification accounted for the other four. These are statuses, not an accuracy score. |
| 80 first test attempts per arm | B3 retained 320/320 and 28/50 candidates across the two strata. A2 actually retained 320/320 and 50/50. Applying the B3 rule to A2 offline would yield 320 and 28. |
| Item 050 | The same five identifiers occurred in the same order. The lowest raw cosine was 0.603740 in B3 and 0.603485 in A2. Both minima exceed 0.50. The archived assessments identify the same unsupported addition in both arms. |
| Limit of the comparison | The two pre-gate lists differed on items 006 and 069. The display fixture used the current reader. No claim is made that the November model or validator was run again. |

For an authorised check of the original context, compare the objects and inequality wording in TB/T 2180-2018, PDF file page 8, clauses 4.10.5 and 4.10.11.2. The [item analysis](../../../../outputs/midterm-v2/research/逐题分析与复核方案.md) records the prior judgement. This review used the existing assessment, without adding a second independent label.

Run from the repository root with the original controlled research files available. The command prints JSON and leaves the dated receipt unchanged.

```powershell
& ./project/qa_system/.venv-win/Scripts/python.exe -B -X utf8 docs/progress_journal/evidence/week15/check_claim_scope.py
```

### E15-08. Two questions to take to the source page

1. Does the context contain enough information to answer? See [Joren et al., Sufficient Context, ICLR 2025, §3.1](https://arxiv.org/pdf/2411.06037v3).
2. Does the cited material support the specific statement the system made? See [Gao et al., Enabling Large Language Models to Generate Text with Citations, EMNLP 2023, §3.3 and Figure 3](https://aclanthology.org/2023.emnlp-main.398.pdf).

For 050, locating the right requirement still left open the question of whether the second device belonged in the answer. These readings inform the interpretation only. The project did not run either paper's evaluation model. The section checks were made by Codex on 15 December.

## Earlier preparation

**13 December 2026 · prior evidence only.** Codex ran the following local checks at revision `8afb3b4` before the planned 14–20 December reporting period. The student confirmed submission of Week 14. These earlier observations retain their actual dates.

## E15-04. Where citation checks stop

The fixture is an invented rule about labels. It contains no technical requirement from a railway standard. The only source says “仅在室内存放时，样品标签应使用蓝色。” The scope judgement below follows directly from that sentence.

| Case | Input change | Display result | Meaning |
| --- | --- | --- | --- |
| Control | Keep the indoor condition and exact quotation | answered | Claim stays within the stated scope. |
| Unknown source | Cite source 2 when only source 1 exists | invalid_citation | The reference cannot resolve. |
| Altered quotation | Replace blue with purple in the quotation | invalid_citation | The quotation does not occur in the source. |
| Missing condition | Keep the exact quotation and say all sample labels should be blue | answered | The claim is broader than the source. The checker did not detect that omission. |

The content tokens in “温度 温度 压力 湿度” number three after deduplication. “温度 湿度” matches two. “TB/T 2074-2020” alone leaves no content tokens. The measured coverage values were 2/3 and 0. The [8 December fixture](../week14/README.md) separately checks the two inclusive thresholds.

## E15-05. Why the thresholds stay fixed

The [development selection record](../../../../outputs/research/closing-experiment/selection_evidence.json) contains twelve combinations. This slice holds lexical coverage at 0.20. The metric is mean passage F1 on development data.

| Minimum raw cosine | 0.20 | 0.30 | 0.40 | 0.50 |
| --- | ---: | ---: | ---: | ---: |
| Mean passage F1 | 0.3147 | 0.3147 | 0.3187 | 0.3247 |

The [frozen calibration](../../../../outputs/research/closing-experiment/calibration.json) selected 0.20 and 0.50. The [13 December replay](../../../../outputs/midterm-v2/research/逐题分析与复核方案.md) applies these thresholds to each archived candidate list. B3 and A2 differ in initial ordering for 006 and 069. The replay isolates passage selection within each list. It cannot establish how newly generated answers would differ.

The [first attempts](../../../../outputs/research/closing-experiment/measured_results.json) give the answer outcomes used in the draft. The scoring method is documented in the [protocol adjustment](../../../../outputs/research/PROTOCOL_ADJUSTMENT.md). Independent human agreement remains unmeasured.

## Reproduction

The local suite passed 129 tests. The [saved check](checked_2026-12-13.json) contains counts and synthetic statuses. The [verification script](verify_preparation.py) reads aggregate files and invokes local functions. It makes no inference requests. Keep any later test output separate.

```powershell
$python = 'project/qa_system/.venv-win/Scripts/python.exe'
$receipt = Join-Path $env:TEMP ("ocs-journal-" + [guid]::NewGuid() + ".xml")
& $python -X utf8 -m pytest project/qa_system/tests -q "--junitxml=$receipt"
if ($LASTEXITCODE -ne 0) { throw 'Regression checks failed' }
& $python -X utf8 docs/progress_journal/evidence/week15/verify_preparation.py $receipt
```

## Optional student follow-up

Choose an authorised example with an explicit condition. Write down the question, the exact condition, what the interface allowed, and what the source permits the reader to conclude. Record the date, who inspected it and what changed in the interpretation. Use a short paraphrase or a synthetic example in the public entry. Keep restricted pages on the authorised computer.
