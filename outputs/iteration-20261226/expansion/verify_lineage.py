"""Recompute the November study from pseudonymous first attempts and audit both task maps."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
from math import ceil, isclose
import csv
import json
import re

import numpy as np

BASE=Path(__file__).resolve().parent
OLD=BASE/"support/earlier" if (BASE/"support/earlier").is_dir() else BASE.parent/"tables"
LINK=BASE/"lineage"
ARMS=("B1","B2","B3","A1","A2")
SCREEN={"answered","partial"}
FINISHED=SCREEN|{"missing_edition","clarify_context","clarify_edition","insufficient_evidence"}
KEYS=("recall_at_5","mrr_at_5","answer_correctness","citation_support","wrong_edition_rate",
      "refusal_recall","false_refusal","unsupported_answer_incidence","answer_coverage","completion_rate")


def must(ok, what):
    if not ok:
        raise ValueError(what)


def load(p):
    with p.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def same(mapping,k,v):
    must(mapping.setdefault(k,v)==v,"Incompatible repeated identity")


def fractions(r):
    answer=int(r["answerable"])
    numerator=lambda key:float(r[key] or 0)
    return np.array([(numerator("recall"),answer),(numerator("reciprocal_rank"),answer),
                     (numerator("correct"),answer),(int(r["supported"]),int(r["cited"])),
                     (numerator("wrong"),int(r["wrong"]!="")),(numerator("justified"),1-answer),
                     (numerator("false_refusal"),answer),(int(r["unsupported"]),1),
                     (int(r["status"] in SCREEN),1),(int(r["status"] in FINISHED),1)],dtype=float)


def memberships(records):
    inputs, context, questions, texts, slots = {},{},defaultdict(set),defaultdict(set),set()
    identifiers = ("question_id","question_answer_key","status","correct","cited","claims",
                   "supported","unsupported","justified","false_refusal","wrong")
    scores=Counter()
    full={}
    for r in records:
        q,s,t=r["question_id"],r["grade_key"],r["question_answer_key"]
        must(r["attempt"]=="1" and r["arm"] in ARMS and (q,r["arm"]) not in slots,"First slot")
        slots.add((q,r["arm"]))
        questions[q].add(r["arm"])
        shape=(q,t,r["claim_list_key"],r["ordered_evidence_key"],r["status"])
        same(full,shape,s)
        same(inputs,s,(shape,tuple(r[k] for k in identifiers)))
        same(context,q,(r["category"],r["answerable"],r["group"],r["edition"]))
        same(context,t,q)
        texts[t].add(s)
        scores[s]+=1
        must(0<=int(r["supported"])<=int(r["cited"])<=int(r["claims"]),"Claim counts")
        must((r["wrong"]!="")==(r["edition"] in ("available","missing")),"Edition denominator")
        must((r["correct"]!="")==bool(int(r["answerable"]))==(r["justified"]==""),"Applicability")
        must((r["correct"]!="1") or r["status"] in SCREEN,"Non-display")
    must(len(questions)==80 and all(len(v)==5 for v in questions.values()),"Questions")
    must(len(inputs)==296 and len(texts)==229 and Counter(scores.values())=={1:240,2:16,3:34,4:4,5:2},
         "November task multiplicities")
    distinct={r["grade_key"]:int(r["claims"]) for r in records}
    total=sum(int(r["claims"]) for r in records)
    must(sum(distinct.values())==534 and total==659,"November claim counts")
    must(len(full)==len(inputs),"First-attempt input collision")
    reduced={(r["question_answer_key"],r["claim_list_key"],r["status"]) for r in records}
    must(len(reduced)==243,"Question, answer, claims and status")
    example=[r for r in records if r["question_id"]=="test-001"]
    must([r["grade_key"] for r in example]==["r001","r002","r003","r003","r003"] and
         [r["question_answer_key"] for r in example]==["t001","t002","t001","t001","t001"] and
         example[0]["claim_list_key"]==example[2]["claim_list_key"] and
         example[0]["ordered_evidence_key"]!=example[2]["ordered_evidence_key"],"Guide example 001")
    combined={inputs[next(iter(group))][0][0] for group in texts.values() if len(group)>1}
    must(len(combined)==45,"Affected questions")
    return dict(first_attempts=len(records),with_claims_and_status=len(reduced),joint_grades=len(inputs),unique_claims=sum(distinct.values()),
                claim_occurrences=total,text_only=len(texts),questions_split_by_stricter_rule=len(combined),
                multiplicity=dict(sorted(Counter(scores.values()).items())))


def primary(records):
    result=memberships(records)
    groups=sorted({r["group"] for r in records})
    must(len(groups)==50,"Group population")
    indices={g:i for i,g in enumerate(groups)}
    block={arm:np.zeros((len(groups),len(KEYS),2)) for arm in ARMS}
    by_cat=defaultdict(lambda:np.zeros((len(KEYS),2)))
    for row in records:
        values=fractions(row)
        block[row["arm"]][indices[row["group"]]]+=values
        for cat in (row["category"],"all"):
            by_cat[row["arm"],cat]+=values
    stats=load(OLD/"pooled-and-category.csv")
    seen=set()
    for r in stats:
        key=r["arm"],r["category"]
        n,d=by_cat[key][KEYS.index(r["metric"])]
        seen.add((*key,r["metric"]))
        must(isclose(n,float(r["numerator"]),abs_tol=1e-10) and d==float(r["denominator"]),"Totals")
        must(isclose(n/d,float(r["value"]),abs_tol=1e-10) if d else r["value"]=="NA","Proportions")
    must(len(seen)==len(stats)==300,"Headline and subgroup cells")
    draws=np.random.default_rng(3801).integers(0,len(groups),size=(2000,len(groups)))
    intervals=load(OLD/"intervals.csv")
    must(len(intervals)==len({(r["direction"],r["metric"]) for r in intervals})==40,"Intervals")
    for r in intervals:
        a,b=r["direction"].split("_minus_")
        i=KEYS.index(r["metric"])
        def estimate(label):
            x=block[label][:,i]
            totals=x.sum(axis=0)
            sims=x[draws].sum(axis=1)
            return totals[0]/totals[1],np.divide(sims[:,0],sims[:,1],where=sims[:,1]>0,
                                                out=np.full(len(sims),np.nan))
        left,L=estimate(a)
        right,R=estimate(b)
        diff=L-R
        valid=diff[np.isfinite(diff)]
        must(len(valid)==int(r["valid_bootstraps"]),"Resamples")
        expect=[float(r[k]) for k in ("difference_pp","lower_95_pp","upper_95_pp")]
        recalculated=100*np.r_[left-right,np.quantile(valid,[.025,.975])]
        must(np.allclose(expect,recalculated,rtol=0,atol=0.000051),r["direction"]+" "+r["metric"])
    latency=load(OLD/"latency.csv")
    must(len(latency)==15,"Latency populations")
    for r in latency:
        vs=sorted(float(x[r["stage"]+"_ms"]) for x in records if x["arm"]==r["arm"])
        actual=[mean(vs),median(vs),vs[ceil(.95*len(vs))-1]]
        expected=[float(r[k]) for k in ("mean_ms","median_ms","p95_ms")]
        must(len(vs)==int(r["n"])==80 and np.allclose(actual,expected,rtol=0,atol=1e-9),"Latency")
    failures={(r["arm"],r["question_id"]) for r in records if r["status"]=="invalid_citation"}
    recoveries=load(OLD/"failed-first-attempts.csv")
    must(len(failures)==len(recoveries)==9 and failures=={(x["arm"],x["qid"]) for x in recoveries
                                                   if x["attempt_id"]=="2"},"Recovery separation")
    return dict(**result,groups=len(groups),metrics=len(stats),intervals=len(intervals),
                latency_rows=len(latency),recovery_rows_excluded=len(recoveries))


def later(records):
    content,claims,linked={},{},set()
    slots={x["slot"]:x for x in load(BASE/"tables/slots.csv")}
    copies=0
    for row in records:
        s=row["slot"]
        must(s in slots and s not in linked,"December slot")
        linked.add(s)
        r=slots[s]
        k=row["content_key"]
        must(re.fullmatch(r"a\d{3}",k) and r["grade"]==row["grade"],"Content code")
        same(content,k,(r["question_id"],r["status"],r["grade"]))
        total=supported=0
        for token in row["claim_keys"].split():
            must(re.fullmatch(r"s\d{3}-[SNM]",token),"Support code")
            key,code=token.split("-")
            same(claims,key,(r["question_id"],code))
            total+=1
            supported+=int(code=="S")
            copies+=1
        must(total==int(r["claims"] or 0) and supported==int(r["supported"] or 0),"Claim mapping")
        if r["arm"]!="D0":
            must((r["unsupported"]=="True")==(supported<total),"Unsupported claim")
    observed={"content":dict(Counter(v[-1] for v in content.values())),
              "citations":dict(Counter(v[-1] for v in claims.values()))}
    receipt=json.loads((BASE/"receipts/provisional.json").read_text(encoding="utf8"))
    must(observed==receipt["counts"],"Supplemental seal")
    must(len(content)==416 and len(claims)==284 and linked==slots.keys() and len(slots)==744 and copies==678,"December counts")
    return dict(slots=len(slots),unique_content=len(content),unique_claims=len(claims),claim_occurrences=copies)


def verify():
    meta=json.loads((LINK/"exports.json").read_text(encoding="utf8"))
    for period in ("november","december"):
        file=LINK/(period+".csv")
        must(sha256(file.read_bytes()).hexdigest()==meta[period]["sha256"],period+" file changed")
    out={"november":primary(load(LINK/"november.csv")),"december":later(load(LINK/"december.csv"))}
    print(json.dumps(out,indent=2))
    return out


if __name__=="__main__":
    verify()
