"""Stage a local Windows wheel cache. No standards, application secrets or packages are published."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from email.parser import BytesParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

BASE=Path(__file__).resolve().parents[1]
APP=BASE.parents[1]/"project/qa_system"
WORK=APP/"runtime/iteration-20261226"
FOLDER=WORK/"wheels"
LOCK=APP/"requirements-lock-windows.txt"
BUILD="setuptools==84.2.1"


def norm(value):
    return re.sub("[-_.]+","-",value).lower()


def pin(req):
    name,version=req.split("==")
    return norm(name),version


def expected():
    pins=[s.strip() for s in LOCK.read_text("utf-8-sig").splitlines() if "==" in s]
    assert all(re.fullmatch(r"[a-zA-Z0-9_.-]+==[0-9.]+",req) for req in pins)
    return [*pins,BUILD]


def inspect(folder):
    files={}
    matching=Counter()
    for file in sorted(folder.glob("*.whl")):
        with ZipFile(file) as z:
            assert not z.testzip(),file.name
            # setuptools also bundles vendored dependencies below setuptools/_vendor.
            info,=[p for p in z.namelist() if p.count("/") == 1 and p.endswith(".dist-info/METADATA")]
            meta=BytesParser().parsebytes(z.read(info))
            matching[(norm(meta['Name']),meta['Version'])]+=1
        files[file.name]=sha256(file.read_bytes()).hexdigest()
    required=Counter(map(pin,expected()))
    assert matching==required,("missing",required-matching,"extra",matching-required)
    return files


def fetch(job):
    tag,requests=job
    wheel=tag=="jieba"
    env={k:v for k,v in os.environ.items() if not any(w in k.upper() for w in [
        "API_KEY","OCS_", "TOKEN", "PASSWORD","PYTHONPATH","DATABASE_URL", "DEEPSEEK","EMBEDDING"])}
    args=[sys.executable,"-I","-B","-X","utf8","-m","pip","--isolated","--disable-pip-version-check",
          "wheel" if wheel else "download","--no-input","--no-deps","--retries","2","--timeout","90",
          "--wheel-dir" if wheel else "--dest",str(FOLDER)]
    if not wheel:
        args.append("--only-binary=:all:")
    print("Resolving",tag,len(requests),flush=True)
    with (WORK/f"cache-{tag}.txt").open("wb") as log:
        result=subprocess.run([*args,*requests],cwd=WORK,env=env,stdout=log,stderr=log,
                              timeout=3600,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError("Review local pip output cache-"+tag+".txt")
    print("Resolved",tag,flush=True)


def main():
    assert sys.platform=="win32" and sys.version_info[:2]==(3,12)
    FOLDER.mkdir(parents=True,exist_ok=True)
    by_name={pin(s)[0]:s for s in expected()}
    groups={
        "arrow":["pyarrow","pillow","streamlit"],
        "pdf":["pymupdf","pymupdf-layout","pymupdf4llm"],
        "runtime":["pandas","numpy","onnxruntime"],
        "jieba":["jieba"]
    }
    jobs=[(key,[by_name.pop(n) for n in v]) for key,v in groups.items()]
    jobs.append(("remaining",list(by_name.values())))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch,jobs))
    files=inspect(FOLDER)
    meta=dict(platform="Windows x64, CPython 3.12",local_only=True,additional_build_dependency=BUILD,
              lock_sha256=sha256(LOCK.read_bytes()).hexdigest(),files=files)
    target=WORK/"windows-wheels.json"
    target.write_text(json.dumps(meta,indent=2)+"\n",encoding="utf8",newline="\n")
    print("Checked",len(files),"wheels, including build dependency.")


if __name__=="__main__":
    main()
