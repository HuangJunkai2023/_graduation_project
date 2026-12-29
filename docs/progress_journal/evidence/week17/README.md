# Week 17 evidence · 28–29 December 2026

The student requested a visual example for the midterm. Codex revised the materials and ran the offline checks. The student's interpretation, personal rehearsal, hours and publication remain unconfirmed.

## E17-01 · SWJTU preparation, 28 December

Commit `0afb74f` changed [slide 4](../../../../outputs/midterm-2027-01-04/progress-edition/visual/previews/04.png) and the [spoken explanation](../../../../outputs/midterm-2027-01-04/progress-edition/visual/OCS_Midterm_Progress_EN_Script.md). The short bolt question illustrates the search methods. Slide 5 uses the distinct, recorded test-003 query and the page for TB/T 2074-2020, clause 3.4 (PDF page 6, printed page 2). The arrows illustrate similarity. They are not measured coordinates.

[Automated timings](../../../../outputs/midterm-2027-01-04/progress-edition/visual/practice_checks.json) give 52.79 seconds for slide 4 and 256.73 seconds overall using synthetic speech. Neither a personal rehearsal time nor attendance at SWJTU or the Leeds Symposium has been recorded here.

## E17-02 · Frozen experiment and local settings, 29 December

Run [check.py](check.py) from the repository root with the local archive and installed environment. No new retrieval experiment, paid API call or change to the frozen files was required.

```powershell
& project/qa_system/.venv-win/Scripts/python.exe -B -X utf8 docs/progress_journal/evidence/week17/check.py
```

- The [12 November manifest](../../../../outputs/research/closing-experiment/freeze_manifest.json) matched the local closing-v1 copy and the [first-attempt receipt](../../../../outputs/research/closing-experiment/formal_execution.json). Its canonical SHA-256 was `929f09cbd8fa1add989543488045a3fbb92fc913014b7c545ed2741120865fe6`. Dataset, development and calibration hashes matched. The 100 unique IDs split into 16/4 development and 64/16 test questions (answerable/unanswerable). The six development groups and 50 test groups shared no ID. This does not exclude paraphrases with different IDs.
- Reapplying the selection rules to the [archived trials](../../../../outputs/research/closing-experiment/selection_evidence.json) reproduced the [stored settings](../../../../outputs/research/closing-experiment/calibration.json). For 16 answerable development questions, Recall@5 and MRR@5 were both 1.00 at each Dense weight (0.25, 0.50, 0.75). The predeclared tie preference selected 0.50. Of 12 gate pairs, coverage ≥ 0.20 **or** raw cosine ≥ 0.50 gave the highest mean passage F1 (0.324696). The calculation used recorded development metrics only. The grades remain provisional under the [review protocol](../../../../outputs/research/PROTOCOL_ADJUSTMENT.md).
- The eight matching defaults were deepseek-flash, BAAI/bge-m3, chunk size 600, overlap 80, top five, weight 0.50 and thresholds 0.20 and 0.50. The system prompt hash also matched. Of the 22 tracked files in the freeze, 11 differed by byte hash on 29 December. These were `pyproject.toml` and ten files under `ocs_qa/` (`__init__.py`, `api.py`, `cli.py`, `config.py`, `documents.py`, `pipeline.py`, `research.py`, `store.py`, `study.py`, `study_run.py`). A different hash alone cannot establish a change in behaviour. This check did not re-embed documents, verify live provider identity or re-grade answers.

## E17-03 · Slide example, 29 December

The local [tokeniser](../../../../project/qa_system/ocs_qa/preprocessing.py) returned 螺栓 / 怎么 / 拧紧 for 螺栓怎么拧紧？. [BM25](../../../../project/qa_system/ocs_qa/retrieval.py) takes the query tokens. For lexical coverage, the stopword 怎么 drops out, leaving two distinct terms. The constructed phrase 螺栓缓慢施加紧固力矩 matched 螺栓 only, giving 1/2. This phrase is a controlled example, not a quotation or a new benchmark question. The [gate](../../../../project/qa_system/ocs_qa/pipeline.py) can accept that overlap without establishing that the full answer is correct.
