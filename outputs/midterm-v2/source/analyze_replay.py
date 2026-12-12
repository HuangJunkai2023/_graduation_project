"""Verify the complete paired data and quantify the later whitespace fix without new model requests."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json
import random
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
QA = HERE.parents[2] / "project/qa_system"
sys.path.insert(0, str(QA))
from tools.paired_generation import MODELS, prepare, read, hit, PRIVATE, OUT, digest
from ocs_qa.reader import check_for_display
from ocs_qa.grounding import validate_response


def matches_file(path, expected):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert expected in {digest(raw), digest(raw.replace(b"\n", b"\r\n"))}, path


def main():
    plan, pairs = prepare()
    original = read(OUT / "paired_plan.json")
    # Git normalises text files to LF. Only allow the original byte pattern or its CRLF equivalent.
    for p in [QA/"tools/paired_generation.py", QA/"ocs_qa/api.py", QA/"ocs_qa/grounding.py"]:
        matches_file(p, original["code"][p.name])
    plan["code"] = original["code"]
    assert plan == original
    result = read(OUT/"paired_result.json")
    matches_file(OUT/"paired_plan.json", result["plan_sha256"])
    index = {(r["id"],r["model"]):r for r in result["rows"]}
    assert len(index) == len(result["rows"]) == len(pairs)*2 == 140
    groups = defaultdict(list)
    differences, both_miss, updated = [], [], []
    totals = {m:0 for m in MODELS}
    for qid, (row, prompt) in pairs.items():
        bits = []
        for model in MODELS:
            path = PRIVATE/f"{qid}-{model}.json"
            rec = read(path)
            old = index[qid, model]
            assert old["record_sha256"] == digest(path.read_bytes())
            assert rec["event"]["returned_model"] == rec["event"]["requested_model"] == model
            assert rec["prompt_sha256"] == digest(prompt)
            src = row["result"]["sources"]
            first = validate_response(rec["response"],src)
            assert first["status"] == old["status"]
            new = check_for_display(rec["response"],src)
            if new["status"] != first["status"]:
                updated.append([qid,model,first["status"],new["status"]])
            if row["answerable"]:
                assert hit(row, first) == old["quote_hit"]
                bits.append(int(old["quote_hit"]))
                totals[model] += hit(row, new)
        if bits:
            groups[row["question_snapshot"]["group_id"]].append(bits[1]-bits[0])
            if bits[1] != bits[0]:
                differences.append(qid)
            if sum(bits) == 0:
                both_miss.append(qid)
    rng = random.Random(3801)
    grouped = [groups[k] for k in sorted(groups)]
    def resample():
        sample = [n for grp in rng.choices(grouped,k=len(grouped)) for n in grp]
        return 100*sum(sample)/len(sample)
    ci = np.percentile([resample() for _ in range(2000)], [2.5,97.5])
    out = {"scope":"Paired descriptive analysis. Known questions, reused evidence, no independent test.",
           "paired_groups":len(groups), "seed":3801, "replicates":2000,
           "difference_pro_minus_flash_pp":100*sum(map(sum, grouped))/64,
           "percentile_95_pp":[round(float(x),2) for x in ci],
           "discordant":differences,"both_miss":both_miss,
           "posthoc_same_responses_spacing_only":{"changed":updated, "hits":totals},
           "raw_records_verified":len(index),"external_calls":0}
    (OUT/"replay_audit.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(out)


if __name__ == "__main__":
    main()

