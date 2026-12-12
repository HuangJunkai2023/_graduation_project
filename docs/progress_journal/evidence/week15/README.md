# Evidence checks prepared for Week 15

**13 December 2026 · prior evidence only.** Codex ran the local checks at revision `8afb3b4` before the planned 14–20 December reporting period. The student confirmed submission of Week 14. Its publication timestamp and posted text have not been checked. The observations below must retain their actual dates. Nothing here records a new Week 15 activity, student hours or independent assessment.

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

## What to record during the actual week

Choose an authorised example with an explicit condition. Write down the question, the exact condition, what the interface allowed, and what the source permits the reader to conclude. Record the date, who inspected it and what changed in the interpretation. Use a short paraphrase or a synthetic example in the public entry. Keep restricted pages on the authorised computer.
