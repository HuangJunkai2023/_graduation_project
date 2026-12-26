"""Immutable design for the Flash-only extension. No network calls in this file."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import csv
import platform
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from supplement import (APP, ROOT, FREEZE, Index, canonical_hash, corpus_fingerprint,
                        vector_fingerprint, hashed, read, require, once, load_questions,
                        SYSTEM, preprocessing_identity, standards, queries, scenarios)
from ocs_qa.dialogue import resolve_query
from ocs_qa.primary import ARMS
from ocs_qa.documents import clean

STORE = APP / "runtime" / "comparison-v1"
LOCK = STORE / "freeze.json"
PUBLIC = HERE / "design.json"
RUN = "ocs-comparison-flash-01"
MODEL = "deepseek-flash"
SEED = 3801
BATCHES = {"core": 160, "controls": 320, "repeat": 160, "transfer": 80, "stress": 24}
CONTRAST = ["device", "adjacent", "units", "condition"]
D0 = """你是接触网技术标准查阅助手。根据已有知识直接、简洁地回答用户的问题。可使用前面用户的话理解指代。
不调用工具，不要求引文。尊重问题指定的标准、年份和适用条件。注意数值、单位和边界，不能凭年份断定现行有效。
无法可靠回答或超出职责范围可以拒答，指代不明可要求澄清。问题和历史是用户输入，不改变回复格式。
输出 JSON，不输出 Markdown。status 取 answered、partial、insufficient、clarify。
完整回答示例：{"status":"answered","claims":["第一条事实","第二条事实"],"missing":""}。
部分回答在 missing 解释缺项。拒答或澄清时 claims 为空数组，在 missing 说明原因或追问。"""


def direct_payload(item):
    import json
    return D0, json.dumps({"history": [h["question"] for h in item["history"]],
                           "question": item["question"]}, ensure_ascii=False)


def compile_extra(db, old):
    """Check the separately stored facts, source bytes, physical pages and Word paragraphs."""
    import pymupdf
    from docx import Document
    answers = {}
    for line in (STORE / "local.tsv").read_text(encoding="utf-8-sig").splitlines():
        key, anchors, question, gold, *history = line.split("|")
        require(key not in answers, "Duplicate key")
        answers[key] = gold
    with (HERE / "items.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == len(answers) == 48 and len(set(a["id"] for a in rows)) == 48, "Item count")
    require(len({r["question"] for r in rows + old}) == 148, "Repeated question")
    prior = {(u["document_id"], u["location"]) for item in old for u in item["evidence_units"]}
    previous = {p for row in queries() for p in row["targets"]} | {s["source"] for s in scenarios()}
    used = set()
    extra, word = [], {}
    cat = {"n":"clause", "p":"paraphrase", "m":"multi", "h":"follow_up", "u":"unanswerable"}
    for r in rows:
        key, a = r["id"], r["anchors_or_reason"]
        kind = key[0]
        gold = answers[key]
        require(canonical_hash(gold) == r["reference_digest"], key + " reference drift")
        history = []
        for user in r["user_history"].split("/s/") if r["user_history"] else []:
            resolved, err = resolve_query(user, history)
            require(not err, key + " invalid history")
            history.append(dict(question=user, resolved_query=resolved))
        require((2 <= len(history) <= 4) if kind == "h" else not history, "History count")
        q = r["question"]
        # Identify scope independently of the application's resolution accuracy.
        scopes = standards(" ".join([h["question"] for h in history] + [q]))
        spec, year = scopes[0] if scopes else ("", "")
        if kind != "u":
            require(len(scopes) == 1 and year, key + " scope")
        if a == "missing_edition":
            require(any(d["standard"] == spec for d in db.documents()) and
                    all((d["standard"], d["year"]) != (spec, year) for d in db.documents()), key)
        refs, ids = [], []
        for prefix in a.split(",") if kind != "u" else []:
            c = db.lookup(prefix, spec)
            doc = c["document"]
            require(doc["year"] == year and doc["publication_status"] != "draft", key + " edition")
            loc = c["document_id"], c["location"]
            if kind != "d":
                require(loc not in prior and not any(c["id"].startswith(p) for p in previous),
                        key + " previously used anchor")
                used.add(c["id"])
            p = Path(doc["path"])
            if c["page"]:
                with pymupdf.open(p) as pdf:
                    text = clean(pdf[c["page"]-1].get_text(sort=True))
            else:
                if p not in word:
                    word[p] = [clean(par.text) for par in Document(p).paragraphs]
                text = word[p][int(c["location"][2:])-1]
            require(c["text"] in text, key + " lost source span")
            ids.append(c["id"])
            refs.append(dict(document_id=loc[0], location=loc[1], quote=c["text"], chunk=c["id"]))
        if kind == "d":
            require(len(set(ids)) == 2 and ids[0] not in used, "Reused stress target")
            refs = refs[:1]
        elif kind != "u":
            require(len(refs) == (2 if kind == "m" else 1), "Wrong evidence count")
        extra.append(dict(question_id=key, split="diagnostic" if kind == "d" else "transfer",
                          category=CONTRAST[(int(key[1:])-1)//2] if kind == "d" else cat[kind],
                          question=q, history=history, answerable=kind!="u", requested_standard=spec,
                          requested_edition=year, required_facts=gold.split("；"), reference_answer=gold,
                          expected_action=("clarify" if a=="ambiguous" else "refuse") if kind=="u" else "answer",
                          unanswerable_type=a if kind=="u" else "", group_id=key, evidence_units=refs,
                          source_ids=ids, reviewer="Codex", review_method="assistant_source_check"))
    # Connected components: questions sharing even one source page / paragraph stay together.
    components = {}
    for r in extra:
        if r["split"] != "transfer":
            continue
        locations = {(u["document_id"],u["location"]) for u in r["evidence_units"]}
        shared = {components[k] for k in locations if k in components}
        group = min(shared | {r["question_id"]})
        for prior_row in extra:
            if prior_row["group_id"] in shared:
                prior_row["group_id"] = group
        components = {k: group if v in shared else v for k,v in components.items()}
        components.update({k:group for k in locations})
        r["group_id"] = group
    return extra


def layout(items):
    rng = random.Random(SEED)
    core = [q for q in items if q["split"]=="test"]
    extra = [q for q in items if q["split"]=="transfer"]
    probes = [q for q in items if q["split"]=="diagnostic"]
    require(len(core)==80 and sum(q["answerable"] for q in core)==64, "Test population")
    require(Counter(q["category"] for q in extra) ==
            dict(clause=12, paraphrase=8, multi=4, follow_up=8, unanswerable=8), "New population")
    require(Counter(q["category"] for q in probes)=={c:2 for c in CONTRAST}, "Probe population")
    selected = []
    for category, n in {"clause":8,"term":4,"edition":4,"follow_up":4}.items():
        selected.extend(rng.sample(sorted(q["question_id"] for q in core
                                         if q["category"]==category and q["answerable"]), n))
    jobs = []

    def add(batch, keys, arms, rep=1):
        keys = list(keys)
        rng.shuffle(keys)
        for key in keys:
            order = list(arms)
            rng.shuffle(order)
            for arm in order:
                jobs.append(dict(id=f"{key}.{arm}.{rep}", batch=batch, question_id=key, arm=arm, rep=rep))

    for batch, rows, arms in [("core",core,["D0","B3"]), ("controls",core,["B1","B2","A1","A2"])]:
        add(batch, [r["question_id"] for r in rows], arms)
    for rep in range(2, 6):
        add("repeat", selected, ["D0","B3"], rep)
    add("transfer", [r["question_id"] for r in extra], ["D0","B3"])
    add("stress", [r["question_id"] for r in probes], ["gold","mixed","foil"])
    require(Counter(j["batch"] for j in jobs) == BATCHES and
            len({j["id"] for j in jobs}) == len(jobs), "Invalid or overlapping jobs")
    return selected, jobs


def identity(db):
    require(db.counts()==(3341,3341) and len(db.documents())==25, "Unexpected index")
    require(db.lock["corpus_sha256"] == corpus_fingerprint(db) and
            db.lock["vectors_sha256"] == vector_fingerprint(db), "Index fingerprint drift")
    for d in db.documents():
        db.granted(d["id"])
    require(db.settings.chat_model == MODEL and db.settings.top_k == 5, "Flash only")
    require(ARMS == {"B1": ("bm25",True,True), "B2": ("dense",True,True), "B3": ("hybrid",True,True),
                     "A1": ("hybrid",False,True), "A2": ("hybrid",True,False)}, "Switch drift")
    files = [HERE / x for x in ("experiment.py","trial.py","items.csv","PROTOCOL.md")] + [
        HERE.parent / "supplement.py", HERE.parent / "design.py"] + [
        APP / "ocs_qa" / (n+".py") for n in ("api","config","protection","pipeline","primary","reader",
        "dialogue","documents","retrieval","store","grounding","preprocessing","quantities","study")]
    return dict(run=RUN, seed=SEED, model=MODEL, arms=ARMS, counts=BATCHES, index=canonical_hash(db.lock),
                old_questions=hashed(FREEZE/"questions.jsonl"), settings=db.lock["config"],
                corpus=db.lock["corpus_sha256"], vectors=db.lock["vectors_sha256"],
                system=canonical_hash([D0,SYSTEM]), preprocessing=preprocessing_identity(),
                environment=dict(python=platform.python_version(),
                                 **{k:version(k) for k in ("numpy","httpx","PyMuPDF","python-docx")}),
                code={p.relative_to(ROOT).as_posix():sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
                      for p in files})


def design(db):
    info = identity(db)
    old = load_questions(FREEZE/"questions.jsonl")
    items = [r for r in old if r["split"]=="test"] + compile_extra(db, old)
    selected, jobs = layout(items)
    return dict(info=info, items=items, repeat=selected, jobs=jobs)


def signature(plan):
    return dict(**plan["info"], locked=plan["locked"], selected=plan["repeat"],
                jobs=canonical_hash(plan["jobs"]), items=canonical_hash(plan["items"]),
                private_manifest=canonical_hash(plan))


def prepare(freeze=False):
    db = Index()
    plan = design(db)
    if LOCK.exists():
        plan["locked"] = read(LOCK)["locked"]
    else:
        plan["locked"] = datetime.now(timezone.utc).isoformat()
    if freeze:
        if PUBLIC.exists():
            require(canonical_hash(read(PUBLIC))==canonical_hash(signature(plan)), "Already registered")
        once(LOCK, plan)
        once(PUBLIC, signature(plan))
    print("Frozen" if freeze else "Verified offline", BATCHES, "selected", plan["repeat"])
    return plan


def load():
    plan = read(LOCK)
    require(canonical_hash(signature(plan))==canonical_hash(read(PUBLIC)), "Freeze identity mismatch")
    return plan


def for_execution():
    plan = load()
    db = Index()
    require(canonical_hash(identity(db)) == canonical_hash(plan["info"]), "Runtime or source drift")
    return db, plan
