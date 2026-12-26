"""Read the saved PowerPoint, check first-source integrity and render anchored slides on Windows."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from collections import Counter
from argparse import ArgumentParser
import sys
import os
import posixpath
import re
import shutil
import json
import pymupdf as fitz
from PIL import Image
from win32com.client import Dispatch
from flash_decks import (fit_s8,ROOT,MID,VIVA,PAGES,DIGESTS,NAMES,EXTRA,TEMP,OUT,script,partnames,
                           blob,digest,NS,E,openpyxl,SCREEN,refresh,latest_captures)


def verify(path,folder,viva):
    label="viva" if viva else "midterm"
    old=blob(VIVA if viva else MID)
    count,live=(30,20) if viva else (17,8)
    scriptrows=script(viva,folder)
    assert len(scriptrows)==count
    with ZipFile(path) as z:
        assert z.testzip() is None
        parts={k:z.read(k) for k in z.namelist()}
        assert len(parts)==len(z.namelist())
    approved={**old}
    if not viva:
        refresh(approved,False)
    screenfiles={"ppt/media/"+info[0]:info[1] for info in SCREEN[viva].values()}
    for k,v in old.items():
        if k in screenfiles:
            import hashlib
            assert hashlib.sha256(parts[k]).hexdigest()==latest_captures()["screen"][screenfiles[k]]["sha256"]
            continue
        if k.startswith(("ppt/slideLayouts/","ppt/slideMasters/","ppt/media/","ppt/notesMasters/","ppt/theme/")):
            assert parts[k]==v,k
    for n in parts:
        if n.endswith(".rels"):
            for rel in E.fromstring(parts[n]):
                target=rel.get("Target")
                if rel.get("TargetMode")=="External":
                    assert n in old and target.encode() in old[n]
                else:
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(posixpath.dirname(n)),target)).lstrip("/") in parts,(n,target)
    assert len(E.fromstring(parts['ppt/presentation.xml']).find("{*}sldIdLst"))==count
    for i in range(1,count+1):
        page,link,n,nr=partnames(i)
        slide=E.fromstring(parts[page])
        assert (slide.get("show")=="0")==(i>live)
        assert f"/notesSlide{i}.xml".encode() in parts[link]
        assert f"/slide{i}.xml".encode() in parts[nr]
        if not viva and i<=13:
            assert all(parts[x]==(fit_s8(old[x]) if i==8 and x==page else approved[x]) for x in partnames(i))
        ids=[f.get("id") for f in slide.findall('.//{*}cNvPr')]
        assert len(ids)==len(set(ids)),(path.name,i)
        nroot=E.fromstring(parts[n])
        body=nroot.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
        string=" ".join(x.text or "" for x in body.findall(".//{*}t"))
        row=scriptrows[i-1]
        norm=lambda s:" ".join(s.split())
        assert all(norm(row[k]) in norm(string) for k in ("en","cn","source")),(path.name,i,"notes differ")
        if i in PAGES[label]:
            k=PAGES[label].index(i)
            assert row["title"] in [x.text for x in slide.findall(".//{*}t")]
            assert len(slide.findall(".//{*}tbl"))==int(k>0)
            assert len(slide.findall(".//{*}chart"))==int(k==0)
            assert len(body.findall('.//{*}buChar'))==5
            pp=body.findall("{*}p")
            assert pp[0].find(".//{*}rPr").get("b")=="1"
            assert all(p.find(".//{*}t") is None for p in pp[-4:-2])
            assert pp[-2].find(".//{*}rPr").get("b")=="1"
    wb=openpyxl.load_workbook(BytesIO(parts['ppt/embeddings/Chart6.xlsx']))
    ws=wb["Data"]
    assert [(ws.cell(i,1).value,ws.cell(i,2).value) for i in [2,3]]==[("Flash alone",6),("Full system",52)]
    assert str(ws.cell(5,1).value).startswith("Source:")
    return dict(reference=DIGESTS[VIVA if viva else MID],slides=count,live=live,hidden=count-live,
                bilingual_notes=len(scriptrows),added_slides=PAGES[label],master_and_template_preserved=True,
                updated_capture_pages=list(SCREEN[viva]),capture_checks=latest_captures(),
                midterm_projection_check="pixel comparison outside the two updated demo pages" if not viva else "not applicable",seconds=sum(r["seconds"] for r in scriptrows),
                words=sum(len(r["en"].split()) for r in scriptrows if r["seconds"]))


def project(ppt,stats):
    output=ppt.with_suffix(".pdf")
    app=Dispatch("PowerPoint.Application")
    pres=app.Presentations.Open(str(ppt.resolve()),ReadOnly=True,Untitled=True,WithWindow=False)
    overflow=[]
    def test(sh,p,tag):
        if sh.HasTextFrame and sh.TextFrame.HasText:
            tr=sh.TextFrame.TextRange
            delta=(round(tr.BoundWidth-sh.Width,1),round(tr.BoundHeight-sh.Height,1))
            if max(delta)>1.2:
                overflow.append([p,tag,tr.Text[:50],*delta])
    try:
        assert pres.Slides.Count==stats['slides']
        for s in pres.Slides:
            ix=s.SlideIndex
            assert bool(s.SlideShowTransition.Hidden)==(ix>stats["live"])
            s.SlideShowTransition.Hidden=0
            for sh in s.Shapes:
                test(sh,ix,sh.Name)
                if sh.HasTable and ix in stats['added_slides']:
                    t=sh.Table
                    for a in range(t.Rows.Count):
                        for b in range(t.Columns.Count):
                            cell=t.Cell(a+1,b+1).Shape
                            test(cell,ix,f"row {a}, col {b}")
        pres.ExportAsFixedFormat(str(output.resolve()),2,2,0,1,1,-1,None)
    finally:
        pres.Saved=True
        pres.Close()
    return overflow


def inspect(ppt,stats,viva,preview):
    other=(VIVA if viva else MID).with_suffix(".pdf")
    cwd=ppt.parent
    overview=Image.new("RGB",(2*641,2*361),"#ecf1f4")
    clipped=[]
    with fitz.open(ppt.with_suffix(".pdf")) as doc,fitz.open(other) as original:
        assert len(doc)==stats["slides"]
        for i,p in enumerate(doc,1):
            png=p.get_pixmap(matrix=fitz.Matrix(4/3,4/3),alpha=False)
            png.save(preview/(ppt.stem+f"-{i:02d}.png"))
            if not viva and i<=13:
                old=original[i-1]
                previous=" ".join(old.get_text().split())
                assert previous.replace("December V4 Pro replay","26 Dec Flash replay")==" ".join(p.get_text().split()),i
                if i not in SCREEN[viva]:
                    assert old.get_pixmap(matrix=fitz.Matrix(4/3,4/3),alpha=False).digest==png.digest,(i,"Pixel change")
            if i in SCREEN[viva]:
                assert "Flash replay" in p.get_text() and not "Pro replay" in p.get_text()
            for x0,y0,x1,y1,s,*_ in p.get_text("words"):
                if min(x0,y0)<-0.1 or x1>p.rect.width+.1 or y1>p.rect.height+.1 or "�" in s:
                    clipped.append([i,s])
            if i in stats["added_slides"]:
                k=stats["added_slides"].index(i)
                if k==0:
                    words=p.get_text().replace(" ","")
                    assert "6/64" in words and "52/64" in words,words[:500]
                tile=p.get_pixmap(matrix=fitz.Matrix(2/3,2/3))
                overview.paste(Image.frombytes("RGB",(tile.width,tile.height),tile.samples),(k%2*641,k//2*361))
    overview.save(cwd/(ppt.stem+"-preview.png"))
    return clipped


def main():
    opts=ArgumentParser()
    opts.add_argument("--folder",type=Path,default=TEMP/"draft")
    opts.add_argument("--release",action="store_true")
    args=opts.parse_args()
    stats={}
    preview=args.folder/"previews"
    preview.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(NAMES):
        sp=args.folder/(name+".pptx")
        item=stats[name]=verify(sp,args.folder,bool(i))
        item["overflow"]=project(sp,item)
        item["clipped"]=inspect(sp,item,i,preview)
        item["sha256"]=digest(sp)
        item["pdf_sha256"]=digest(sp.with_suffix(".pdf"))
        print(name,item,flush=True)
    assert not any(v["overflow"] or v["clipped"] for v in stats.values()),"Check layout"
    (args.folder/"presentation_checks.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf8",newline="\n")
    if args.release:
        OUT.mkdir(exist_ok=True,parents=True)
        for name in NAMES:
            for item in (name+".pptx",name+".pdf",name+"-preview.png",name.replace("_EN","_CN_EN")+".md"):
                shutil.copyfile(args.folder/item,OUT/item)
        shutil.copyfile(args.folder/"presentation_checks.json",OUT/"presentation_checks.json")


if __name__=="__main__":
    main()
