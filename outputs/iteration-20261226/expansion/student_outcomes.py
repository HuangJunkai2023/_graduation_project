"""Private Flash review progress and a separate, fail-closed student results export.

The report requires the approved 80 historical test references, the 40 new
references and every distinct content and citation decision. It never reads
provisional decisions. A diagnostic refusal on a foil is an observed action.
"""
from collections import Counter
import argparse
import json

from flash_review import (bundle, saved, pools, dependencies, FULL, ACTIONS, HOLDS, CHOICES,
                          valid, ready, QUEUE)
from experiment import canonical_hash, require, once, hashed
from results import paired
from ocs_qa.student import packet, Review

CONTENT = dict(zip(FULL + ACTIONS + HOLDS, ("C","I","W","X","E","R","L","F","U","H","A")))
SUPPORT = dict(zip(CHOICES["citations"], ("S","N","M")))


def status(data, jobs, records, approved, prior_people):
    old = {r["question_id"] for r in jobs if r["batch"]=="core"}
    needed = pools(data,jobs,"all")
    ok = sum(records.get(("references",k),{}).get("decision")=="通过" for k in needed["references"])
    who = {r["reviewer"] for r in records.values()}
    require(len(who | prior_people)<=1,"主实验与补充记录复核人不一致")
    by_batch = {}
    for group in ("core","transfer","controls","repeat","stress","all"):
        q = pools(data,jobs,group)
        by_batch[group]=dict(slots=sum(q["content"].values()),
            slots_covered=sum(n for uid,n in q["content"].items() if ("content",uid) in records),
            unique_content=len(q["content"]),unique_claims=len(q["citations"]),
            shared_content_pending=len(dependencies(data,q,records)))
    return dict(old_test_ready=len(old & approved), old_test_total=len(old),
                new_approved=ok,new_total=len(needed["references"]),
                changes=sum(r.get("revision",0) for r in records.values()),
                content_changed_after_citation=sum(r.get("after_citation",False) for r in records.values()),
                references_in_dispute=sum(r["decision"]=="需要修订" for (stage,_),r in records.items()
                                          if stage=="references"),
                saved=dict(Counter(k for k,_ in records)),
                required={k:len(v) for k,v in needed.items()}, by_batch=by_batch,
                ready=bool(old<=approved and ok==len(needed["references"]) and
                    all((k,uid) in records for k,values in needed.items() for uid in values)))


def rebuild(data, info, jobs, records, approved, previous):
    progress = status(data,jobs,records,approved,previous)
    require(progress["ready"],"复核未完成，无法导出本人结果。初评与原始记录将保持原样。")
    # Check again on export, including when called programmatically.
    for key,r in records.items():
        valid(r,data,info)
        require(key==(r["kind"],r["uid"]) and ready(*key,data,records),"前置任务或键名不符")
    rows=[]
    for j in jobs:
        item = info[j["question_id"]]
        link = data["links"][j["id"]]
        label = CONTENT[records["content",link["content"]]["decision"]]
        support = [SUPPORT[records["citations",x]["decision"]] for x in link["citations"]]
        can = item["answerable"]
        direct = j["arm"]=="D0"
        require(not (direct and support),"直接回答没有引文评价")
        require(label!="C" or direct or support, "完整系统的得分必须有引文记录")
        rows.append(dict(slot=j["id"],batch=j["batch"],question_id=item["question_id"],
                    cluster=item["group_id"],arm=j["arm"],rep=j["rep"],grade=label,answerable=can,
                    correct=int(label=="C") if can and j["arm"]!="foil" else None,
                    action_ok=None if can else int(label in ("R","L")),
                    supported=None if direct else support.count("S"),claims=None if direct else len(support),
                    unsupported=None if direct else any(u!="S" for u in support)))
    require(len(rows)==len(data["links"])==len({r["slot"] for r in rows}),"分母或重复映射有误")
    totals=[]
    for batch,arm in sorted({(r["batch"],r["arm"]) for r in rows}):
        subset=[r for r in rows if r["batch"]==batch and r["arm"]==arm]
        def count(k):
            v=[r[k] for r in subset if r[k] is not None]
            return dict(n=len(v),sum=sum(v) if v else None)
        totals.append(dict(batch=batch,arm=arm,n=len(subset),
            **{k:count(k) for k in ("correct","action_ok","supported","claims","unsupported")}))
    contrasts={}
    for batch in ("core","transfer"):
        args=[[r for r in rows if r["batch"]==batch and r["arm"]==arm and r["answerable"]]
              for arm in ("B3","D0")]
        contrasts[batch]=paired(*args,"correct")
    return dict(method="Student retrospective check, one reviewer. No independent second rater.",
        scope="Flash supplement only. Diagnostic foil accuracy is inapplicable. Repeat rows are additional rounds.",
        run=data["run"],records=data["records"], decisions=canonical_hash([records[k] for k in sorted(records)]),
        review=progress,rows=rows,totals=totals,strict_B3_minus_D0=contrasts)


def export_latest():
    data,info,_,jobs=bundle()
    records=saved(data,info)
    prior=Review(packet())
    out=rebuild(data,info,jobs,records,prior.ready,prior.people)
    out["primary_reference_sha256"]=hashed(prior.qfile)
    out["prior_disputes_sha256"]=hashed(prior.disputes) if prior.disputes.exists() else None
    file=QUEUE/"student-results"/(canonical_hash(out)+".json")
    once(file,out)
    return file


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--export",action="store_true",help="Write private results only after complete review")
    args=p.parse_args()
    data,info,_,jobs=bundle()
    records=saved(data,info)
    prior=Review(packet())
    print(json.dumps(status(data,jobs,records,prior.ready,prior.people),ensure_ascii=False,indent=2))
    if args.export:
        print(export_latest())


if __name__=="__main__":
    main()
