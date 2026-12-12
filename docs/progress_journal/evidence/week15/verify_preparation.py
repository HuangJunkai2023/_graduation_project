"""Check public study receipts and synthetic examples. No model calls or writes."""
import json
from pathlib import Path
from xml.etree import ElementTree
import sys

ROOT = Path(__file__).resolve().parents[4]
QA = ROOT / "project/qa_system"
sys.path.insert(0, str(QA))
from ocs_qa.preprocessing import content_terms, lexical_coverage
from ocs_qa.reader import check_for_display


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check():
    query = "温度 温度 压力 湿度"
    assert content_terms(query) == {"温度", "压力", "湿度"}
    ratio = lexical_coverage(query, "温度 湿度")
    empty = lexical_coverage("TB/T 2074-2020", "温度 湿度")
    assert ratio == 2 / 3 and empty == 0

    # Fabricated label rule. Only the first statement retains the scope of the source.
    text = "仅在室内存放时，样品标签应使用蓝色。"
    trials = [
        ("intact", text, 1, text, "answered"),
        ("unknown_source", text, 2, text, "invalid_citation"),
        ("changed_quote", text, 1, text.replace("蓝色", "紫色"), "invalid_citation"),
        ("condition_omitted", "样品标签应使用蓝色。", 1, text, "answered"),
    ]
    statuses = {}
    for key, claim, number, quote, expected in trials:
        data = {"status": "answered", "claims": [
            {"text": claim, "citations": [{"source": number, "quote": quote}]}]}
        out = check_for_display(data, [{"source": 1, "text": text}])
        assert out["status"] == expected, (key, out["status"])
        assert bool(out["claims"]) == (expected == "answered")
        statuses[key] = out["status"]

    exp = ROOT / "outputs/research/closing-experiment"
    mid = ROOT / "outputs/midterm-v2/research"
    selection = read(exp / "selection_evidence.json")
    assert selection["development_only"] and len(selection["gate_trials"]) == 12
    trials = {str(t["min_cosine"]): round(t["mean_passage_f1"], 4)
              for t in selection["gate_trials"] if t["min_coverage"] == 0.2}
    assert trials == {"0.2": 0.3147, "0.3": 0.3147, "0.4": 0.3187, "0.5": 0.3247}
    original = read(exp / "measured_results.json")
    items = read(mid / "item_checks.json")
    assert items["freeze"] == original["freeze_sha256"]
    assert items["grade_hash"] == original["grades_sha256"]
    replay = items["fixed_rank_gate_replay"]
    assert (replay["min_coverage"], replay["min_cosine"]) == (0.2, 0.5)
    assert replay["arms"]["B3"] == replay["arms"]["A2"]
    gate = replay["arms"]["B3"]
    totals = {}
    for name, numbers in [("answerable", [64, 320, 320]), ("unanswerable", [16, 50, 28])]:
        row = gate[name]
        assert [row[k] for k in ("questions", "off", "on")] == numbers
        assert row["both"] + row["coverage_only"] + row["cosine_only"] == row["on"]
        assert row["off"] - row["on"] == row["neither"] == sum(row["removed_by_item"].values())
        totals[name] = {"questions": row["questions"], "before": row["off"], "after": row["on"]}
    rates = {}
    for arm in ("B3", "A2"):
        r = original["configurations"][arm]
        rates[arm] = {k: [r[k]["numerator"], r[k]["denominator"]] for k in
                      ("unsupported_answer_incidence", "refusal_recall", "false_refusal")}
        assert list(rates[arm].values()) == [[1, 80], [14, 16], [0, 64]]
    result = {"coverage": {"two_of_three": ratio, "empty": empty},
              "synthetic_display_status": statuses, "dev_mean_passage_f1_at_coverage_0.20": trials,
              "historical_freeze": items["freeze"], "per_ranking_replay": totals, "primary_rates": rates}
    if len(sys.argv) == 2:
        root = ElementTree.parse(sys.argv[1]).getroot()
        cases = list(root.iter("testcase"))
        assert cases and all(not any(c.tag in {"failure", "error", "skipped"} for c in case) for case in cases)
        result["local_regression_cases_passed"] = len(cases)
    return result


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
