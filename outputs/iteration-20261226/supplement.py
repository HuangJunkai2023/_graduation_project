"""Plan, run and audit the isolated post-hoc diagnostic. No mutable corpus or real grading."""
from contextlib import closing, contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from collections import Counter
import argparse
import json
import os
import sys
import time
import platform
import numpy as np
from design import APP, ROOT, HERE, FREEZE, DATA, SOURCE, RUN, PRIVATE, queries, scenarios, version_reserve

sys.path.insert(0, str(APP))
from ocs_qa.config import Settings
from ocs_qa.api import ModelClient, APIError, request_scope
from ocs_qa.grounding import SYSTEM, build_prompt, validate_response, validate_archive_response
from ocs_qa.preprocessing import lexical_coverage, preprocessing_identity
from ocs_qa.documents import standards
from ocs_qa.protection import read_db, DEMO
from ocs_qa.retrieval import Retriever
from ocs_qa.store import Store
from ocs_qa.study import canonical_hash, corpus_fingerprint, vector_fingerprint, load_questions


PLAN = HERE / "checks/supplement-plan.json"
SUMMARY = HERE / "checks/supplement-results.json"
EVENTS = PRIVATE / "events.jsonl"
MODES = ("bm25", "dense", "hybrid")


def require(test, why):
    if not test:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def hashed(path):
    return sha256(path.read_bytes()).hexdigest()


def once(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(canonical_hash(read(path)) == canonical_hash(value), f"Immutable result mismatch: {path.name}")
        return
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


class Index(Store):
    """Always open the November database in SQLite's read-only mode."""
    def __init__(self):
        self.lock = read(FREEZE / "manifest.json")
        cfg = Settings.load(DATA / "kb.sqlite3")
        settings = self.lock["config"]
        require(settings["chat_url"] == "https://api.deepseek.com" and settings["chat_model"] == "deepseek-flash"
                and settings["embedding_url"] == "https://api.siliconflow.cn/v1"
                and settings["embedding_model"] == "BAAI/bge-m3", "Unexpected model identity")
        require(cfg.chat_url == settings["chat_url"] and cfg.embedding_url == settings["embedding_url"],
                "Account endpoint changed")
        self.settings = replace(cfg, **settings)
        self.rows = None

    @contextmanager
    def connect(self):
        with closing(read_db(self.settings.db_path)) as db:
            yield db

    def records(self):
        if self.rows is None:
            self.rows = super().records()
        return self.rows

    def lookup(self, prefix, standard):
        found = [r for r in self.records() if r["id"].startswith(prefix)]
        require(len(found) == 1 and found[0]["document"]["standard"] == standard, "Ambiguous source anchor")
        return found[0]

    def granted(self, doc_id):
        grant = read(ROOT / "outputs/research/corpus/manifest.json")["permission_declaration"]
        require(grant["external_text_processing_allowed"] and grant["allowed_for_project"],
                "No external grant in the project manifest")
        for path in [self.settings.db_path] + ([DEMO] if DEMO.exists() else []):
            with closing(read_db(path)) as db:
                raw = db.execute("SELECT payload FROM documents WHERE id=?", (doc_id,)).fetchone()
                require(raw and json.loads(raw[0]).get("allow_cloud") is True, "Current cloud approval missing")
        require(hashed(Path(next(d["path"] for d in self.documents() if d["id"] == doc_id))) == doc_id,
                "Source content changed")


def design(db):
    questions, gate, reserve = list(queries()), list(scenarios()), version_reserve()
    require(len(set(r["query"] for r in questions)) == 48 and len(gate) == len(reserve) == 8, "Plan size")
    require(db.lock["corpus_sha256"] == corpus_fingerprint(db) and
            db.lock["vectors_sha256"] == vector_fingerprint(db), "Corpus or vector drift")
    require(db.counts() == (3341,3341) and len(db.documents()) == 25, "Index size")
    for d in db.documents():
        require(hashed(Path(d["path"])) == d["id"], "Changed document")
    for r in questions:
        links = [db.lookup(prefix, r["doc"]) for prefix in r["targets"]]
        require(all(c["location"] == r["location"] for c in links), "Changed locator")
        r["targets"] = [c["id"] for c in links]
        expected = [(r["doc"], links[0]["document"]["year"])] if r["scoped"] else []
        require(list(standards(r["query"])) == expected, f"Scope mismatch {r['id']}")
    for g in gate:
        c = db.lookup(g["source"], g["doc"])
        require(c["document"].get("allow_cloud") and c["vector_identity"] == db.settings.embedding_identity,
                "Permission or vector identity")
        g["source"] = c["id"]
        g["location"] = c["location"]
        require(list(standards(g["query"])) == [(g["doc"], c["document"]["year"])], "Evidence scope")
    code = [HERE/name for name in ("design.py","supplement.py","PROTOCOL.md")] + [
        APP/"ocs_qa"/(name+".py") for name in
        ("api","retrieval","grounding","quantities","documents","preprocessing","config","store","study")]
    return dict(run_id=RUN, freeze=canonical_hash(db.lock), frozen_settings=db.lock["config"],
                code={str(p.relative_to(ROOT).as_posix()): sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                      for p in code}, system_sha256=sha256(SYSTEM.encode()).hexdigest(),
                corpus=db.lock["corpus_sha256"], vectors=db.lock["vectors_sha256"],
                environment=dict(python=platform.python_version(), numpy=np.__version__, httpx=version("httpx"),
                                 preprocessing=preprocessing_identity()),
                queries=questions, gate=gate, version_reserve=reserve, version_status="blocked_scan_only",
                version_result_sha256=hashed(SOURCE/"clause_result.json"))


def request(key, config, endpoint, operation, live):
    path = PRIVATE / "receipts" / (key + "-" + endpoint + ".json")
    mark = path.with_suffix(".pending")
    if path.exists():
        saved = read(path)
        require(saved["key"] == key and saved["configuration"] == config
                and saved["plan"] == hashed(PLAN), "Request identity mismatch")
        return saved
    require(live, "No offline receipt for " + key + " " + endpoint)
    path.parent.mkdir(parents=True, exist_ok=True)
    with mark.open("x", encoding="utf-8") as handle:
        handle.write(datetime.now(timezone.utc).isoformat())
    record = dict(plan=hashed(PLAN), key=key, endpoint=endpoint, configuration=config,
                  status="completed", response=None)
    with request_scope(RUN, key, config, 1) as ids:
        try:
            record["response"] = operation()
        except APIError as exc:
            record.update(status="failed", error_code=exc.code)
    record["request_ids"] = ids
    once(path, record)
    mark.unlink()
    return record


class Cache:
    def __init__(self):
        self.vectors = {}

    def embed(self, texts):
        return [self.vectors[t] for t in texts]


def source_for(record, query, query_vector):
    """Evaluate a supplied candidate, without retrieving a replacement."""
    source = {k:v for k,v in record.items() if k not in ("vector","vector_identity")}
    a, b = np.asarray(record["vector"]), np.asarray(query_vector)
    require(a.shape == b.shape == (1024,), "Query or source dimensions changed")
    return {**source, "source":1, "vector_score":float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))),
            "lexical_coverage":lexical_coverage(query,record["text"])}


def pass_gate(s, settings):
    return s["lexical_coverage"] >= settings.min_coverage or s["vector_score"] >= settings.min_cosine


def one_rank(ret, row, vec, cache):
    answers = []
    if vec is not None:
        cache.vectors[row["query"]] = vec
    for mode in MODES:
        if mode != "bm25" and vec is None:
            answers.append(dict(mode=mode, rank=None, status="api_error", top=[]))
            continue
        hits = ret.search(row["query"], mode=mode, top_k=5)
        top = [s["id"] for s in hits["sources"]]
        rank = next((i for i, idx in enumerate(top,1) if idx in row["targets"]), 0)
        answers.append(dict(mode=mode, rank=rank, status=hits["status"], top=top))
    return answers


def one_gate(db, row, vec, client, live):
    if vec is None:
        return dict(id=row["id"], status="embedding_error")
    raw = db.lookup(row["source"],row["doc"])
    s = source_for(raw, row["query"], vec)
    q = row["query"]
    prompt = build_prompt(q, q, [s])
    admitted = pass_gate(s, db.settings)
    cfg = "B3+A2" if admitted else "A2"

    def generate():
        db.granted(s["document_id"])
        return client.chat(SYSTEM, prompt)[0]

    rec = request(row["id"], cfg, "chat", generate, live)
    out = dict(id=row["id"], risk=row["risk"], intended_sufficient=row["sufficient"],
               coverage=s["lexical_coverage"], cosine=s["vector_score"], gate_kept=admitted,
               shared_draft=admitted, prompt_sha256=sha256(prompt.encode()).hexdigest(),
               status=rec["status"], request_id=rec["request_ids"][0])
    if rec["status"] == "completed":
        draft = rec["response"]
        archive = validate_archive_response(draft,[s])
        current = validate_response(draft,[s],q)
        out.update(model_action=draft.get("status") if draft.get("status") in ("answered","partial","insufficient")
                   else "other", archived_validator=archive["status"], display=current["status"],
                   reason=current.get("error_code"), claims=len(current.get("claims",[])))
    out["A2"] = out.get("display","api_error")
    out["B3"] = out["A2"] if admitted else "gate_stop"
    return out


def metrics(rank_rows, items):
    meta = {r["id"]:r for r in items}
    def summary(subset):
        cells = {}
        for mode in MODES:
            ranks = [r["rank"] for r in subset if r["mode"] == mode]
            valid = [r for r in ranks if r is not None]
            cells[mode] = dict(n=len(ranks), failed=len(ranks)-len(valid),
                               hits=sum(bool(r) for r in valid),
                               mrr5=round(sum(1/r for r in valid if r)/len(valid),6) if valid else None)
        return cells

    groups = {"all": summary(rank_rows)}
    for scope in (True,False):
        for style in ("technical","plain"):
            key = ("named" if scope else "open")+"-"+style
            groups[key] = summary([r for r in rank_rows if meta[r["id"]]["scoped"] == scope
                                   and meta[r["id"]]["style"] == style])
    for doc in sorted({item["doc"] for item in items}):
        groups[doc] = summary([r for r in rank_rows if meta[r["id"]]["doc"] == doc])
    return groups


def check_events(events, receipts):
    by_id = {e["request_id"]:e for e in events}
    require(len(events) == len(by_id) == len(receipts), "Request counts disagree")
    mapped = []
    for raw in receipts:
        item = read(raw)
        require(len(item["request_ids"]) == 1, "Missing or duplicated call for attempt")
        e = by_id[item["request_ids"][0]]
        mapped.append(e["request_id"])
        require(e["configuration"] == item["configuration"] and e["question_id"] == item["key"]
                and e["attempt_id"] == 1 and e["run_id"] == RUN, "Invalid call mapping")
        require((e.get("error_code") is None) == (item["status"] == "completed"), "Status mismatch")
        if item["status"] == "completed":
            expected = "BAAI/bge-m3" if item["endpoint"] == "embed" else "deepseek-flash"
            require(e["requested_model"] == expected and e["returned_model"] == expected, "Returned model changed")
    require(len(set(mapped)) == len(receipts), "Reused event id")
    totals = {}
    for endpoint in ("/embeddings","/chat/completions"):
        group = [e for e in events if e["endpoint"] == endpoint]
        tokens = Counter()
        for e in group:
            tokens.update(e["usage"])
        totals[endpoint] = dict(requests=len(group), errors=sum(bool(e.get("error_code")) for e in group),
                                model_counts=dict(Counter(e["returned_model"] or "unknown" for e in group)),
                                milliseconds=round(sum(e["elapsed_ms"] for e in group),2), tokens=dict(tokens))
    return totals


def execute(db, plan, live):
    client = ModelClient(db.settings, event_sink=EVENTS)
    cache = Cache()
    ret = Retriever(db,cache)
    ranks, gate_rows = [], []
    require(live or EVENTS.exists(), "Offline check requires the private receipts")
    for i, row in enumerate(plan["queries"] + plan["gate"],1):
        is_rank = "fact" in row
        if live:
            db.granted(db.lookup(row["targets"][0] if is_rank else row["source"],row["doc"])["document_id"])
        rec = request(row["id"], "Dense+Hybrid" if is_rank else "B3+A2", "embed",
                      lambda: client.embed([row["query"]])[0], live)
        vec = rec["response"]
        if is_rank:
            result = one_rank(ret,row,vec,cache)
            ranks.extend(dict(id=row["id"], mode=x["mode"], rank=x["rank"], status=x["status"]) for x in result)
        else:
            result = one_gate(db,row,vec,client,live)
            gate_rows.append(result)
        once(PRIVATE/"decisions"/(row["id"]+".json"), result)
        if i % 8 == 0:
            print(f"Verified {i}/56 scenarios", flush=True)
    receipts = sorted((PRIVATE/"receipts").glob("*.json"))
    logs = load_questions(EVENTS)
    usage = check_events(logs,receipts)
    require(len(ranks) == 144 and len(gate_rows) == 8, "Diagnostic sizes")
    answer = dict(run_id=RUN, plan_sha256=hashed(PLAN), scope="Post-hoc diagnostic, separate from primary 400.",
                  metrics=metrics(ranks,plan["queries"]), ranks=ranks, evidence=gate_rows, usage=usage,
                  started=logs[0]["created_at"], last_request=logs[-1]["created_at"],
                  trace_sha256=hashed(EVENTS), raw_sha256={r.stem: hashed(r) for r in receipts},
                  decisions_sha256={path.stem: hashed(path) for path in sorted((PRIVATE/"decisions").glob("*.json"))})
    once(SUMMARY, answer)
    print("A",answer["metrics"]["all"])
    print("C",[(x["id"],x.get("B3"),x.get("A2")) for x in gate_rows])
    print("Usage",usage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("lock","run","verify"))
    args = parser.parse_args()
    db = Index()
    plan = design(db)
    if args.action == "lock":
        once(PLAN, plan)
        print("Locked",hashed(PLAN),"queries",len(plan["queries"]),"control",len(plan["gate"]))
        return
    require(read(PLAN) == plan, "No matching plan. Do not overwrite the lock.")
    execute(db,plan,args.action == "run")


if __name__ == "__main__":
    main()
