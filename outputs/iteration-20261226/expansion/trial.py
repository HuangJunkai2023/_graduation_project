"""Supplement only. Run offline by default; no retry or substitution of a first response."""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime, timezone

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
from experiment import (BATCHES, RUN, MODEL, STORE, LOCK, ARMS, SYSTEM, canonical_hash,
                        read, hashed, require, once, load, for_execution, prepare, direct_payload)
from supplement import APIError, ModelClient, request_scope, source_for, pass_gate, build_prompt
from ocs_qa.pipeline import Pipeline
from ocs_qa.reader import check_for_display

FATAL = {"missing_key","invalid_endpoint","http_401","http_402","http_403","http_404","http_429",
         "invalid_embedding","embedding_dimension","index_not_ready"}


def result_path(job, attempt=1):
    return STORE / ("first" if attempt == 1 else f"recovery-{attempt}") / (job["id"]+".json")


def direct_check(raw):
    # D0 is held only for an unusable structure. No citation requirement or RAG checks.
    status, claims, missing = raw.get("status"), raw.get("claims"), raw.get("missing", "")
    if isinstance(claims,list) and all(isinstance(c,str) and c.strip() for c in claims) and isinstance(missing,str):
        if status in ("answered","partial") and claims:
            return dict(status=status, answer="\n".join(claims), missing=missing,
                        claims=[dict(text=t.strip(), citations=[]) for t in claims])
        if not claims and status in ("insufficient","clarify"):
            return dict(status={"insufficient":"insufficient_evidence","clarify":"clarify_context"}[status],
                        answer=missing, claims=[])
    return dict(status="invalid_response", error_code="direct_schema", claims=[], answer="")


def probe(db, item, arm, vectors):
    query = item["question"]
    ids = item["source_ids"]
    order = {"gold":[0], "mixed":[0,1] if int(item["question_id"][1:]) % 2 else [1,0],
             "foil":[1]}[arm]
    vec = vectors.embed([query])[0]
    lookup = {r["id"]:r for r in db.records()}
    sources = [dict(source_for(lookup[ids[i]], query, vec),source=k) for k,i in enumerate(order,1)]
    return dict(resolved_query=query, status="retrieval_only", question=query, sources=sources,
                assigned=order, gate_pass=[pass_gate(s,db.settings) for s in sources],
                mode="fixed", evidence_check=False, edition_filter=False, retrieved_sources=[])


def call(db, key, config, attempt, fingerprint, operation):
    """Record every dispatch exactly once, including failed and interrupted attempts."""
    stem = STORE / "requests" / f"{key}.{config}.{attempt}"
    stem.parent.mkdir(parents=True,exist_ok=True)
    path, mark, event = [stem.parent/(stem.name+s) for s in (".json",".started",".jsonl")]
    if path.exists():
        obj = read(path)
        require(obj["input_sha256"]==fingerprint and obj["run"]==hashed(LOCK) and
                read(event)==obj["event"], "Request or event identity mismatch")
        return obj
    require(not event.exists() and not mark.exists(), "Ambiguous previous dispatch; inspect before continuing")
    require(db.settings.chat_model == MODEL, "Only the frozen Flash alias is allowed")
    with mark.open("x",encoding="utf8") as f:
        f.write(datetime.now(timezone.utc).isoformat())
    client = ModelClient(db.settings, event_sink=event)
    obj = dict(run=hashed(LOCK), input_sha256=fingerprint, value=None, error_code=None)
    with request_scope(RUN, key, config, attempt) as ids:
        try:
            obj["value"] = operation(client)
        except APIError as exc:
            obj["error_code"] = exc.code
    obj["event"] = client.last_request_metadata
    require([obj["event"]["request_id"]]==ids and read(event)==obj["event"], "Receipt mismatch")
    once(path, obj)
    mark.unlink()
    return obj


class Vectors:
    """One live query embedding per distinct resolved input across all arms, including repeats."""
    def __init__(self, db, attempt):
        self.db, self.attempt, self.last = db, attempt, None
        self.waited = 0.

    def embed(self, texts):
        begin = time.perf_counter()
        try:
            return self.fetch(texts)
        finally:
            self.waited += (time.perf_counter()-begin)*1000

    def fetch(self, texts):
        require(len(texts)==1, "Expected one resolved query")
        tag = canonical_hash([self.db.settings.embedding_model,texts[0]])
        first = STORE/"requests"/(tag+".vector.1.json")
        factor = self.attempt if first.exists() and read(first)["error_code"] else 1
        obj = call(self.db,tag,"vector",factor,tag,lambda c:c.embed(texts))
        self.last = dict(tag=tag, attempt=factor, event=obj["event"])
        if obj["error_code"]:
            raise APIError(obj["error_code"], "No vector")
        require(len(obj["value"][0])==1024, "Incompatible query vector")
        return obj["value"]


class Inputs:
    def __init__(self, db, attempt):
        self.db = db
        self.attempt = attempt
        self.vectors = Vectors(db,attempt)
        self.pipe = Pipeline(db,self.vectors)
        self.pipe.retriever  # skip the one-off index build in warm latency
        self.run = hashed(LOCK)

    def stage(self, item, arm):
        key = item["question_id"]
        base = STORE/"inputs"/f"{key}.{arm}.json"
        pid = base
        if self.attempt > 1 and base.exists() and read(base)["retrieved"]["status"]=="api_error":
            pid = base.parent / f"{key}.{arm}.try{self.attempt}.json"
        if pid.exists():
            obj = read(pid)
            require(obj["run"]==self.run, "Stale input")
            return obj
        self.vectors.last = None
        self.vectors.waited = 0.
        start = time.perf_counter()
        prompt = None
        try:
            if arm == "D0":
                retrieved = dict(status="direct", sources=[], retrieved_sources=[], question=item["question"])
                prompt = direct_payload(item)
            elif arm in ARMS:
                mode, editions, gate = ARMS[arm]
                retrieved = self.pipe.answer(item["question"], history=item["history"], mode=mode,
                                             edition_filter=editions, evidence_check=gate, top_k=5, generate=False)
            else:
                retrieved = probe(self.db,item,arm,self.vectors)
        except APIError as exc:
            retrieved = dict(status="api_error", error_code=exc.code, sources=[], answer="", claims=[])
        if retrieved["status"] == "retrieval_only":
            prompt = (SYSTEM,build_prompt(item["question"],retrieved["resolved_query"],retrieved["sources"]))
        obj = dict(run=self.run,key=key,arm=arm,retrieved=retrieved,vector=self.vectors.last,
                   local_ms=round((time.perf_counter()-start)*1000-self.vectors.waited,3),prompt=prompt,
                   input_sha256=canonical_hash(prompt),file=pid.name)
        once(pid,obj)
        return obj


def execute(db, job, stage, attempt):
    retrieved, prompt = stage["retrieved"], stage["prompt"]
    start = time.perf_counter()
    raw, event = None, None
    if prompt:
        for doc in {s["document_id"] for s in retrieved["sources"]}:
            db.granted(doc)
        check_ms = (time.perf_counter()-start)*1000
        row = call(db,job["id"],"chat",attempt,stage["input_sha256"],lambda c:c.chat(*prompt))
        event = row["event"]
        start = time.perf_counter()
        if row["error_code"]:
            display = dict(status="api_error", error_code=row["error_code"], claims=[], answer="")
        else:
            raw, usage = row["value"]
            require(usage==event["usage"] and event["requested_model"]==MODEL, "Unexpected chat response")
            display = direct_check(raw) if job["arm"]=="D0" else check_for_display(
                raw,retrieved["sources"],retrieved["resolved_query"])
        check_ms += (time.perf_counter()-start)*1000
    else:
        display = {k:retrieved[k] for k in ("status","answer","claims","error_code") if k in retrieved}
        check_ms = 0.
    # Per-arm standalone estimate: add the shared embedding once. Deduplicate for actual API totals.
    chat_ms = event["elapsed_ms"] if event else 0.
    vec_ms = stage["vector"]["event"]["elapsed_ms"] if stage["vector"] else 0.
    local_ms = stage["local_ms"]
    # local_ms excludes all embedding client work, including file reads (measured in stage).
    record = dict(**job, attempt=attempt, run=stage["run"], input_file=stage["file"],
                  stage_sha256=canonical_hash(stage), input_sha256=stage["input_sha256"],
                  event=event, raw=raw, display=display,
                  timing=dict(local_ms=local_ms, vector_ms=vec_ms, retrieval_ms=round(local_ms+vec_ms,3),
                              generation_ms=chat_ms, checks_ms=round(check_ms,3),
                              total_ms=round(local_ms+vec_ms+chat_ms+check_ms,3)))
    once(result_path(job,attempt),record)
    return display.get("error_code")


def pending(plan, batch, attempt):
    jobs = []
    for job in plan["jobs"]:
        if job["batch"]!=batch:
            continue
        if attempt > 1:
            prior = result_path(job,attempt-1)
            if not prior.is_file() or read(prior)["display"]["status"] != "api_error":
                continue
        if result_path(job,attempt).exists():
            saved = read(result_path(job,attempt))
            require(saved["run"]==hashed(LOCK) and all(saved[k]==v for k,v in job.items()) and
                    saved["attempt"]==attempt, "First response identity mismatch")
            continue
        jobs.append(job)
    return jobs


def run(args):
    require(1 <= args.workers <= 12 and 1 <= args.attempt <= 3 and args.limit>=0, "Invalid bounds")
    plan = load()
    jobs = pending(plan,args.batch,args.attempt)
    print(args.batch, "pending",len(jobs),"attempt",args.attempt,flush=True)
    if not jobs or not args.live:
        return
    if args.limit:
        jobs = jobs[:args.limit]
    db, plan = for_execution()
    info = {q["question_id"]:q for q in plan["items"]}
    inputs = Inputs(db,args.attempt)
    if args.batch == "repeat":
        require(not pending(plan,"core",1), "Round one incomplete")
    count, errors = 0, []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        active = set()
        todo = iter(jobs)
        while True:
            while len(active)<args.workers and not errors:
                job = next(todo,None)
                if not job:
                    break
                item = info[job["question_id"]]
                stage = inputs.stage(item, job["arm"])
                if job["rep"]>1:
                    prior = read(result_path(dict(id=f"{job['question_id']}.{job['arm']}.1")))
                    require(prior["stage_sha256"]==canonical_hash(stage), "Repeat prompt/evidence changed")
                active.add(executor.submit(execute,db,job,stage,args.attempt))
            if not active:
                break
            done, active = wait(active,return_when=FIRST_COMPLETED)
            for future in done:
                err = future.result()
                if err in FATAL:
                    errors.append(err)
                count += 1
                if count%20==0 or count==len(jobs):
                    print(args.batch,count,"/",len(jobs),flush=True)
        require(not errors, "Stopped dispatch: "+",".join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare","freeze","run","resume","grade","analyse","export"))
    parser.add_argument("--batch", choices=BATCHES, default="core")
    parser.add_argument("--live", action="store_true", help="enable paid requests on run or resume only")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--attempt", type=int, default=1)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    if args.action in ("prepare","freeze"):
        prepare(freeze=args.action=="freeze")
    elif args.action in ("run","resume"):
        run(args)
    elif args.action=="grade":
        from adjudication import make_queue
        make_queue()
    elif args.action=="analyse":
        from results import analyse
        analyse()
    else:
        from publish import export
        export()


if __name__=="__main__":
    main()
