"""Post-hoc stress tests for concentration and scoring, changing no frozen decisions.

Run with --private-check for a local re-derivation of the pseudonymous target map.
Default is offline verification using only the public files. Standard library only.
"""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import json
import argparse
import csv
import hashlib

ROOT = Path(__file__).resolve().parent
T = ROOT / "tables"
MAP = T / "reference_groups.csv"
RESULT = T / "robustness.json"


def check(flag, message):
    if not flag:
        raise ValueError(message)


def read_table(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def identity(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()


def derive():
    from experiment import load, load_questions, FREEZE
    plan = load()
    original = load_questions(FREEZE/"questions.jsonl")
    originals = {u["document_id"] for r in original if r["answerable"] for u in r["evidence_units"]}
    locks = {}
    rows=[]
    for split, tag in (("test","core"),("transfer","transfer")):
        for item in sorted(plan["items"],key=lambda x:x["question_id"]):
            if item["split"]!=split or not item["answerable"]:
                continue
            docs = {u["document_id"] for u in item["evidence_units"]}
            check(len(docs)==1,"Each answerable question needs exactly one target document")
            d=next(iter(docs))
            check((d in originals)==(tag=="core"),"Target overlap with the original development/test facts")
            if d not in locks:
                locks[d]=f"D{len(locks)+1:02}"
            rows.append(dict(batch=tag,question_id=item["question_id"],document=locks[d]))
    return rows


def analyse(slots, mapping):
    lookup={(r["question_id"],r["arm"]):r for r in slots if r["batch"] in ("core","transfer")
            and r["answerable"]=="True"}
    check(len(lookup)==192 and len({r["question_id"] for r in mapping})==len(mapping)==96,"Pair count")
    by_doc=defaultdict(list)
    for row in mapping:
        a,b=[lookup[row["question_id"],arm] for arm in ("B3","D0")]
        check(a["batch"]==b["batch"]==row["batch"] and a["group"]==b["group"],"Wrong pairing")
        check(a["correct"]!="1" or int(a["claims"])>0,"No citation on a complete system answer")
        by_doc[row["batch"],row["document"]].append((a,b))
    check(len(by_doc)==len({d for _,d in by_doc})==13,"Duplicate or missing target document")
    def calculate(pairs):
        n=len(pairs)
        x=sum(int(a["correct"]) for a,b in pairs)
        y=sum(int(b["correct"]) for a,b in pairs)
        supported=sum(a["correct"]=="1" and a["unsupported"]=="False" for a,b in pairs)
        generous=sum(int(b["generous"]) for a,b in pairs)
        return dict(n=n,B3=x,D0=y,strict_pp=100*(x-y)/n,
                    B3_with_full_support=supported,D0_generous=generous,
                    asymmetric_pp=100*(supported-generous)/n)
    summary={}
    for population, n, docs in (("core",64,5),("transfer",32,8)):
        groups={d:v for (tag,d),v in by_doc.items() if tag==population}
        combined=[p for pairs in groups.values() for p in pairs]
        check(len(groups)==docs and len(combined)==n,"Unexpected document population")
        one={d:calculate(pairs) for d,pairs in groups.items()}
        omit={d:calculate([p for k,v in groups.items() if k!=d for p in v]) for d in groups}
        results=[v["strict_pp"] for v in omit.values()]
        summary[population]=dict(full=calculate(combined),by_document=one,omitting_one_document=omit,
            equally_weighted_documents_pp=mean(v["strict_pp"] for v in one.values()),
            min_remaining_pp=min(results), max_remaining_pp=max(results))
    return summary


def verify(private=False, register=False):
    if register:
        check(private,"Registration requires verified local source identities")
        rows=derive()
        if not MAP.exists():
            with MAP.open("x",encoding="utf-8-sig",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
    mapping=read_table(MAP)
    if private:
        check(mapping==derive(),"Target map differs from frozen evidence")
    result=analyse(read_table(T/"slots.csv"),mapping)
    receipt=dict(type="Post hoc. Separate populations, fixed prompts and assistant labels. No retuning.",
        interpretation="Omissions remove scored question pairs, never documents from the retrieval index. "
            "These ranges are not confidence intervals. Asymmetric comparison changes both scoring rules.",
        slots_sha256_lf=identity(T/"slots.csv"),groups_sha256_lf=identity(MAP),analysis=result)
    if register and not RESULT.exists():
        with RESULT.open("x",encoding="utf-8",newline="\n") as f:
            json.dump(receipt,f,indent=2,allow_nan=False)
            f.write("\n")
    check(receipt==json.loads(RESULT.read_text(encoding="utf8")),"Sensitivity receipt mismatch")
    for batch,v in result.items():
        print(batch,v["full"],"equal doc %.3f pp, omit one [%.3f, %.3f] pp"%(
            v["equally_weighted_documents_pp"],v["min_remaining_pp"],v["max_remaining_pp"]))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--private-check",action="store_true")
    p.add_argument("--register",action="store_true")
    args=p.parse_args()
    verify(args.private_check,args.register)
