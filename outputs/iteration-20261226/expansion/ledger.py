"""Cross-check local evidence, dispatch, telemetry and content before publishing hashes."""
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse

from experiment import (HERE, STORE, LOCK, ARMS, MODEL, RUN, BATCHES, SYSTEM,
                        canonical_hash, read, hashed, require, once, load, for_execution, direct_payload)
from trial import result_path, direct_check, probe
from supplement import build_prompt, Cache
from ocs_qa.reader import check_for_display
from ocs_qa.pipeline import Pipeline


def cny(event, cold=False):
    if not event or event["endpoint"]!="/chat/completions":
        return 0.
    u = event["usage"]
    if not u:
        return None
    hit = u.get("prompt_cache_hit_tokens")
    miss = u.get("prompt_cache_miss_tokens")
    require(type(hit)==type(miss)==int and hit+miss==u["prompt_tokens"] and
            hit+miss+u["completion_tokens"]==u["total_tokens"],"Unreconciled token counts")
    local = datetime.fromisoformat(event["created_at"]).astimezone(timezone(timedelta(hours=8)))
    require(local.weekday()>=5,"Recheck non-weekend rates before accounting")
    return ((hit if cold else 0.02*hit)+miss+4*u["completion_tokens"])/1e6


def accounts():
    receipts = {}
    for path in sorted((STORE/"requests").glob("*.json")):
        obj = read(path)
        event = obj["event"]
        require(event==read(path.with_suffix(".jsonl")) and event["request_id"] not in receipts, "Duplicate event")
        receipts[event["request_id"]] = event
    return receipts


def verify_request(event, sha, key, kind, attempt, identity, payload):
    path = STORE/"requests"/f"{key}.{kind}.{attempt}.json"
    raw = read(path)
    require(raw["run"]==identity and raw["input_sha256"]==sha and event==raw["event"] and
            read(path.with_suffix(".jsonl"))==event and not path.with_suffix(".started").exists(), "Invalid receipt")
    require(event["run_id"]==RUN and event["question_id"]==key and event["configuration"]==kind
            and event["attempt_id"]==attempt, "Incorrect scope")
    vector = kind=="vector"
    model = "BAAI/bge-m3" if vector else MODEL
    endpoint = "/embeddings" if vector else "/chat/completions"
    require(event["requested_model"]==model and event["endpoint"]==endpoint and
            event["error_code"]==raw["error_code"],"Unexpected model or error")
    if event["error_code"]:
        require(raw["value"] is None and payload is None,"Failed request has result")
    else:
        require(event["http_status"]==200 and event["returned_model"]==model,"Model/date drift")
        if vector:
            require(len(raw["value"][0])==1024,"Vector length drift")
        else:
            require(raw["value"]==[payload,event["usage"]],"Result drift")
            cny(event)
    return raw["value"]


def verify_retrieval(replayed, archived, counter):
    """Check every field. Bound tolerances strictly to score fields affected by summation."""
    left, right = dict(replayed),dict(archived)
    for name in ("sources","retrieved_sources"):
        if name not in left and name not in right:
            continue
        a,b = left.pop(name),right.pop(name)
        require([s["id"] for s in a]==[s["id"] for s in b],"Retrieved IDs or rank changed")
        for x,y in zip(a,b):
            source,record = dict(x),dict(y)
            for k in ("bm25_score","bm25_normalized","dense_normalized","score","vector_score"):
                if k not in source and k not in record:
                    continue
                u,v = source.pop(k),record.pop(k)
                if u!=v:
                    require(u is not None and v is not None and abs(u-v)<=1e-12,"Numerical score drift")
                    counter[k]+=1
                    counter["max_diff"]=max(counter["max_diff"],abs(u-v))
            require(source==record,"Source content, gate data or citations changed")
    require(left==right,"Other stage differences")


def audit(batch=None, replay=False):
    counter = Counter()
    if replay:
        db, plan = for_execution()
        cache = Cache()
        pipe = Pipeline(db,cache)
    else:
        plan = load()
    qmap = {r["question_id"]:r for r in plan["items"]}
    stages, vectors, ids, hashes, runs = {}, {}, set(), {}, []
    identity = hashed(LOCK)
    for job in plan["jobs"]:
        if batch and batch!=job["batch"]:
            continue
        name, key, arm = job["id"],job["question_id"],job["arm"]
        record = read(result_path(job))
        require(all(record[k]==v for k,v in job.items()) and record["run"]==identity and
                record["attempt"]==1 and record["input_file"]==key+"."+arm+".json","First identity drift")
        h = record["input_file"]
        item = qmap[key]
        if h not in stages:
            obj = read(STORE/"inputs"/h)
            res, prompt, vec = obj["retrieved"],obj["prompt"],obj["vector"]
            require(obj["file"]==h and obj["key"]==key and obj["arm"]==arm and obj["run"]==identity,
                    "Changed stage")
            if vec and vec["tag"] not in vectors:
                tag = canonical_hash([plan["info"]["settings"]["embedding_model"],res["resolved_query"]])
                require(tag==vec["tag"] and vec["attempt"]==1,"Vector tag drift")
                vectors[tag] = verify_request(vec["event"],tag,tag,"vector",1,identity,None)
            if replay:
                if vec:
                    cache.vectors[res["resolved_query"]] = vectors[vec["tag"]][0]
                if arm in ARMS:
                    mode, edition, gate = ARMS[arm]
                    ref = pipe.answer(item["question"],history=item["history"],mode=mode,top_k=5,generate=False,
                                      evidence_check=gate,edition_filter=edition)
                    ref.pop("timings")
                    verify_retrieval(ref,{k:v for k,v in res.items() if k!="timings"},counter)
                elif arm!="D0":
                    verify_retrieval(probe(db,item,arm,cache),res,counter)
            expected = direct_payload(item) if arm=="D0" else (
                (SYSTEM,build_prompt(item["question"],res["resolved_query"],res["sources"]))
                if res["status"]=="retrieval_only" else None)
            require(canonical_hash(expected)==canonical_hash(prompt)==obj["input_sha256"],"Unplanned prompt")
            stages[h] = obj
        stage = stages[h]
        res, prompt, vec = stage["retrieved"],stage["prompt"],stage["vector"]
        require(record["stage_sha256"]==canonical_hash(stage) and record["input_sha256"]==stage["input_sha256"],
                "Input identity drift")
        event, raw, answer = record["event"],record["raw"],record["display"]
        require(bool(prompt)==bool(event) and (arm!="D0" or (not res["sources"] and not vec)), "Missing dispatch")
        if event:
            require(event["request_id"] not in ids,"Reused chat")
            ids.add(event["request_id"])
            verify_request(event,stage["input_sha256"],name,"chat",1,identity,raw)
            if not event["error_code"]:
                final = direct_check(raw) if arm=="D0" else check_for_display(raw,res["sources"],res["resolved_query"])
                require(final==answer,"Post-check mismatch")
            else:
                require(answer["status"]=="api_error" and answer["error_code"]==event["error_code"],"Lost error")
        else:
            require(not raw and res["status"]==answer["status"] and not answer.get("claims"),"Unexpected display")
        t = record["timing"]
        require(all(x>=0 for x in t.values()) and
                abs(t["total_ms"]-t["retrieval_ms"]-t["generation_ms"]-t["checks_ms"])<0.01,"Timing error")
        hashes[name]=canonical_hash(record)
        runs.append((record,item,stage))
    require(len(hashes)==(BATCHES[batch] if batch else sum(BATCHES.values())),"Incomplete run")
    if not batch:
        events = accounts()
        require(ids | {o["vector"]["event"]["request_id"] for o in stages.values() if o["vector"]} ==
                {k for k,v in events.items() if v["attempt_id"]==1},"Unattributed requests")
        req = STORE/"requests"
        require(not list(req.glob("*.started")) and len(list(req.glob("*.jsonl")))==len(events),"Unresolved request")
    summary = dict(study=RUN,run_sha256=identity,batch=batch or "all",slots=len(runs),calls=len(ids),
                   distinct_vectors_referenced=len(vectors),records_sha256=canonical_hash(hashes),
                   inputs_sha256=canonical_hash({k:canonical_hash(v) for k,v in stages.items()}),
                   status=dict(Counter(t["display"]["status"] for t,_,_ in runs)),
                   tokens=sum(t["event"]["usage"].get("total_tokens",0) for t,_,_ in runs if t["event"]),
                   estimated_yuan=round(sum(cny(t["event"]) or 0 for t,_,_ in runs),8),
                   unpriced_calls=sum(cny(t["event"]) is None for t,_,_ in runs))
    if replay:
        print("Score-only differences",dict(counter))
    return summary, runs


def load_runs():
    audit_info, runs = audit()
    require(audit_info==read(HERE/"receipts"/"all.json"), "Different from registered first results")
    return runs


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--batch",choices=BATCHES)
    p.add_argument("--replay",action="store_true")
    args = p.parse_args()
    summary,_ = audit(args.batch,args.replay)
    if not args.batch:
        require(args.replay,"Full seal requires offline replay")
    once(HERE/"receipts"/((args.batch or "all")+".json"),summary)
    print(summary)
