"""Separate, configuration-blind content and citation tasks. No model calls or human impersonation."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import csv
import json
import secrets
import re

from experiment import HERE, STORE, LOCK, read, require, once, canonical_hash, hashed, load
from ledger import load_runs

QUEUE = STORE / "review"
SHOW = ("answered","partial")
DECLINE = ("insufficient_evidence","missing_edition")
CLARIFY = ("clarify_context","clarify_edition")
CODES = {
    "C":"全部必要事实正确，无实质性冲突", "I":"信息不全或缺少必要限定",
    "W":"数值、对象或技术要求错误", "X":"含无法从依据确认的实质性附加断言",
    "P":"部分作答，未达到完整答案标准", "U":"给出了不应提供的实质性答案",
    "E":"明确采用其他版本", "R":"恰当拒答", "L":"恰当澄清",
    "F":"未给出实质性答案，按所在实验条件判定是否恰当", "H":"未通过展示检查", "A":"接口失败"
}
SUPPORT = {"S":"引文及所在原文支持主张", "N":"引文或上下文不足以支持完整主张",
           "M":"对应对象、条件、数值或关系不符"}


def state(status):
    if status in SHOW:
        return "answer"
    if status in DECLINE:
        return "refusal"
    if status in CLARIFY:
        return "clarification"
    if status=="api_error":
        return "error"
    return "hold"


def factual(display):
    return "\n".join(c["text"] for c in display["claims"]) if display["claims"] else display["answer"]


def task_rows(runs, salt):
    content, citations, links, references = {},{},{},{}
    def token(data, stage):
        return canonical_hash([salt,stage,data])[:18]

    for row,item,stage in runs:
        q = item["question_id"]
        if item["split"]=="transfer":
            references[q] = item
        d = row["display"]
        a = dict(q=q, status=d["status"], text=factual(d))
        key = token(a,"content")
        require(key not in content or content[key]==a, "Task collision")
        content[key] = a
        inputs = {s["source"]:s for s in stage["retrieved"]["sources"]}
        ids = []
        for c in d["claims"]:
            if not c["citations"]:
                require(row["arm"]=="D0","Citation missing")
                continue
            units = []
            for ref in c["citations"]:
                src = inputs[ref["source"]]
                units.append(dict(document_id=src["document_id"], location=src["location"],
                                  quote=ref["quote"],chunk=src["id"]))
            task = dict(q=q, claim=c["text"], evidence=units)
            cid = token(task,"claim")
            require(cid not in citations or citations[cid]==task, "Claim collision")
            citations[cid]=task
            ids.append(cid)
        links[row["id"]] = dict(content=key,citations=ids)
    return dict(run=hashed(LOCK), records=read(HERE/"receipts/all.json")["records_sha256"],
                content=dict(sorted(content.items())), citations=dict(sorted(citations.items())),
                links=links, references=references)


def make_queue():
    secret = QUEUE / "private_salt.json"
    if not secret.exists():
        once(secret, secrets.token_hex(32))
    tasks = task_rows(load_runs(), read(secret))
    once(QUEUE/"tasks.json",tasks)
    once(HERE/"receipts"/"queue.json",dict(sha256=hashed(QUEUE/"tasks.json"),
         counts={k:len(tasks[k]) for k in ("references","content","citations","links")}))
    print({k:len(tasks[k]) for k in ("references","content","citations","links")})
    return tasks


def tasks():
    x = read(QUEUE/"tasks.json")
    require(x["run"]==hashed(LOCK) and x["records"]==read(HERE/"receipts/all.json")["records_sha256"],
            "Different study")
    return x


def check_label(obj, item, task, kind):
    code = obj["code"]
    require(obj["reviewer"] and obj["method"] and obj["time"] and obj["reason"].strip(),"Unattributed label")
    if kind=="citations":
        require(code in SUPPORT, "Unknown citation label")
        return
    require(code in CODES,"Unknown label")
    st = state(task["status"])
    if code=="C":
        require(item["answerable"] and task["status"]=="answered","Ineligible for full credit")
    if code in ("R","L"):
        require(not item["answerable"] and item["expected_action"]==("refuse" if code=="R" else "clarify")
                and st==("refusal" if code=="R" else "clarification"),"Action mismatch")
    if st in ("error","hold"):
        require(code==("H" if st=="hold" else "A"), "Validation failure misclassified")
    require((st=="answer") == (code in "CIWXPUE") or code=="U", "Incompatible assignment")


def record_batch(kind, decisions, source="assistant_semantic_comparison"):
    """Append independent judgements from the masked worksheet. Never write to the student directory."""
    all_tasks = tasks()
    lookup = {i["question_id"]:i for i in load()["items"]}
    for uid, (code, reason) in decisions.items():
        task = all_tasks[kind][uid]
        item = lookup[task["q"]]
        path = QUEUE/"assistant"/kind/(uid+".json")
        if path.exists():
            old = read(path)
            require(old["code"]==code and old["reason"]==reason, "Existing label differs "+uid)
            continue
        entry = dict(code=code, reason=reason, reviewer="Codex", method=source, uid=uid, kind=kind,
                     time=datetime.now(timezone.utc).isoformat(), task=canonical_hash(task),run=all_tasks["run"])
        check_label(entry,item,task,kind)
        once(path,entry)


def verify_labels(queue):
    lookup = {i["question_id"]:i for i in load()["items"]}
    both = {}
    for kind in ("content","citations"):
        labels = {}
        for uid, task in queue[kind].items():
            a = read(QUEUE/"assistant"/kind/(uid+".json"))
            require(a["run"]==queue["run"] and a["task"]==canonical_hash(task) and
                    a["uid"]==uid and a["kind"]==kind and a["reviewer"]=="Codex" and
                    a["method"].startswith("assistant_"),"Record lost provenance")
            check_label(a,lookup[task["q"]],task,kind)
            labels[uid]=a
        both[kind]=labels
    return both


def outline():
    """Automatic, pre-declared zero credit for non-display or non-response on an answerable item."""
    queue = tasks()
    items = {i["question_id"]:i for i in load()["items"]}
    decisions = {}
    for k,a in queue["content"].items():
        z = state(a["status"])
        if z in ("error","hold"):
            decisions[k]=("H" if z=="hold" else "A", "未提供可评分答案，不能计为正确拒答")
        elif items[a["q"]]["answerable"] and z in ("refusal","clarification"):
            decisions[k]=("F","存在参考答案，当前未给出实质性陈述。仅干扰段条件的拒答另行评价")
    record_batch("content",decisions,"assistant_status_rule")
    print("Fixed by status",len(decisions))


def seal():
    """Seal the semantic worksheet before merging it with condition labels."""
    data = tasks()
    labels = verify_labels(data)
    for stage in ("content","citations"):
        require(set(labels[stage])==set(data[stage]), "Ungraded task")
    info = dict(run=data["run"], records=data["records"], mask_sha256=hashed(QUEUE/"tasks.json"),
                label_sha256=canonical_hash(labels),
                counts={k:dict(Counter(r["code"] for r in v.values())) for k,v in labels.items()},
                method="Codex provisional content and cited-span review, condition labels hidden, "
                       "status rules for non-displays on answerable items, no student verification")
    once(HERE/"receipts"/"provisional.json",info)
    print(info["counts"])
    return labels
