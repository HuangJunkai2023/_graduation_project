"""Rebuild the private ZIP offline from tracked files of a clean checkout. No credentials."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import os
import sys
import subprocess

from package import E, ROOT, ZIP
from verify_package import archive,require

HERE=E.relative_to(ROOT)
TARGETS=[
    ".gitattributes",HERE.as_posix(),
    "outputs/iteration-20261226/tables",
    "outputs/iteration-20261226/portfolio",
    "outputs/iteration-20261226/design.py",
    "outputs/iteration-20261226/supplement.py",
    "outputs/iteration-20261226/analyse.py",
    "outputs/iteration-20261226/replay_population.py",
    "outputs/iteration-20261226/checks/restoration.json",
    "outputs/iteration-20261226/repro/verify_snapshots.py",
    "outputs/iteration-20261226/viva/OCS_Viva_QA_CN_EN.md",
    "outputs/midterm-2027-01-04/source/manual_review.py",
    "outputs/midterm-2027-01-04/source/review_report.py",
    "outputs/midterm-2027-01-04/source/grading_audit.py",
    "outputs/midterm-2027-01-04/validation/grading_audit.json",
    "outputs/midterm-v2/source/midterm_checks.py",
]
OFFLINE=r"""
from pathlib import Path
import sys,runpy
def guard(name,args):
    if name.startswith("socket.connect") or name=="socket.getaddrinfo":
        raise RuntimeError("No network needed for Git rebuild")
sys.addaudithook(guard)
p=Path("package.py").resolve()
sys.path.insert(0,str(p.parent))
runpy.run_path(str(p),run_name="__main__")
"""


def main():
    release=json.loads((E/"reproduce/package.json").read_text(encoding="utf8"))
    with TemporaryDirectory(prefix="OCS-repack-") as tmp:
        dest=Path(tmp)
        git=dest/"clean.zip"
        subprocess.run(["git","archive","--format=zip","--output",str(git),"HEAD","--",*TARGETS],
                       cwd=ROOT,check=True)
        with ZipFile(git) as z:
            z.extractall(dest)
        source=dest/HERE
        fresh=source/ZIP.name
        require(not fresh.exists() and not (dest/"project").exists(),"Expected no original artefacts")
        env={k:v for k,v in os.environ.items() if k.upper() in {
            "USERPROFILE","SYSTEMROOT","TEMP","TMP","PATH","LOCALAPPDATA","APPDATA","SYSTEMDRIVE","WINDIR"}}
        subprocess.run([sys.executable,"-I","-B","-X","utf8","-c",OFFLINE],
                       check=True,cwd=source,env=env,timeout=90)
        archive(fresh)
        require((source/"reproduce/package-manifest.sha256").read_bytes()==
                (E/"reproduce/package-manifest.sha256").read_bytes(),"Manifest drift")
        require(sha256(fresh.read_bytes()).hexdigest()==release["sha256"]==sha256(ZIP.read_bytes()).hexdigest(),
                "Rebuilt ZIP differs. Compare the manifest and the local Python / zlib versions.")
        print("Rebuild from committed inputs is byte-identical, without the controlled project tree.")


if __name__=="__main__":
    main()
