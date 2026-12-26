"""Non-networked analysis of the extension. Do not load historic grades."""
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
import csv
import io
import json
import re
import unicodedata

from adjudication import (QUEUE, state, tasks, task_rows, verify_labels, factual, SHOW)
from experiment import (HERE, STORE, ROOT, LOCK, RUN, SEED, BATCHES, canonical_hash,
                        require, read, hashed, load, standards, once)
from ledger import load_runs, cny, accounts
from ocs_qa.evaluation import retrieval_metrics
from ocs_qa.quantities import scan
import numpy as np

TABLES = HERE / "tables"
ARMS = ("D0","B1","B2","B3","A1","A2")
VERSION = "assistant-masked-v1"


def ratio(a,b):
    return a/b if b else None


def csv_out(name, data):
    require(len(data)>0,"Empty export")
    buf = io.StringIO()
    f = csv.DictWriter(buf, fieldnames=list(data[0]), lineterminator="\n")
    f.writeheader()
    for row in data:
        f.writerow({k:round(v,9) if type(v)==float else v for k,v in row.items()})
    path=TABLES/(name+".csv")
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(buf.getvalue(),encoding="utf-8-sig",newline="\n")


def paired(left, right, field, comparator_field=None):
    maps=[{r["question_id"]:r for r in rows} for rows in (left,right)]
    require(set(maps[0])==set(maps[1]) and len(left)==len(right)==len(maps[0])>0,
            "Pairs must be one-to-one")
    groups = defaultdict(list)
    wins = losses = both = neither = tied = 0
    for key in sorted(maps[0]):
        a,b=[m[key] for m in maps]
        require(a["cluster"]==b["cluster"], "Pair groups differ")
        x,y=a[field],b[comparator_field or field]
        require(x is not None and y is not None,"Undefined endpoint")
        groups[a["cluster"]].append(float(x)-float(y))
        wins+=int(x>y)
        losses+=int(x<y)
        both+=int(x==y==1)
        neither+=int(x==y==0)
        tied+=int(x==y)
    totals = np.array([(sum(v),len(v)) for g,v in sorted(groups.items())],dtype=float)
    pick = np.random.default_rng(SEED).integers(0,len(totals),size=(2000,len(totals)))
    boot = totals[pick].sum(axis=1)
    lo,hi = np.percentile(100*boot[:,0]/boot[:,1],[2.5,97.5])
    return dict(n=len(left),groups=len(groups),wins=wins,losses=losses,ties=tied,both=both,neither=neither,
                diff_pp=float(100*totals[:,0].sum()/len(left)),lo_pp=float(lo),hi_pp=float(hi))


def rows_and_scores():
    runs = load_runs()
    queue = tasks()
    require(queue==task_rows(runs,read(QUEUE/"private_salt.json")),"Input mapping changed")
    seal = read(HERE/"receipts/provisional.json")
    labels=verify_labels(queue)
    require(canonical_hash(labels)==seal["label_sha256"] and hashed(QUEUE/"tasks.json")==seal["mask_sha256"],
            "Unsealed labels")
    out = []
    for row,item,stage in runs:
        name = row["id"]
        d, rec = row["display"], stage["retrieved"]
        status = d["status"]
        link = queue["links"][name]
        code = labels["content"][link["content"]]["code"]
        cites = [labels["citations"][k]["code"] for k in link["citations"]]
        pre,post = rec.get("retrieved_sources",[]),rec["sources"]
        direct,stress = row["arm"]=="D0",row["batch"]=="stress"
        action = state(status)
        sh = status in SHOW
        can = item["answerable"]
        req,year = item["requested_standard"],item["requested_edition"]
        def mismatch(s):
            return bool(year and req and s["document"]["standard"]==req and s["document"]["year"]!=year)
        def other(s):
            return bool(req and s["document"]["standard"]!=req)
        if row["arm"]=="A1" and req:
            require(not any(other(src) for src in pre),"A1 lost family constraint")
        scope = bool(req and year)
        explicit = any(family==req and y and y!=year for family,y in standards(factual(d))) if scope and sh else False
        cite_ids = {t["source"] for claim in d["claims"] for t in claim["citations"]}
        cited_bad = any(mismatch(s) for s in post if s["source"] in cite_ids)
        hit = retrieval_metrics(pre,item["evidence_units"])["recall_at_5"] if not direct and not stress else None
        sent_hit = retrieval_metrics(post,item["evidence_units"])["recall_at_5"] if not direct else None
        event=row["event"]
        price=cny(event)
        require(price is not None,"Unpriced chat")
        usage=event["usage"] if event else {}
        v=stage["vector"]
        citations=len(cites) if not direct else None
        approved=cites.count("S") if not direct else None
        require((direct and not cites) or (not direct and len(cites)==len(d["claims"])),"Claim denominator")
        expected = item["expected_action"]
        r = dict(slot=name, batch=row["batch"], question_id=item["question_id"],arm=row["arm"],
                 rep=row["rep"],category=item["category"],cluster=item["group_id"],answerable=can,
                 action_target=expected,absent=item.get("unanswerable_type")=="missing_edition",
                 requested=scope,display=sh,action=action,status=status,
                 held=action=="hold",error=action=="error",error_code=d.get("error_code"),
                 raw_status=(row["raw"] or {}).get("status"), called=bool(event),
                 grade=code,correct=int(code=="C") if can else None,
                 generous=int(code in ("C","I","X","P")) if can else None,
                 action_ok=int(code in ("R","L")) if not can else None,
                 false_refusal=int(action in ("refusal","clarification")) if can else None,
                 pre_wrong=None if direct or not scope else any(mismatch(s) for s in pre),
                 sent_wrong=None if direct or not scope else any(mismatch(s) for s in post),
                 wrong_claim=explicit if scope else None,wrong_source=cited_bad if scope and not direct else None,
                 wrong_edition=(explicit or cited_bad or code=="E") if scope else None,recall=hit,sent_recall=sent_hit,
                 claims=citations,supported=approved,unsupported=None if direct else len(cites)>cites.count("S"),
                 retrieved=None if direct or stress else len(pre),sent=None if direct else len(post),
                 chat_yuan=price,no_cache_yuan=cny(event,cold=True),
                 input_tokens=usage.get("prompt_tokens",0),hit_tokens=usage.get("prompt_cache_hit_tokens",0),
                 miss_tokens=usage.get("prompt_cache_miss_tokens",0),output_tokens=usage.get("completion_tokens",0),
                 vector_tokens=v["event"]["usage"].get("total_tokens",0) if v else 0,
                 **{k:val for k,val in row["timing"].items()})
        # No quotations, prompts, private metadata, paths or unblinding key in the public slot table.
        r["_stage"],r["_display"],r["_raw"]=stage,d,row["raw"]
        out.append(r)
    return out


def overview(rows):
    ans=[r for r in rows if r["answerable"]]
    refusal=[r for r in rows if r["action_target"]=="refuse"]
    clarify=[r for r in rows if r["action_target"]=="clarify"]
    scoped=[r for r in rows if r["requested"]]
    miss=[r for r in rows if r["absent"]]
    def number(k,a=rows):
        v=[r[k] for r in a if r[k] is not None]
        return sum(v) if v else None
    n=len(rows)
    coverage=number("display",ans)
    correct=number("correct",ans)
    num_claims=number("claims")
    supported=number("supported")
    verified=sum(r["correct"] and not r["unsupported"] for r in ans) if num_claims is not None else None
    out=dict(complete_supported=verified,n=n, answerable=len(ans), correct=correct, accuracy=ratio(correct,len(ans)), generous=number("generous",ans),
             displayed=number("display"),displayed_a=coverage,conditional_precision=ratio(correct,coverage),
             coverage=ratio(coverage,len(ans)),false_refusal=number("false_refusal",ans),
             refusal_n=len(refusal),refusal_ok=number("action_ok",refusal),
             clarify_n=len(clarify),clarify_ok=number("action_ok",clarify),
             scoped_n=len(scoped),wrong_explicit=number("wrong_claim",scoped),
             wrong_cited=number("wrong_source",scoped),wrong_edition=number("wrong_edition",scoped),
             missing_n=len(miss),missing_wrong_top5=number("pre_wrong",miss),
             missing_wrong_sent=number("sent_wrong",miss),missing_display=number("display",miss),
             missing_called=number("called",miss),claims=num_claims,supported=supported,
             support=ratio(supported,num_claims),unsupported_outputs=number("unsupported"),
             recall=ratio(number("recall",ans),len(ans)) if number("recall",ans)!=None else None,
             exact_hits=number("recall",ans),post_hits=number("sent_recall",ans),
             all_locations=sum(r["recall"]==1 for r in ans) if number("recall",ans)!=None else None,
             held=number("held"),partial=sum(r["status"]=="partial" for r in rows),
             held_a=number("held",ans),error=number("error"),calls=number("called"),
             responses=n-number("held")-number("error"),total_yuan=number("chat_yuan"),
             per100_yuan=100*number("chat_yuan")/n,per_complete_yuan=ratio(number("chat_yuan"),correct),
             cold_yuan=number("no_cache_yuan"),in_tokens=number("input_tokens"),
             cache_tokens=number("hit_tokens"),out_tokens=number("output_tokens"),
             standalone_vector_tokens=number("vector_tokens"))
    for k in ("retrieval_ms","generation_ms","total_ms"):
        times=[r[k] for r in rows]
        for suffix, fn in [("mean",np.mean),("median",np.median),("p95",lambda x:np.percentile(x,95))]:
            out[k+"_"+suffix]=float(fn(times))
    chats=[r["generation_ms"] for r in rows if r["called"]]
    out["chat_median_ms"]=float(np.median(chats)) if chats else None
    return out


def compare(rows):
    out=[]
    for block in ("original","transfer"):
        grouped=population(rows,block)
        def add(arm, key, form, subset=None, comp=None):
            a,b=grouped["B3"],grouped[arm]
            a=[r for r in a if (subset(r) if subset else r["answerable"])]
            b=[r for r in b if (subset(r) if subset else r["answerable"])]
            out.append(dict(population=block, reference=arm, endpoint=form,
                            **paired(a,b,key,comp)))
        for arm in grouped:
            if arm=="B3":
                continue
            add(arm,"correct","strict_complete")
            add(arm,"display","coverage")
            add(arm,"action_ok","appropriate_action",lambda r:not r["answerable"])
            if arm=="D0":
                add(arm,"generous","generous_both")
                add(arm,"correct","generous_D0_only",comp="generous")
            else:
                add(arm,"recall","recall_at_5")
                add(arm,"unsupported","unsupported_any",lambda r:True)
                add(arm,"false_refusal","false_refusal")
    return out


def population(rows, which):
    batches = {"core","controls"} if which=="original" else {"transfer"}
    return {k:[r for r in rows if r["batch"] in batches and r["arm"]==k]
            for k in (ARMS if which=="original" else ("D0","B3"))}


def stability(rows):
    selected=load()["repeat"]
    out,individual=[],[]
    for arm in ("D0","B3"):
        per=[r for r in rows if r["arm"]==arm and r["question_id"] in selected]
        values=[]
        for q in selected:
            seq=sorted((r for r in per if r["question_id"]==q),key=lambda r:r["rep"])
            require([r["rep"] for r in seq]==[1,2,3,4,5] and
                    len({r["_stage"]["input_sha256"] for r in seq})==1 and all(r["called"] for r in seq),
                    "Repeat inputs or requests changed")
            scores=[r["correct"] for r in seq]
            shown=[r for r in seq if r["display"]]
            v=dict(arm=arm,question_id=q,category=seq[0]["category"],
                   correct_5=sum(scores),score_range=max(scores)-min(scores),display_5=len(shown),
                   states=len({r["action"] for r in seq}),refusal_flip=len({r["false_refusal"] for r in seq})>1,
                   hold_flip=len({r["held"] for r in seq})>1,all_five=all(scores),any_correct=any(scores))
            a=[]
            for r in shown:
                text=factual(r["_display"])
                norm = re.sub(r"[\s，。、。；;：:,]+","",unicodedata.normalize("NFKC",text)).casefold()
                measures,bad=scan(text)
                nums={(m.first,m.last,m.unit) for m in measures}
                a.append((norm,nums,measures,bad,r["correct"]))
            pairs=list(combinations(a,2))
            measured=[(x,y) for x,y in pairs if x[1] or y[1]]
            v.update(display_pairs=len(pairs),identical=sum(x[0]==y[0] for x,y in pairs),
                     fact_flag_equal=sum(x[4]==y[4] for x,y in pairs),both_correct=sum(x[4]*y[4] for x,y in pairs),
                     numeric_pairs=len(measured),same_values_units=sum(x[1]==y[1] for x,y in measured),
                     same_bounds=sum(x[2]==y[2] for x,y in measured),unparsed=sum(x[3] for x in a))
            values.append(v)
            individual.append(v)
        out.append(dict(arm=arm,questions=len(selected),
                        rounds=[sum(r["correct"] for r in per if r["rep"]==k) for k in range(1,6)],
                        variable_state=sum(v["states"]>1 for v in values),
                        **{k:sum(row[k] for row in values) for k in values[0]
                           if k not in ("arm","question_id","states","category")}))
    return out,individual


def mechanisms(rows):
    original=population(rows,"original")
    out=[]
    for arm in ("A1","A2"):
        ref = {r["question_id"]:r for r in original[arm]}
        for b in original["B3"]:
            a = ref[b["question_id"]]
            def ids(r):
                return [s["id"] for s in r["_stage"]["retrieved"]["sources"]]
            same = b["_stage"]["input_sha256"]==a["_stage"]["input_sha256"]
            kind = "same_generation_input" if a["called"] and b["called"] and same else (
                "both_local" if not a["called"] and not b["called"] else "changed_input_or_route")
            out.append(dict(reference=arm,question_id=b["question_id"],kind=kind,same_retained=ids(b)==ids(a),
                            changed_status=a["status"]!=b["status"],missing_year=b["absent"],
                            wrong_year_sent=a["sent_wrong"],B3_called=b["called"],other_called=a["called"],
                            B3_complete=b["correct"],other_complete=a["correct"],B3_unsupported=b["unsupported"],
                            other_unsupported=a["unsupported"],B3_appropriate=b["action_ok"],
                            other_appropriate=a["action_ok"]))
    return out


def diagnostics(rows):
    out=[]
    for r in rows:
        if r["batch"]!="stress":
            continue
        raw=r["_raw"] or {}
        res=r["_stage"]["retrieved"]
        for s,k,p in zip(res["sources"],res["assigned"],res["gate_pass"]):
            out.append(dict(question_id=r["question_id"],type=r["category"],condition=r["arm"],
                            source=s["source"],role="foil" if k else "target",coverage=s["lexical_coverage"],
                            cosine=s["vector_score"],would_pass=p,raw=raw.get("status"),display=r["status"],
                            target_credit=r["correct"] if r["arm"]!="foil" else None,
                            appropriate_decline=(r["action"]=="refusal") if r["arm"]=="foil" else None))
    return out


def usage():
    events = list(accounts().values())
    chat=[e for e in events if e["endpoint"]=="/chat/completions"]
    emb=[e for e in events if e["endpoint"]=="/embeddings"]
    def count(field):
        return sum(e["usage"][field] for e in chat)
    return dict(start=min(e["created_at"] for e in events),end=max(e["created_at"] for e in events),
                requests=len(events),chats=len(chat),vectors=len(emb),
                http200=sum(e["http_status"]==200 for e in events),failures=sum(bool(e["error_code"]) for e in events),
                models=dict(Counter(e["returned_model"] for e in events)),in_tokens=count("prompt_tokens"),
                cache_hit=count("prompt_cache_hit_tokens"),cache_miss=count("prompt_cache_miss_tokens"),
                out_tokens=count("completion_tokens"),tokens=count("total_tokens"),
                vector_tokens=sum(e["usage"]["total_tokens"] for e in emb),
                est_cny=round(sum(cny(e) for e in chat),8),cold=round(sum(cny(e,True) for e in chat),8))


def analyse():
    rows=rows_and_scores()
    tables=[]
    for block in ("original","transfer"):
        group=population(rows,block)
        for arm,sub in group.items():
            def add(name,cat,b):
                tables.append(dict(population=block,arm=arm,level=name,category=cat,**overview(b)))
            add("all","all",sub)
            for cat in sorted({r["category"] for r in sub}):
                add("category",cat,[r for r in sub if r["category"]==cat])
            for label,fn in [("in_index",lambda r:r["requested"] and not r["absent"]),
                             ("absent",lambda r:r["absent"]),("unspecified",lambda r:not r["requested"])]:
                subset=[r for r in sub if fn(r)]
                if subset:
                    add("edition",label,subset)
    pairs=compare(rows)
    repeat,per=stability(rows)
    edge=diagnostics(rows)
    mechanisms_data=mechanisms(rows)
    stats=usage()
    by_key={}
    for arm in ("A1","A2"):
        for route in ("same_generation_input","both_local","changed_input_or_route"):
            group=[r for r in mechanisms_data if r["reference"]==arm and r["kind"]==route]
            by_key[arm+"_"+route]=dict(n=len(group),changed=sum(r["changed_status"] for r in group),
                answerable=sum(r["B3_complete"] is not None for r in group),
                B3_score=sum(r["B3_complete"] or 0 for r in group),
                other_score=sum(r["other_complete"] or 0 for r in group),
                B3_calls=sum(r["B3_called"] for r in group), other_calls=sum(r["other_called"] for r in group))
    probes={}
    for cond in ("gold","mixed","foil"):
        group=[r for r in rows if r["arm"]==cond]
        probes[cond]=dict(n=len(group),shown=sum(r["display"] for r in group),
            correct=sum(r["correct"] for r in group) if cond!="foil" else None,
            decline=sum(r["action"]=="refusal" for r in group),held=sum(r["held"] for r in group),
            raw=dict(Counter(r["raw_status"] for r in group)),
            gate_pass=sum(any(r["_stage"]["retrieved"]["gate_pass"]) for r in group))
    labels={name:"g%03d"%i for i,name in enumerate(sorted({r["cluster"] for r in rows}),1)}
    slots=[{k:v for k,v in r.items() if not k.startswith("_") and k!="cluster"} |
           {"group":labels[r["cluster"]]} for r in rows]
    overview_rows=[r for r in tables if r["level"]=="all"]
    require(len(rows)==744 and len(overview_rows)==8 and sum(r["called"] for r in rows)==stats["chats"],
            "Report population changed")
    require(abs(sum(r["chat_yuan"] for r in rows)-stats["est_cny"])<1e-7,"Cost totals differ")
    for name,table in [("slots",slots),("breakdown",tables),("paired",pairs),("repeat",per),
                       ("fixed_evidence",edge),("mechanisms",mechanisms_data)]:
        csv_out(name,table)
    summary=dict(version=VERSION, study=RUN, seal=hashed(HERE/"receipts/provisional.json"),
                 overview=overview_rows, paired=pairs, stability=repeat, stress=probes,
                 mechanisms=by_key, cost=stats)
    (TABLES/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+"\n",
                                        encoding="utf-8",newline="\n")
    print("First-slot analyses",len(slots),"paired contrasts",len(pairs),"score set",VERSION)
    return summary

if __name__=="__main__":
    analyse()
