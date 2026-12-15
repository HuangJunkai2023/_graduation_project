"""Week 15. Local diagnostic only. Prints anonymised findings without changing the study."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
QA = ROOT / "project/qa_system"
EXP = ROOT / "outputs/research/closing-experiment"
RUN = QA / "runtime/research"
sys.path.insert(0, str(QA))
from ocs_qa.reader import check_for_display


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def display_checks():
    # Fictional labels, no railway values. Hold the citation and source text constant.
    rule = "冷藏时，甲盒的标签宽度不得小于12 mm。"
    changes = [
        ("original", rule, "answered"),
        ("number", rule.replace("12", "13"), "invalid_quantity"),
        ("unit", rule.replace("mm", "cm"), "invalid_quantity"),
        ("object", rule.replace("甲盒", "乙盒"), "answered"),
        ("condition", rule.replace("冷藏时，", ""), "answered"),
        ("boundary", rule.replace("不得小于", "应大于"), "answered"),
    ]
    checks = []
    for change, text, expected in changes:
        claim = {"text": text, "citations": [{"source": 1, "quote": rule}]}
        shown = check_for_display({"status": "answered", "claims": [claim]},
                                  [{"source": 1, "text": rule}])
        assert shown["status"] == expected, (change, shown["status"])
        assert bool(shown["claims"]) == (expected == "answered")
        checks.append({"variant": change, "claim": text, "status": shown["status"]})
    assert len({c["claim"] for c in checks}) == 6
    return {"quote": rule, "trials": checks}


def records(path, arm, split, count):
    rows = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]
    assert len(rows) == count == len({r["question_id"] for r in rows})
    assert all(r["configuration"] == arm and r["split"] == split and
               r["attempt_id"] == 1 for r in rows)
    return rows


def audit():
    study = read(EXP / "measured_results.json")
    manifest = read(EXP / "freeze_manifest.json")
    dev = read(EXP / "development_execution.json")
    assert manifest["config"]["min_cosine"] == 0.50
    assert manifest["config"]["min_coverage"] == 0.20
    results = {}
    ranks = {}
    for arm in ("B3", "A2"):
        path = RUN / "results" / (arm + ".jsonl")
        assert digest(path) == study["run_files_sha256"][path.name]
        rows = records(path, arm, "test", 80)
        assert all(r["freeze_sha256"] == study["freeze_sha256"] for r in rows)
        totals = {}
        ranks[arm] = {}
        for answerable, group in [(True, "answerable"), (False, "unanswerable")]:
            counts = Counter()
            for r in rows:
                if r["answerable"] != answerable:
                    continue
                out = r["result"]
                assert out["evidence_check"] == (arm == "B3")
                candidates = out.get("retrieved_sources", [])
                ranks[arm][r["question_id"]] = [s["id"] for s in candidates]
                kept = [s for s in candidates if s["lexical_coverage"] >= 0.20 or
                        (s["vector_score"] is not None and s["vector_score"] >= 0.50)]
                displayed = out.get("sources", [])
                assert [s["id"] for s in displayed] == [
                    s["id"] for s in (kept if arm == "B3" else candidates)]
                counts.update(questions=1, candidates=len(candidates),
                              actually_retained=len(displayed), qualify_if_filtered=len(kept))
            totals[group] = dict(counts)
        item = next(r for r in rows if r["question_id"] == "test-050")["result"]
        scores = [s["vector_score"] for s in item["retrieved_sources"]]
        assert len(scores) == 5 and min(scores) > 0.50
        dp = RUN / "development/closing-v1" / path.name
        dr = records(dp, arm, "dev", 20)
        assert all(r["freeze_sha256"] == dev["freeze_sha256"] for r in dr)
        status = {k: dict(Counter(r["result"]["status"] for r in dr if r["answerable"] == a))
                  for a, k in [(True, "answerable"), (False, "unanswerable")]}
        assert status["answerable"] == {"answered": 16}
        assert status["unanswerable"] == {"missing_edition": 1, "insufficient_evidence": 2,
                                         "clarify_edition": 1}
        rates = study["configurations"][arm]
        results[arm] = {"test_sha256": digest(path), "development_sha256": digest(dp),
                        "development_statuses": status, "test": totals,
                        "item_050_min_raw_cosine": round(min(scores), 6),
                        "archived_outcomes": {k: [rates[k]["numerator"], rates[k]["denominator"]]
                            for k in ("unsupported_answer_incidence", "refusal_recall", "false_refusal")}}
    assert ranks["B3"].keys() == ranks["A2"].keys()
    differences = sorted(i for i in ranks["B3"] if ranks["B3"][i] != ranks["A2"][i])
    assert differences == ["test-006", "test-069"]
    assert ranks["B3"]["test-050"] == ranks["A2"]["test-050"]
    return {"frozen_test_identity": study["freeze_sha256"], "arms": results,
            "different_pre_gate_rankings": differences}


if __name__ == "__main__":
    result = {"scope": "Synthetic display checks and read-only November diagnostics. No model calls or rescoring.",
              "implementation": {name: sha256((QA / "ocs_qa" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                                  for name in ("reader.py", "grounding.py")},
              "synthetic": display_checks(), "archive": audit()}
    print(json.dumps(result, ensure_ascii=False, indent=2))
