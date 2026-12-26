"""Rebuild research tables, including diagnostics that were not part of the initial design."""
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import sys
import sqlite3
from design import ROOT, HERE, APP, DATA, SOURCE, PRIVATE, FREEZE
from supplement import read, once, hashed, PLAN, SUMMARY, require, MODES
sys.path[:0] = [str(ROOT/"outputs/midterm-2027-01-04/source"), str(APP)]
from grading_audit import audit, m
from ocs_qa.study_run import summarize_scored
from ocs_qa.study import load_questions
from ocs_qa.grounding import build_prompt, compact
from ocs_qa.student import packet, Review
from ocs_qa.protection import read_db

ARMS = ("B1","B2","B3","A1","A2")
METRICS = ("recall_at_5", "mrr_at_5", "answer_correctness", "citation_support", "wrong_edition_rate",
           "refusal_recall", "false_refusal", "unsupported_answer_incidence", "answer_coverage", "completion_rate")
OUT = HERE / "tables"


def write_csv(name, columns, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/name).open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows([columns] + list(rows))


def matched(runs, grades, arm):
    same, changed, score = [], [], []
    for key,row in runs["B3"].items():
        left = row["result"]
        right = runs[arm][key]["result"]
        if not left["usage"] or not right["usage"]:
            continue
        def prompt(r):
            return build_prompt(r["question"],r["resolved_query"],r["sources"])
        if prompt(left) == prompt(right):
            same.append(key)
            if left["answer"] != right["answer"]:
                changed.append(key)
            if grades["B3",key]["correct"] != grades[arm,key]["correct"]:
                score.append(key)
    return dict(equal_reconstructed_inputs=len(same), unequal_display=len(changed), different_correctness=score)


def supplementary():
    plan, study = read(PLAN),read(SUMMARY)
    require(study["plan_sha256"] == hashed(PLAN), "Plan drift")
    rows = {(x["id"],x["mode"]):x["rank"] for x in study["ranks"]}
    require(len(rows) == 144 and all(v is not None for v in rows.values()), "Incomplete ranking")
    write_csv("rankings.csv", ["query_id","fact_id","standard","anchor","clause_or_focus","scope","style",*MODES],
              ([r["id"],r["fact"],r["doc"],r["location"],r["clause"],"named" if r["scoped"] else "open",
                r["style"],*[rows[r["id"],mode] or "miss" for mode in MODES]] for r in plan["queries"]))
    write_csv("evidence.csv", ["item","risk","intended_sufficiency","coverage","cosine","gate_kept",
               "model_action","B3_initial","A2_initial","post_hoc_display"],
              ([r["id"],r["risk"],r["intended_sufficient"],r["coverage"],r["cosine"],r["gate_kept"],
                r["model_action"],r["B3"],r["A2"],
                read(HERE/"checks/after-display-fix.json")["controls"][r["id"]]["revised"]] for r in study["evidence"]))
    # Strict pre-specified ranking stays untouched. One post hoc sensitivity for the duration fact.
    con = read_db(DATA/"kb.sqlite3")
    try:
        alternatives = set()
        for raw, in con.execute("SELECT c.payload FROM chunks c JOIN documents d ON c.document_id=d.id "
                               "WHERE json_extract(d.payload,'$.standard')='TBT2809'"):
            c = json.loads(raw)
            if c["location"] in ("段落218","段落222") and "20min" in compact(c["text"]):
                alternatives.add(c["id"])
    finally:
        con.close()
    additions = []
    for r in plan["queries"]:
        if r["fact"] != "F01":
            continue
        file = PRIVATE/"decisions"/(r["id"]+".json")
        require(hashed(file)==study["decisions_sha256"][r["id"]],"Archived list mismatch")
        for entry in read(file):
            if not entry["rank"] and alternatives.intersection(entry["top"]):
                additions.append([r["id"],entry["mode"]])
    paired = {}
    for cell in ("named-technical","named-plain","open-technical","open-plain","all"):
        ids = [q["id"] for q in plan["queries"] if cell == "all" or q["id"].endswith("-"+cell)]
        for mode in ["bm25","dense"]:
            cnt = Counter((bool(rows[k,"hybrid"]),bool(rows[k,mode])) for k in ids)
            paired[cell+"-vs-"+mode] = dict(hybrid_only=cnt[True,False],baseline_only=cnt[False,True],
                                           both=cnt[True,True],neither=cnt[False,False])
    return dict(alternative_F01=additions, paired_hits=paired, initial_metrics=study["metrics"])


def main():
    receipt = audit()
    saved, grades, runs = m.load()
    with TemporaryDirectory(dir=APP/"runtime") as tmp:
        reproduced = summarize_scored(DATA/"results",DATA/"scoring/grades.jsonl",Path(tmp)/"check.json")
        require(reproduced == saved, "Original results differ")
    write_csv("pooled-and-category.csv", ["arm","category","metric","numerator","denominator","value","scope"],
        ([a,cat,key,val["numerator"],val["denominator"],val["value"] if val["value"] is not None else "NA",
          "assistant_provisional" if key in ("answer_correctness","citation_support","wrong_edition_rate",
            "refusal_recall","false_refusal","unsupported_answer_incidence") else "programmatic"]
         for a in ARMS for cat,metrics in [("all",saved["configurations"][a])] + [
             (c,r["metrics"]) for c,r in saved["analysis"]["categories"][a].items()]
         for key,val in metrics.items() if key in METRICS))
    write_csv("intervals.csv", ["direction","metric","difference_pp","lower_95_pp","upper_95_pp","valid_bootstraps"],
        ([a,k,*[round(100*z,4) for z in (r["absolute_difference"],*r["ci_95"])],r["valid_replicates"]]
         for a,c in saved["analysis"]["paired_comparisons"].items() for k,r in c.items() if k in METRICS))
    write_csv("latency.csv",["arm","stage","n","mean_ms","median_ms","p95_ms","includes_stops_and_failures"],
        ([a,stage,*[saved["configurations"][a][stage+"_latency"][k] for k in
          ["observations","mean_ms","median_ms","p95_ms","includes_early_refusals_and_errors"]]]
          for a in ARMS for stage in ["retrieval","generation","total"]))
    strata = []
    for arm in ARMS:
        for stratum in ("available","missing","ambiguous","not_applicable"):
            part = [r for r in runs[arm].values() if r["edition_stratum"] == stratum]
            strata.append([arm,stratum,len(part),sum(r["result"]["status"] in ("answered","partial") for r in part),
                           sum(r["result"]["status"] == "missing_edition" for r in part),
                           sum(bool(grades[arm,r["question_id"]]["wrong_edition"]) for r in part)
                           if stratum in ("available","missing") else "NA"])
    write_csv("editions.csv",["configuration","stratum","items","answered","early_missing","wrong_edition_count"],strata)
    cells, failures, all_errors, sensitivity, calls = {}, [], [], {}, {}
    for arm in ARMS:
        contributions = Counter()
        attempts = {r["question_id"]: r for r in load_questions(DATA/f"results/recovery/attempt-02/{arm}.jsonl")}
        calls[arm] = sum(bool(row["result"]["usage"]) for row in runs[arm].values())
        for key,row in runs[arm].items():
            result, grade = row["result"],grades[arm,key]
            if row["answerable"]:
                hit = bool(row["metrics"]["recall_at_5"])
                contributions[("hit" if hit else "miss")+"_"+("correct" if grade["correct"] else "other")] += 1
            if result["status"] == "invalid_citation":
                attempt = attempts[key]
                require(attempt["attempt_id"] == 2,"Attempt is not a recovery")
                failures.append([arm,key,result["status"],2,attempt["result"]["status"]])
            if grade["failure_type"] != "none" or (not row["answerable"] and not grade["justified_refusal"]):
                all_errors.append([arm,key,row["category"],result["status"],grade["failure_type"],row["metrics"]["recall_at_5"]])
        cells[arm] = dict(contributions)
        original = saved["configurations"][arm]["answer_correctness"]["numerator"]
        require(grades[arm,"test-051"]["correct"] is False,"051 frozen rubric drift")
        sensitivity[arm] = dict(frozen=original, if_credit_for_range_alone=original+1, n=64)
    write_csv("failed-first-attempts.csv",["arm","qid","first_status","attempt_id","recovery_status"],failures)
    write_csv("provisional-errors.csv",["arm","qid","category","status","failure_type","recall_at_5"],all_errors)
    assert len(failures)==9 and len(all_errors)>9
    control = {a:matched(runs,grades,a) for a in ["A1","A2"]}
    require(control["A2"]["equal_reconstructed_inputs"] == 67, "Missing matches")
    fixed = read(SOURCE/"item_checks.json")["fixed_rank_gate_replay"]["arms"]["B3"]
    gates = {}
    for ans in (True,False):
        rr = [r["result"] for r in runs["B3"].values() if r["answerable"]==ans]
        key = "answerable" if ans else "unanswerable"
        before,after = (sum(len(r.get(label,[])) for r in rr) for label in ["retrieved_sources","sources"])
        require((fixed[key]["off"],fixed[key]["on"])==(before,after), "Gate counts differ")
        gates[key] = dict(before=before,after=after,removed=before-after)
    q = read(DATA/"calibration/closing-v2/selected.selection.json")
    p = packet()
    paired = read(SOURCE/"paired_result.json")
    raw59 = read(APP/"runtime/midterm-20261212/paired/test-059-deepseek-flash.json")
    short = min(len(compact(z["quote"])) for c in raw59["response"]["claims"] for z in c["citations"])
    result = dict(freeze=receipt["freeze"], n_groups=saved["analysis"]["groups"], review_design=p.table,
                  original_reviews=receipt["verified_masked_tasks"], references=receipt["source_questions"],
                  claim_decisions=sum(len(t["result"]["claims"]) for t in p.tasks),
                  coding_rule="All initial answer-related scores are assistant assessments pending student checks.",
                  development=dict(weights=q["weight_trials"],gate_count=len(q["gate_trials"]),passages=len(p.labels)),
                  sensitivity_051=sensitivity, generated_slots=calls, paired_inputs=control,
                  retrieval_vs_correctness=cells, gate=gates, citation_failures=len(failures),
                  december_shortest_059=short, december_paired=paired["summary"], supplemental=supplementary())
    once(HERE/"checks/analysis.json",result)
    print("Verified",control,calls,cells["B3"],"alternative",result["supplemental"]["alternative_F01"])
    print("Student progress only, separate from results",Review(p).status())


if __name__ == "__main__":
    main()
