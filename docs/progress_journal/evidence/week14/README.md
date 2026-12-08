# 8 December checkpoint for Weeks 14 and 15

The [verification receipt](verification.json) records the current Week 14 check and advance preparation for Week 15, which starts on 14 December. The executor was Codex. The original experiment and its scoring retain their November dates.

| Area | Verified on 8 December |
| --- | --- |
| Frozen project | Verified freeze, 25 documents, 3,341 chunks and vectors, and 20 development plus 80 test questions. |
| Experiment | Five primary run files matched the archived SHA-256 values, with 80 records per configuration. |
| Edition handling | Four local TB/T 2073 scenarios exercised available, absent and conflicting years, including a year-changing follow-up. Multi-edition and A1 family retention were checked with fixtures. |
| Evidence Gate | Three synthetic signals exercised both inclusive thresholds and the below-both case. The pipeline read raw cosine, and disabling the gate retained the third case. |
| Regression and deliverables | All 109 program tests passed. Report, Viva and synthetic narration preview hashes matched the corresponding delivery receipts. |

The new verification used no external model calls. The real-corpus tests used local BM25 retrieval. The gate checks supplied fixed artificial scores to the pipeline. The archived RQ2 and RQ3 comparison counts come from the existing scored experiment. The new journals do not imply Minerva publication or Portfolio approval.

## Reproduction

From the repository root, with the existing Windows Python environment and controlled research snapshot, run the commands below. The JUnit output remains under the ignored runtime directory. The verification command prints a fresh result without overwriting the dated receipt.

```powershell
New-Item -ItemType Directory -Force -Path project/qa_system/runtime/journal-20261208 | Out-Null
& ./project/qa_system/.venv-win/Scripts/python.exe -X utf8 -m pytest project/qa_system/tests -q --junitxml=project/qa_system/runtime/journal-20261208/pytest.xml
& ./project/qa_system/.venv-win/Scripts/python.exe -X utf8 docs/progress_journal/evidence/week14/verify_checkpoint.py
```
