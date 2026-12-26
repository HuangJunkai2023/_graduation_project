"""Read-only integrity check of the extracted review bundle or an intact ZIP. Standard library only."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import json
import re

MANIFEST="MANIFEST.sha256"
QA="reproduce/OCS_Flash_QA_Source.zip"
RESEARCH="reproduce/OCS_Flash_Analysis_Source.zip"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe(name):
    p=PurePosixPath(name)
    require(name and p.as_posix()==name and not p.is_absolute() and p.parts and
            not any(":" in x or "\\" in x or x in (".","..") or x.endswith((" ",".")) for x in p.parts)
            and not any(ch in name for ch in "\r\n\0"),"Unexpected path")
    require(not any(x.lower() in (".git","runtime",".venv-win",".env","__pycache__") for x in p.parts)
            and p.suffix.lower() not in {".sqlite3",".db",".sqlite",".pem",".key",".jsonl",".pyc"},
            "Private or machine-specific path: "+name)
    return name


def check_set(names):
    known=set()
    for name in names:
        key=safe(name).casefold()
        require(key not in known,"Duplicate entry: "+name)
        known.add(key)
    return known


def verify(reader,names,strict):
    check_set(names)
    require(MANIFEST in names,"Missing MANIFEST.sha256. Extract the whole review package first.")
    lines=reader(MANIFEST).decode("utf-8").splitlines()
    expected={}
    for line in lines:
        h,sep,name=line.partition("  ")
        require(sep and re.fullmatch(r"[a-f0-9]{64}",h) and name!=MANIFEST and
                name not in expected,"Malformed manifest")
        expected[safe(name)]=h
    check_set(expected)
    require({"打开结题手册.html","README.md",QA,RESEARCH,"design.json","verify_public.py",
             "verify_lineage.py","lineage/november.csv","lineage/december.csv",
             "tables/slots.csv","demo/OCS_Flash_Demo_EN_Visual_Draft.mp4",
             "completion/OCS_Final_Report_Flash_EN.docx","defense/OCS_Viva_Flash_EN.pptx",
             "defense/OCS_Midterm_Flash_EN.pptx"}<=expected.keys(),"Missing core files")
    extras=set(names)-set(expected)-{MANIFEST}
    require(not (strict and extras),"Unlisted archive members")
    for name,h in expected.items():
        require(name in names and sha256(reader(name)).hexdigest()==h,"Missing or changed: "+name)
    load=lambda name:json.loads(reader(name).decode("utf-8-sig"))
    require(expected[QA]==load("reproduce/clean-install.json")["archive"],"Application identity")
    require(expected["打开结题手册.html"]==load("reproduce/guide.json")["sha256"],"Guide identity")
    require(expected["demo/OCS_Flash_Demo_EN_Visual_Draft.mp4"]==load("demo/checks/video.json")["mp4_sha256"],
            "Video identity")
    meta=load("lineage/exports.json")
    require(expected["support/grading_audit.json"]==meta["source_receipts"]["november"] and
            expected["receipts/provisional.json"]==meta["source_receipts"]["december"],"Grade seals")
    design=load("design.json")
    ledger, seal = load("receipts/all.json"),load("receipts/provisional.json")
    require(design["run"]==ledger["study"] and ledger["run_sha256"]==seal["run"]
            and ledger["records_sha256"]==seal["records"]
            and load("tables/summary.json")["seal"]==expected["receipts/provisional.json"]
            and seal["mask_sha256"]==load("receipts/queue.json")["sha256"],"Study receipts")
    projection=load("reproduce/frozen-identity.json")
    require(projection["public_design"]==expected["design.json"] and
            projection["private_file"]==ledger["run_sha256"] and
            projection["canonical_private"]==design["private_manifest"],"Design identity")
    with ZipFile(BytesIO(reader(QA))) as a, ZipFile(BytesIO(reader(RESEARCH))) as b:
        for z in (a,b):
            check_set(z.namelist())
            require(z.testzip() is None,"Source archive CRC failed")
        for name,h in design["code"].items():
            source=a if name.startswith("project/") else b
            require(sha256(source.read(safe(name))).hexdigest()==h,"Frozen dependency mismatch: "+name)
        for short in ("items.csv","PROTOCOL.md","verify_public.py","verify_lineage.py","robustness.py"):
            require(sha256(b.read("outputs/iteration-20261226/expansion/"+short)).hexdigest()==expected[short],
                    "Public and bundled sources differ: "+short)
        counts=(len(a.namelist()),len(b.namelist()))
    return dict(manifested=len(expected),source_members=counts,frozen_files=len(design["code"]),
                additional_files=len(extras),hashes="OK")


def archive(path):
    with ZipFile(path) as z:
        return verify(z.read,z.namelist(),True)


def folder(root):
    root=root.resolve()
    def read(name):
        p=root/safe(name)
        require(p.resolve().is_relative_to(root) and not p.is_symlink(),"Outside folder")
        return p.read_bytes()
    # Ignore ordinary interpreter caches added while running other scripts.
    names=[p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and
           "__pycache__" not in p.relative_to(root).parts]
    return verify(read,names,False)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,help="Path to the intact ZIP instead of the extracted folder")
    args=parser.parse_args()
    report=archive(args.archive) if args.archive else folder(Path(__file__).parent)
    print(json.dumps(report,ensure_ascii=False,indent=2))
