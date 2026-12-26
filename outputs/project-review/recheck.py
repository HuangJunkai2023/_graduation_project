"""Offline diagnostics for the 2026-12-26 review. No writes to research records."""
from collections import Counter
from contextlib import contextmanager
from difflib import SequenceMatcher
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "project/qa_system"
DATA = APP / "runtime/research"
FREEZE = DATA / "freezes/closing-v1"
MIDTERM = ROOT / "outputs/midterm-2027-01-04"
ARMS = ("B1", "B2", "B3", "A1", "A2")
sys.path[:0] = [str(APP), str(MIDTERM / "source")]

import grading_audit
from ocs_qa.config import Settings
from ocs_qa.evaluation import retrieval_metrics
from ocs_qa.grounding import build_prompt
from ocs_qa.pipeline import Pipeline
from ocs_qa.reader import check_for_display
from ocs_qa.store import Store
from ocs_qa.study_run import summarize_scored


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class ReadOnlyStore(Store):
    def __init__(self):
        self.settings = Settings(db_path=DATA / "kb.sqlite3", **read(FREEZE / "manifest.json")["config"])

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.settings.db_path.as_uri() + "?mode=ro", uri=True)
        try:
            yield connection
        finally:
            connection.close()


def audit_primary():
    receipt = grading_audit.audit()
    saved, grades, runs = grading_audit.m.load()
    manifest = read(FREEZE / "manifest.json")
    for arm, rows in runs.items():
        for row in rows.values():
            result = row["result"]
            assert row["attempt_id"] == 1 and row["configuration"] == arm
            assert all(result[k] == v for k, v in manifest["configurations"][arm].items())
            measured = retrieval_metrics(result.get("retrieved_sources", []),
                                         row["question_snapshot"]["evidence_units"])
            assert measured == row["metrics"]
    display = {}
    for arm in ARMS:
        rows = runs[arm].values()
        display[arm] = {
            "generation_slots_with_usage": sum(bool(r["result"]["usage"]) for r in rows),
            "invalid_citation": [r["question_id"] for r in rows if r["result"]["status"] == "invalid_citation"],
        }
    with TemporaryDirectory(dir=APP / "runtime", prefix="audit-") as tmp:
        summary = summarize_scored(DATA / "results", DATA / "scoring/grades.jsonl", Path(tmp) / "results.json")
        assert summary == saved == read(DATA / "measured_results.json")
    print("Frozen records, flags, ranks and complete summary agree:", receipt["first_attempts"],
          "slots,", receipt["verified_masked_tasks"], "masked tasks")
    print("First attempts:", display)
    return grades, runs


def compare_inputs(grades, runs):
    # Reconstruct the ordered user prompt fields in the archived pipeline (lines 112-114).
    def prompt(r):
        evidence = [dict(source=s["source"], file=s["document"]["name"],
                         standard=s["document"]["standard"], year=s["document"]["year"],
                         location=s["location"], text=s["text"]) for s in r["sources"]]
        return json.dumps(dict(question=r["question"], resolved_query=r["resolved_query"],
                               evidence=evidence), ensure_ascii=False)

    for arm in ("A1", "A2"):
        paired = {}
        for key, row in runs["B3"].items():
            first, other = row["result"], runs[arm][key]["result"]
            if first["usage"] and other["usage"] and prompt(first) == prompt(other):
                paired[key] = first["answer"] == other["answer"]
        different = [key for key in paired if grades["B3", key]["correct"] != grades[arm, key]["correct"]]
        print(arm, "vs B3, same reconstructed prompts:", len(paired),
              "different answer strings:", len(paired) - sum(paired.values()),
              "different full correctness:", different)


def check_scope(runs):
    data = records(FREEZE / "questions.jsonl")
    dev, test = ([x for x in data if x["split"] == split] for split in ("dev", "test"))
    assert not {x["group_id"] for x in dev}.intersection(x["group_id"] for x in test)
    for group in (dev, test):
        print(group[0]["split"], "items:", len(group), "answerable by source:",
              Counter(x["requested_standard"] for x in group if x["answerable"]))
    labels = records(DATA / "calibration/closing-v2/passage_labels.jsonl")
    print("Calibration labels, method and relevance:",
          Counter((x["review_method"], x["relevant"]) for x in labels))
    failures = {(a, k) for a in ARMS for k, row in runs[a].items()
                if row["result"]["status"] == "invalid_citation"}
    retries = DATA / "results/recovery/attempt-02"
    recovered = [(a, r["question_id"], r["attempt_id"]) for a in ARMS
                 for r in records(retries / f"{a}.jsonl")]
    assert len(recovered) == len(failures) == 9 and {(a, k, 2) for a, k in failures} == set(recovered)
    print("Separate recovery slots:", len(recovered))
    # A time window and matching token fields cannot establish a billing identity.
    start, end = (read(path / "run_context.json")["created_at"] for path in (DATA / "results", retries))
    events = [e for e in records(DATA / "api_usage.jsonl")
              if start <= e["created_at"] < end and e["requested_model"] == "deepseek-flash"]
    rows = sorted((row for a in ARMS for row in runs[a].values() if row["result"]["usage"]),
                  key=lambda x: x["created_at"])
    log_usage = [json.dumps(e["usage"], sort_keys=True) for e in events]
    slot_usage = [json.dumps(r["result"]["usage"], sort_keys=True) for r in rows]
    common = sum(b.size for b in SequenceMatcher(None, log_usage, slot_usage, autojunk=False).get_matching_blocks())
    print("Usage entries, shared time window / first attempts / ordered matches:", len(events), len(rows), common)


def check_saved_responses(grades, runs):
    # These are rechecks of old structured claims, not new answers or a new accuracy estimate.
    stops = []
    for key, row in runs["B3"].items():
        result = row["result"]
        if result["status"] in ("answered", "partial"):
            status = check_for_display(result, result["sources"], result["resolved_query"])["status"]
            if status == "invalid_quantity":
                stops.append(key)
            if key == "test-050":
                print("B3 test-050, current display check:", status)
    print("B3 quantity stops:", len(stops), "of which originally graded correct:",
          [key for key in stops if grades["B3", key]["correct"]])
    study = ROOT / "outputs/midterm-v2/research"
    plan = read(study / "paired_plan.json")
    changes = Counter()
    for row in read(study / "paired_result.json")["rows"]:
        key, model = row["id"], row["model"]
        path = APP / "runtime/midterm-20261212/paired" / f"{key}-{model}.json"
        assert sha256(path.read_bytes()).hexdigest() == row["record_sha256"]
        raw, r = read(path), runs["B3"][key]["result"]
        prompt = build_prompt(r["question"], r["resolved_query"], r["sources"])
        assert sha256(prompt.encode()).hexdigest() == plan["prompts"][key] == raw["prompt_sha256"]
        assert raw["event"]["returned_model"] == model
        current = check_for_display(raw["response"], r["sources"], r["resolved_query"])
        changes[row["status"], current["status"]] += 1
    print("December responses checked:", sum(changes.values()),
          "status changes:", {k: n for k, n in changes.items() if k[0] != k[1]})


def probe_application():
    store = ReadOnlyStore()
    docs = store.documents()
    assert all(sha256(Path(doc["path"]).read_bytes()).hexdigest() == doc["id"] for doc in docs)
    print("Verified source bytes:", len(docs), "passages and vectors:", store.counts())
    pipeline = Pipeline(store, client=object())  # No API client or credentials.
    for label in ("TB/T 2074-2010", "TB/T 2074（2010）", "TB/T2074:2010",
                  "TB/T 2074 2010年", "ＴＢ／Ｔ ２０７４－２０１０"):
        r = pipeline.answer(label + " 的紧固力矩试验要求？", mode="bm25", generate=False)
        years = sorted({s["document"]["year"] for s in r["sources"]})
        print("Edition probe:", label, r["status"], years)
    for original, statement in [
        ("拨线范围≥600 mm。", "拨线范围<600 mm。"),
        ("试验范围是0～10 km/h。", "试验范围是3～10 km/h。"),
        ("校准电流应为10 kA。", "校准电流应为12 kA。"),
        ("试验误差在±3%以内。", "试验误差在±2%以内。"),
    ]:
        claim = dict(text=statement, citations=[dict(source=1, quote=original)])
        checked = check_for_display(dict(status="answered", claims=[claim]), [dict(source=1, text=original)])
        print("Synthetic pair:", original, statement, checked["status"])


def probe_summary_validation():
    # Exercise the standalone summarizer on independent disposable copies only.
    with TemporaryDirectory(dir=APP / "runtime", prefix="summary-probe-") as tmp:
        folder = Path(tmp)
        for arm in ARMS:
            shutil.copyfile(DATA / "results" / f"{arm}.jsonl", folder / f"{arm}.jsonl")
        target = folder / "B3.jsonl"
        rows = records(target)
        assert rows[0]["question_id"] == "test-001" and rows[0]["metrics"]["recall_at_5"] == 1
        for field, value in [("attempt_id", 2), ("configuration", "A2"),
                             ("metrics", dict(recall_at_5=0.0, mrr_at_5=0.0))]:
            changed = [dict(rows[0], **{field: value}), *rows[1:]]
            target.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in changed),
                              encoding="utf-8", newline="\n")
            try:
                summary = summarize_scored(folder, DATA / "scoring/grades.jsonl", folder / f"{field}.json")
            except ValueError as error:
                print("Temporary inconsistency rejected:", field, str(error)[:100])
            else:
                hits = summary["configurations"]["B3"]["recall_at_5"]["numerator"]
                print("Temporary inconsistency accepted:", field, "B3 hits:", hits)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    if not (FREEZE / "manifest.json").is_file():
        raise SystemExit("The authorised local study archive is required.")
    grade_map, primary = audit_primary()
    check_scope(primary)
    compare_inputs(grade_map, primary)
    check_saved_responses(grade_map, primary)
    probe_application()
    probe_summary_validation()
