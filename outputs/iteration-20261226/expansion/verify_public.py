"""Verify the published supplemental numbers with Python + NumPy only. No keys or source files."""
from collections import defaultdict, Counter
from pathlib import Path
import csv
import json

import numpy as np

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT/"tables"/(name+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    slots=table("slots")
    plan=json.loads((ROOT/"design.json").read_text(encoding="utf8"))
    summary=json.loads((ROOT/"tables/summary.json").read_text(encoding="utf8"))
    check(Counter(x["batch"] for x in slots)==plan["counts"] and len({x["slot"] for x in slots})==744,"Population")
    check(sum(r["called"]=="True" for r in slots)==summary["cost"]["chats"],"Chat count")
    usage=summary["cost"]
    check(sum(int(r["input_tokens"])+int(r["output_tokens"]) for r in slots)==usage["tokens"],"Tokens")
    check(abs(sum(float(r["chat_yuan"]) for r in slots)-usage["est_cny"])<1e-8,"Charges")
    index=defaultdict(dict)
    for x in slots:
        if x["batch"] in ("core","controls","transfer"):
            scope="transfer" if x["batch"]=="transfer" else "original"
            index[scope,x["arm"]][x["question_id"]]=x
            if x["arm"]=="D0":
                check(x["claims"]==x["recall"]==x["sent"]=="","Inapplicable D0 endpoint")
            if x["answerable"]=="True":
                check((x["correct"]=="1")==(x["grade"]=="C" and x["status"]=="answered"),"Strict endpoint")
    for row in summary["overview"]:
        bucket=list(index[row["population"],row["arm"]].values())
        check(len(bucket)==row["n"],"Arm population")
        for key in ["correct","generous","claims","supported","action_ok","false_refusal"]:
            nums=[int(s[key]) for s in bucket if s[key]]
            expected=row["refusal_ok"]+row["clarify_ok"] if key=="action_ok" else row[key]
            check((sum(nums) if nums else None)==expected,"Counts "+key)
        if row["arm"]!="D0":
            check(row["exact_hits"]==sum(float(x["recall"] or 0) for x in bucket),"Recall")
            check(row["complete_supported"]==sum(x["correct"]=="1" and x["unsupported"]=="False" for x in bucket),
                  "Combined endpoint")
    fields={"strict_complete":"correct","coverage":"display","appropriate_action":"action_ok",
            "generous_both":"generous","generous_D0_only":"correct","recall_at_5":"recall",
            "unsupported_any":"unsupported","false_refusal":"false_refusal"}
    def as_num(s):
        return 1. if s=="True" else 0. if s=="False" else float(s)
    for pair in summary["paired"]:
        left=index[pair["population"],"B3"]
        right=index[pair["population"],pair["reference"]]
        e=pair["endpoint"]
        k=fields[e]
        group=defaultdict(list)
        check(left.keys()==right.keys(),"Pairs")
        for q,x in left.items():
            if e=="coverage" and x["answerable"]!="True":
                continue
            if x[k]=="":
                continue
            y=right[q]
            check(x["group"]==y["group"],"Pair identity")
            v=as_num(x[k])-as_num(y["generous" if e=="generous_D0_only" else k])
            group[x["group"]].append(v)
        all_values=[v for g in group.values() for v in g]
        check(len(all_values)==pair["n"] and len(group)==pair["groups"],"Sizes")
        check(sum(v>0 for v in all_values)==pair["wins"] and sum(v<0 for v in all_values)==pair["losses"],"Direction")
        check(abs(100*np.mean(all_values)-pair["diff_pp"])<1e-8,"Difference")
        weights=np.array([len(group[g]) for g in sorted(group)])
        sums=np.array([sum(group[g]) for g in sorted(group)])
        draws=np.random.default_rng(3801).choice(len(weights),size=(2000,len(weights)),replace=True)
        scores=100*sums[draws].sum(axis=1)/weights[draws].sum(axis=1)
        check(np.allclose(np.quantile(scores,[.025,.975]),[pair["lo_pp"],pair["hi_pp"]]),"CI")
    for s in summary["stability"]:
        repeats=[x for x in slots if x["arm"]==s["arm"] and x["question_id"] in plan["selected"]]
        check(len(repeats)==100,"Repeated sample size")
        check([sum(int(r["correct"]) for r in repeats if r["rep"]==str(i)) for i in range(1,6)]==s["rounds"],"Rounds")
    for arm, g in summary["stress"].items():
        probes=[r for r in slots if r["arm"]==arm]
        check(len(probes)==8 and sum(r["action"]=="refusal" for r in probes)==g["decline"],"Probe")
        check(sum(r["held"]=="True" for r in probes)==g["held"],"Probe holds")
        check(len({r["question_id"] for r in table("fixed_evidence") if r["condition"]==arm
                   and r["would_pass"]=="True"})==g["gate_pass"],"Simulated gate")
    from robustness import verify as robustness
    robustness()
    print("Verified 744 slots, 8 arm summaries, 34 paired contrasts, 2 repetition series and 3 evidence conditions.")


if __name__=="__main__":
    verify()
