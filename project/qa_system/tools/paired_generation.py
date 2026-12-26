"""Locked secondary experiment. Only the two models differ, never the user payload.

Usage: python tools/paired_generation.py lock | run | report
Output with passages or generated text stays in the ignored runtime directory.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ocs_qa.api import APIError, ModelClient
from ocs_qa.config import Settings
from ocs_qa.grounding import SYSTEM, build_prompt, compact, validate_archive_response
from ocs_qa.store import Store

DATA = ROOT / "runtime/research/results/B3.jsonl"
OUT = ROOT.parents[1] / "outputs/midterm-v2/research"
PRIVATE = ROOT / "runtime/midterm-20261212/paired"
FROZEN = ROOT.parents[1] / "outputs/research/closing-experiment/measured_results.json"
MODELS = ("deepseek-flash", "deepseek-v4-pro")


def digest(raw):
    return sha256(raw if isinstance(raw, bytes) else raw.encode("utf8")).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def prepare():
    expected = read(FROZEN)
    assert digest(DATA.read_bytes()) == expected["run_files_sha256"][DATA.name]
    rows = [json.loads(s) for s in DATA.read_text(encoding="utf8").splitlines()]
    assert len(rows) == 80 and len({r["question_id"] for r in rows}) == 80
    pairs = {}
    for row in rows:
        result = row["result"]
        assert bool(result["sources"]) == bool(result["usage"])
        if result["sources"]:
            prompt = build_prompt(result["question"], result["resolved_query"], result["sources"])
            # The user prompt contains no answer key, scoring notes, path or identity of the student.
            assert len(prompt.encode()) + len(SYSTEM.encode()) < 15500
            pairs[row["question_id"]] = (row, prompt)
    assert len(pairs) == 70 and sum(r["answerable"] for r, _ in pairs.values()) == 64
    plan = {
        "scope": "Exploratory paired generation replay on previously studied B3 material. No retuning or new independent test.",
        "primary": "Displayed answer or partial with a verified quote sharing >=8 contiguous non-whitespace characters with the gold span on the same document and location / all 64 answerable items. This is not semantic correctness.",
        "secondary": "Validation status, latency, token use and abstention on six unanswerable prompts. No retries. Keep all failures. Ten upstream stops excluded for both.",
        "selection": "All B3 slots with a generation call. Alternate order per question. Four workers.",
        "pricing": "https://api-docs.deepseek.com/zh-cn/quick_start/pricing/",
        "peak_cny_per_million_in_out": {"deepseek-flash": [2,8], "deepseek-v4-pro": [9,27]},
        "models": list(MODELS), "input": digest(DATA.read_bytes()), "system": digest(SYSTEM),
        "code": {p.name: digest(p.read_bytes()) for p in [Path(__file__), ROOT/"ocs_qa/grounding.py", ROOT/"ocs_qa/api.py"]},
        "prompts": {i: digest(p) for i, (_, p) in pairs.items()}}
    return plan, pairs


def generate(item):
    qid, model, prompt = item
    path = PRIVATE / f"{qid}-{model}.json"
    if path.exists():
        assert read(path)["prompt_sha256"] == digest(prompt)
        return
    lock = path.with_suffix(".started")
    lock.touch(exist_ok=False)
    cfg = replace(Settings.load(), chat_model=model)
    assert cfg.chat_url == "https://api.deepseek.com" and cfg.chat_key
    client = ModelClient(cfg, event_sink=PRIVATE / f"{model}-{qid}.jsonl")
    rec = {"prompt_sha256": digest(prompt), "id": qid, "model": model}
    try:
        rec["response"], _ = client.chat(SYSTEM, prompt)
    except APIError as e:
        rec["error_code"] = e.code
    rec["event"] = client.last_request_metadata
    write(path, rec)


def hit(row, checked):
    result = row["result"]
    refs = {s["source"]: s for s in result["sources"]}
    gold, = row["question_snapshot"]["evidence_units"]
    target = compact(gold["quote"])
    for claim in checked["claims"]:
        for c in claim["citations"]:
            s = refs[c["source"]]
            if all(s[k] == gold[k] for k in ("document_id", "location")):
                quote = compact(c["quote"])
                if any(quote[j:j + 8] in target for j in range(len(quote)-7)):
                    return True
    return False


def report(plan, pairs):
    items = []
    answers = {}
    for qid, (row, prompt) in pairs.items():
        for model in MODELS:
            path = PRIVATE / f"{qid}-{model}.json"
            rec = read(path)
            ev = rec["event"]
            assert (rec["model"], rec["id"], rec["prompt_sha256"]) == (model, qid, digest(prompt))
            assert ev["requested_model"] == model
            if "response" in rec:
                assert ev["returned_model"] == model
                checked = validate_archive_response(rec["response"], row["result"]["sources"])
            else:
                checked = {"status": "api_error", "claims": []}
            if row["answerable"]:
                answers[qid, model] = hit(row, checked)
            items.append(dict(id=qid, model=model, answerable=row["answerable"], status=checked["status"],
                              quote_hit=answers.get((qid, model)), elapsed_ms=ev["elapsed_ms"],
                              input=ev["usage"].get("prompt_tokens",0), output=ev["usage"].get("completion_tokens",0),
                              returned=ev["returned_model"], record_sha256=digest(path.read_bytes())))
    totals = {}
    for model in MODELS:
        sub = [r for r in items if r["model"] == model]
        a, b = plan["peak_cny_per_million_in_out"][model]
        totals[model] = {
            "hits": sum(bool(r["quote_hit"]) for r in sub), "n": 64,
            "status": dict(Counter(r["status"] for r in sub)),
            "unanswerable": dict(Counter(r["status"] for r in sub if not r["answerable"])),
            "median_ms": round(median(r["elapsed_ms"] for r in sub), 2),
            "peak_uncached_estimate_cny": round(sum(a*r["input"] + b*r["output"] for r in sub)/1e6, 5),
            "tokens": sum(r["input"] + r["output"] for r in sub)}
    table = Counter("".join(str(int(answers[qid, m])) for m in MODELS)
                    for qid, (row, _) in pairs.items() if row["answerable"])
    summary = dict(summary=totals, paired_flash_pro=dict(table),
                   plan_sha256=digest((OUT/"paired_plan.json").read_bytes()), rows=items)
    path = OUT / "paired_result.json"
    if path.exists():
        assert read(path) == summary
    else:
        write(path, summary)
    print(totals, table)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["lock", "run", "report"])
    args = parser.parse_args()
    plan, pairs = prepare()
    OUT.mkdir(exist_ok=True, parents=True)
    PRIVATE.mkdir(exist_ok=True, parents=True)
    manifest = OUT/"paired_plan.json"
    if args.action == "lock":
        write(manifest, plan)
        print(len(pairs), "paired contexts locked")
        return
    if read(manifest) != plan:
        raise ValueError("Experiment changed. Use a separate study directory.")
    if args.action == "run":
        live = {r["id"]: r for r in Store(Settings.load()).records()}
        for row, _ in pairs.values():
            for s in row["result"]["sources"]:
                r = live[s["id"]]
                if not (r["document"]["allow_cloud"] and all(r[k] == s[k] for k in ("text","document_id","location"))):
                    raise ValueError("Cloud permission or source has changed.")
        tasks = [(qid, m, p) for i,(qid, (_, p)) in enumerate(pairs.items())
                 for m in (MODELS if i%2 == 0 else MODELS[::-1])]
        for task in tasks[:2]:
            generate(task)
            if "error_code" in read(PRIVATE/f"{task[0]}-{task[1]}.json"):
                raise RuntimeError("First request failed. No bulk run.")
        with ThreadPoolExecutor(max_workers=4) as pool:
            for i, _ in enumerate(pool.map(generate, tasks[2:]), 3):
                if i%20 == 0:
                    print(i, "recorded", flush=True)
    report(plan, pairs)


if __name__ == "__main__":
    main()

