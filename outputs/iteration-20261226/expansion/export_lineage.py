"""Export non-textual, pseudonymous links between first attempts and provisional judgements.

This builder is restricted to the project computer. Use verify_lineage.py for public checks.
Never release the work queue key, source text, answer text, or original grade identifiers.
"""
import csv
import io
import json
import sys
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parents[1]/"midterm-2027-01-04"
OUT = ROOT/"lineage"
sys.path[:0] = [str(ROOT), str(PREVIOUS/"source")]
from adjudication import tasks, verify_labels, task_rows, QUEUE
from experiment import hashed, canonical_hash, read, require
from ledger import load_runs
from grading_audit import audit, m

ARMS = ("B1","B2","B3","A1","A2")


def csv_file(name, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    dest = OUT/(name+".csv")
    dest.write_text(buf.getvalue(),encoding="utf-8-sig",newline="\n")
    return dict(rows=len(rows),sha256=hashed(dest))


def earlier():
    report = audit()
    require(json.loads(json.dumps(report)) == read(PREVIOUS/"validation/grading_audit.json"),
            "The November blind-task mapping no longer matches the archived one")
    saved,grades,runs=m.load()
    groups = sorted({r["question_snapshot"]["group_id"] for r in runs["B3"].values()})
    alias,text,claim_set,source_set = {},{},{},{}
    rows=[]
    for qid in sorted(runs["B3"]):
        for arm in ARMS:
            record = runs[arm][qid]
            question = record["question_snapshot"]
            generation = record["result"]
            label=grades[arm,qid]
            require(record["attempt_id"] == 1 and record["freeze_sha256"]==report["freeze"],"First attempts only")
            require(label["review_method"]=="assistant_source_review","Mixed provenance")
            unique = alias.setdefault(label["blind_id"],"r%03d"%(len(alias)+1))
            qa = text.setdefault((qid,generation.get("answer")),"t%03d"%(len(text)+1))
            ans = record["answerable"]
            year = bool(record["requested_edition"]) and record["edition_stratum"] in ("available","missing")
            values = label["claim_support"]
            claims = generation.get("claims",[])
            claim_code=claim_set.setdefault((qid,canonical_hash(claims)),"k%03d"%(len(claim_set)+1))
            source_id=canonical_hash([{k:v.get(k) for k in ("document_id","location","text")} for v in generation.get("sources",[])])
            source_code=source_set.setdefault((qid,source_id),"p%03d"%(len(source_set)+1))
            cited = [i for i,c in enumerate(claims) if c.get("citations")]
            require(len(claims)==len(values),"Claim mismatch")
            timing=generation["timings"]
            rows.append(dict(question_id=qid,arm=arm,attempt=1,grade_key=unique,question_answer_key=qa,
                claim_list_key=claim_code,ordered_evidence_key=source_code,
                group="g%03d"%(1+groups.index(question["group_id"])),category=record["category"],
                answerable=int(ans),edition=record["edition_stratum"],status=generation["status"],
                recall=record["metrics"]["recall_at_5"] if ans else "",
                reciprocal_rank=record["metrics"]["mrr_at_5"] if ans else "",
                correct=int(label["correct"]) if ans else "",
                justified=int(label["justified_refusal"]) if not ans else "",
                false_refusal=int(label["false_refusal"]) if ans else "",
                wrong=int(label["wrong_edition"]) if year else "",
                claims=len(claims),cited=len(cited),supported=sum(values[i] for i in cited),
                unsupported=int(any(not x for x in values)),called=int(bool(generation["usage"])),
                **{k:timing[k] for k in ("retrieval_ms","generation_ms","total_ms")}))
    require((len(alias),len(text),len(groups),len(rows))==(296,229,50,400),"Primary counts")
    return csv_file("november",rows)


def extension():
    linked=tasks()
    receipt=read(ROOT/"receipts/provisional.json")
    require(hashed(QUEUE/"tasks.json")==receipt["mask_sha256"] and
            linked==task_rows(load_runs(),read(QUEUE/"private_salt.json")),"Review mapping mismatch")
    labels=verify_labels(linked)
    require(canonical_hash(labels)==receipt["label_sha256"],"Review decisions changed")
    seen,quoted={},{}
    rows=[]
    for slot,link in sorted(linked["links"].items()):
        key=link["content"]
        number=seen.setdefault(key,"a%03d"%(len(seen)+1))
        codes=[]
        for c in link["citations"]:
            tag=quoted.setdefault(c,"s%03d"%(len(quoted)+1))
            codes.append(tag+"-"+labels["citations"][c]["code"])
        rows.append(dict(slot=slot,content_key=number,claim_keys=" ".join(codes),
                         grade=labels["content"][key]["code"]))
    require((len(seen),len(quoted),len(rows))==(416,284,744),"Extension counts")
    return csv_file("december",rows)


def issued_receipt():
    # Match the original issue (CRLF) across checkouts with a different core.autocrlf.
    body=(PREVIOUS/"validation/grading_audit.json").read_bytes()
    return sha256(body.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    report=dict(november=earlier(),december=extension(),source_receipts=dict(
       november=issued_receipt(),
       december=hashed(ROOT/"receipts/provisional.json")))
    (OUT/"exports.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8",newline="\n")
    print(report)


if __name__=="__main__":
    main()
