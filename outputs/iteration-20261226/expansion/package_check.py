"""Inspect a clean extraction of the private review ZIP. Requires the authoring PC."""
import json
import os
from pathlib import Path
import re
from html.parser import HTMLParser
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import subprocess
import sys

import numpy as np
import pymupdf
import cv2

from package import ZIP, PROOF, ROOT, PAPERS, STEM, MANIFEST, encode, sha
from verify_package import archive, folder, require, QA, RESEARCH
from portal_check import check

GUARD=r"""
import sys,runpy
def offline(event,args):
    if event.startswith("socket.connect") or event=="socket.getaddrinfo":
        raise RuntimeError("Network disabled")
sys.addaudithook(offline)
from pathlib import Path
path=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(path.parent))
sys.argv=[str(path)]
runpy.run_path(str(path),run_name="__main__")
"""


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs=[]

    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in {"href","src"} and v:
                self.refs.append(v)


def links(base):
    found=0
    for file in [*base.rglob("*.html"),*base.rglob("*.md")]:
        text=file.read_text(encoding="utf-8-sig")
        if file.suffix==".md":
            refs=re.findall(r"\]\(([^)]+)\)",text)
        else:
            reader=Links()
            reader.feed(text)
            refs=reader.refs
        for ref in refs:
            target=urlsplit(ref)
            if target.scheme in ("https","http","data") or not target.path:
                continue
            at=(file.parent/unquote(target.path)).resolve()
            require(at.is_relative_to(base) and at.is_file(),file.name+" -> "+ref)
            found+=1
    return found


def filehash(file):
    return sha(file.read_bytes())


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def inspect_deliverables(base):
    deck=base/"defense"
    docs=base/"completion"
    p=load(docs/"paper_checks.json")
    expected_pages={}
    for stem,tag in zip(PAPERS,("paper","assembly")):
        for ext in ("pdf","docx"):
            require(filehash(docs/(stem+"."+ext))==p[tag][ext+"_sha256"],"Report identity")
        expected_pages[stem]=p[tag]["pages"]
    school=load(base/"school/checks.json")
    for ext in ("docx","pdf"):
        require(filehash(base/"school"/(STEM+"."+ext))==school[ext],"Annex 2 identity")
    expected_pages[STEM]=5
    notes=hidden=0
    for stem,meta in load(deck/"presentation_checks.json").items():
        ppt=deck/(stem+".pptx")
        require(filehash(ppt)==meta["sha256"] and filehash(deck/(stem+".pdf"))==meta["pdf_sha256"],"Slides identity")
        expected_pages[stem]=meta["slides"]
        with ZipFile(ppt) as z:
            for i in range(1,meta["slides"]+1):
                show=ET.fromstring(z.read(f"ppt/slides/slide{i}.xml")).get("show","1")
                off=show in ("0","false")
                require(off==(i>meta["live"]),"Hidden slide order")
                hidden+=off
                texts=ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml")).iterfind(".//{*}t")
                note=" ".join(t.text or "" for t in texts)
                require(re.search("[一-龥]",note) and re.search(r"[A-Za-z]{4,}",note),"Missing bilingual note")
                notes+=1
    for stem,meta in load(deck/"handout_checks.json").items():
        require(filehash(deck/(stem+".pdf"))==meta["output"] and
                filehash(deck/(stem+".md"))==meta["source"],"Bilingual handout identity")
        expected_pages[stem]=meta["pages"]
    expected_pages.update(Flash_Defense_CN=2,Flash_Supplement_EN=4,Review_Document_Working_Template=2)
    n=total=0
    for f in base.rglob("*.pdf"):
        with pymupdf.open(f) as doc:
            require(len(doc)==expected_pages.pop(f.stem),"PDF length: "+f.name)
            n+=1
            for page in doc:
                require(not page.rect.is_empty and page.get_pixmap(matrix=pymupdf.Matrix(.45,.45)).width>50,
                        "Unrenderable PDF page")
                total+=1
    require(not expected_pages and notes==47 and hidden==19,"Missing pages")
    return dict(documents=n,rendered_pages=total,verified_bilingual_notes=notes,hidden_slides=hidden)


def inspect_video(base):
    m=base/"demo"
    src=m/"OCS_Flash_Demo_EN_Visual_Draft.mp4"
    player=load(m/"checks/player.json")
    require(filehash(src)==player["video"] and filehash(m/"录音与跟读.html")==player["player"],"Video and prompter")
    video=cv2.VideoCapture(str(src))
    require(video.isOpened() and video.get(5)==30,"FPS")
    count=0
    try:
        while True:
            ok,img=video.read()
            if not ok:
                break
            require(img.shape[:2]==(720,1280),"Dimensions")
            count+=1
    finally:
        video.release()
    require(count==8820 and src.stat().st_size<200000000,"Video readback")
    return dict(frames=count,seconds=count//30,silent=True,bytes=src.stat().st_size)


def run_offline(base,path,python):
    env={k:v for k,v in os.environ.items() if k.upper() in {
        "USERPROFILE","SYSTEMROOT","TEMP","TMP","PATH","LOCALAPPDATA","APPDATA","SYSTEMDRIVE","WINDIR"}}
    p=subprocess.run([str(python),"-I","-B","-X","utf8","-c",GUARD,path],cwd=base,env=env,
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding="utf-8",timeout=120)
    if p.returncode:
        raise RuntimeError(p.stderr[-1200:])
    return p.stdout


def inspect():
    clean=archive(ZIP)
    with TemporaryDirectory(prefix="OCS-review-") as tmp:
        destination=Path(tmp).resolve()/"Private Flash 审阅"
        with ZipFile(ZIP) as z:
            z.extractall(destination)
        extracted=folder(destination)
        require(clean==extracted,"ZIP and extraction differ")
        require((PROOF/"package-manifest.sha256").read_bytes()==(destination/MANIFEST).read_bytes(),"External manifest")
        report=dict(bundle=ZIP.name,sha256=filehash(ZIP),bytes=ZIP.stat().st_size,manifest_sha256=filehash(destination/MANIFEST),
                    checked=clean,internal_links=links(destination),documents=inspect_deliverables(destination))
        python=ROOT/"project/qa_system/.venv-win/Scripts/python.exe"
        run_offline(destination,"verify_package.py",python)
        for executable in [python,sys.executable]:
            summary=run_offline(destination,"verify_public.py",executable)
            require("Verified 744 slots" in summary,"Extension recomputation")
            recalculated=json.loads(run_offline(destination,"verify_lineage.py",executable))
            require(report.setdefault("recalculation",recalculated)==recalculated,"Interpreter results")
        report["numpy_versions"]=[load(destination/"design.json")["environment"]["numpy"],np.__version__]
        # Check the source tree independently, without the outer data files.
        src=Path(tmp).resolve()/"Source audit"
        for name in (QA,RESEARCH):
            with ZipFile(destination/name) as z:
                z.extractall(src)
        namespaced=src/"outputs/iteration-20261226/expansion"
        require("Verified 744 slots" in run_offline(namespaced,"verify_public.py",python),"Analysis archive")
        require(json.loads(run_offline(namespaced,"verify_lineage.py",python))==report["recalculation"],"Namespaced maps")
        report["source_only_recalculation"]=True
        report["recording"]=inspect_video(destination)
        report["offline_guide"]=check(destination/"打开结题手册.html",False)
        require(folder(destination)==clean,"Unexpected writes in extracted review package")
        (PROOF/"package.json").write_bytes(encode(report))
        print(report["bundle"],report["bytes"],report["sha256"])
        print(report["documents"],report["internal_links"],report["recording"])
        print("Source and outer checks, both NumPy versions, guide and video OK.")


if __name__=="__main__":
    inspect()
