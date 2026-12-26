"""Restore and verify two independent experiments without network calls or writing to the live DB."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

REPRO = Path(__file__).resolve().parent
HERE, ROOT = REPRO.parent, REPRO.parents[2]
APP = ROOT/"project/qa_system"
PRIVATE=APP/"runtime/iteration-20261226"
OLD=ROOT/"outputs/closing/repro"
LOCKED=REPRO/"OCS_Supplement_Code_6406929.zip"
DAY=HERE.relative_to(ROOT)
PACKAGE=APP.relative_to(ROOT)
STUDY="6406929"
BLOCK=r"""
from pathlib import Path
import sys,runpy
def restrict(name,args):
    if name.startswith("socket.connect") or name=="socket.getaddrinfo":
        raise RuntimeError("Network disabled during verification")
sys.addaudithook(restrict)
base=Path.cwd()
qa=base/"project/qa_system"
sys.path.insert(0,str(qa))
entry=sys.argv.pop(1)
if entry.endswith(".py"):
    sys.path.insert(0,str((base/entry).parent))
import ocs_qa
assert Path(ocs_qa.__file__).resolve().is_relative_to(qa), "Wrong program version"
if entry.endswith(".py"):
    runpy.run_path(str(base/entry),run_name="__main__")
else:
    runpy.run_module(entry,run_name="__main__")
"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pack():
    allow=[str(PACKAGE.as_posix())+"/ocs_qa",str(PACKAGE.as_posix())+"/requirements-lock-windows.txt",
           str(PACKAGE.as_posix())+"/pyproject.toml"]
    allow+=[(DAY/name).as_posix() for name in
            ("design.py","supplement.py","PROTOCOL.md","checks/supplement-plan.json")]
    allow+=["outputs/midterm-v2/research/clause_plan.json"]
    raw=subprocess.check_output(["git","archive","--format=zip",STUDY,"--",*allow],cwd=ROOT)
    result=BytesIO()
    with ZipFile(BytesIO(raw)) as src, ZipFile(result,"w") as out:
        for n in sorted(src.namelist()):
            if n.endswith("/"):
                continue
            assert not Path(n).is_absolute() and ".." not in Path(n).parts
            assert Path(n).suffix in {".txt",".py",".toml",".md",".json"}
            data=src.read(n).replace(b"\r\n",b"\n")
            if n in read(HERE/"checks/supplement-plan.json")["code"]:
                assert sha256(data).hexdigest()==read(HERE/"checks/supplement-plan.json")["code"][n]
            out.writestr(ZipInfo(n,date_time=(2026,12,26,0,0,0)),data,compress_type=ZIP_DEFLATED)
    if LOCKED.is_file():
        assert LOCKED.read_bytes()==result.getvalue(),"Existing locked code differs"
    else:
        with LOCKED.open("xb") as f:
            f.write(result.getvalue())
    print("Archived supplemental source",digest(LOCKED))


def offline(root,*args):
    env={k:v for k,v in os.environ.items() if not k.startswith(("OCS_", "DEEPSEEK_", "EMBEDDING_", "PYTHONPATH"))}
    env.update(EMBEDDING_BASE_URL="https://api.siliconflow.cn/v1",EMBEDDING_MODEL="BAAI/bge-m3",
               OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",TEMP=str(root),TMP=str(root))
    result=subprocess.run([sys.executable,"-I","-B","-X","utf8","-c",BLOCK,*map(str,args)],cwd=root,env=env,
                          capture_output=True,encoding="utf-8",timeout=300)
    if result.returncode:
        raise RuntimeError(result.stderr[-1500:])
    return result.stdout


def extract(archive,where):
    with ZipFile(archive) as z:
        assert not z.testzip()
        for name in z.namelist():
            assert (where/name).resolve().is_relative_to(where)
        z.extractall(where)


def primary(tmp):
    bundle=APP/"runtime/closing_delivery/closing-v1"
    data=bundle/"OCS_Controlled_Research.zip"
    code=OLD/"OCS_Public_Code_submission-v2.zip"
    assert digest(code)==read(OLD/"public_receipt_submission-v2.json")["sha256"]
    assert digest(data)==read(bundle/"controlled_receipt.json")["sha256"]
    extract(code,tmp)
    snap=tmp/"snapshot"
    extract(data,snap)
    db=tmp/"restored.sqlite3"
    offline(tmp,"outputs/closing/repro/build_delivery.py","restore","--snapshot",snap,"--output-db",db)
    assert db.is_file() and len(read(snap/"source_map.json"))==25
    summary=tmp/"again.json"
    offline(tmp,"ocs_qa.research","summarize","--runs",snap/"results","--grades",snap/"grades.jsonl","--output",summary)
    trusted=read(ROOT/"outputs/research/closing-experiment/measured_results.json")
    assert trusted==read(summary)==read(APP/"runtime/research/measured_results.json")==read(snap/"measured_results.json")
    return dict(code=digest(code),archive=digest(data),verified_sources=25,freeze=trusted["freeze_sha256"],
                exact_summary_match=True,attempts=400,grades=296,api_calls=0)


def supplement(tmp):
    assert digest(LOCKED)=="432ca74d845f0df6752ebef87ca36e6c836b6adc6200f82cecef8d8a6df53ac1"
    extract(LOCKED,tmp)
    original=HERE/"checks/supplement-results.json"
    assert digest(original)=="80325733630f49a797fb51393a91af051b494b04b31e9efdaa68928b1e888759"
    assert digest(tmp/DAY/"checks/supplement-plan.json")==read(original)["plan_sha256"]
    for f in (APP/"runtime/research/kb.sqlite3", APP/"runtime/research/freezes/closing-v1/manifest.json",
              ROOT/"outputs/research/corpus/manifest.json", ROOT/"outputs/midterm-v2/research/clause_result.json",
              original):
        dest=tmp/f.relative_to(ROOT)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,dest)
    src=PRIVATE/"supplement-v1"
    shutil.copytree(src,tmp/src.relative_to(ROOT))
    log=offline(tmp,DAY/"supplement.py","verify")
    assert "Verified 56/56" in log
    assert digest(tmp/DAY/"checks/supplement-results.json")==digest(original)
    return dict(code=digest(LOCKED),revision=STUDY,plan=read(original)["plan_sha256"],receipt=digest(original),
                verified_requests=len(read(original)["raw_sha256"]),rankings=144,gate_decisions=16,api_calls=0)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["all","primary","supplement","package"],nargs="?",default="all")
    mode=parser.parse_args().mode
    if mode=="package":
        pack()
        return
    out={}
    for runner in (primary,supplement):
        if mode in ("all",runner.__name__):
            with TemporaryDirectory(dir=PRIVATE,prefix="restore-") as folder:
                out[runner.__name__]=runner(Path(folder))
            print(runner.__name__,"OK",out[runner.__name__],flush=True)
    if mode=="all":
        report=HERE/"checks/restoration.json"
        if report.exists():
            assert read(report)==out
        else:
            report.write_text(json.dumps(out,indent=2)+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    main()
