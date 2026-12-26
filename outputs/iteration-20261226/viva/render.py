"""PowerPoint export of every page with notes, visibility and content checks."""
from io import BytesIO
from pathlib import PurePosixPath
from zipfile import ZipFile
import posixpath
import re
import json
from lxml import etree as E
from PIL import Image,ImageDraw
import pymupdf as fitz
from win32com.client import Dispatch
from deck import HERE,BASE,MAIN,NAME,ORIGINAL,note,cmp_sha
from talk import CARDS

PRE=HERE/"previews"
PPT=HERE/(NAME+".pptx")
PDF=PPT.with_suffix(".pdf")


def document_checks():
    all_text=0
    selected=0
    with ZipFile(PPT) as z,ZipFile(ORIGINAL) as tmpl:
        assert z.testzip() is None
        for member in z.namelist():
            if member.endswith(".rels"):
                for rel in E.fromstring(z.read(member)):
                    if rel.get("TargetMode")=="External":
                        raise ValueError("Unexpected external relationship")
                    path=posixpath.normpath(posixpath.join(posixpath.dirname(posixpath.dirname(member)),
                                            rel.get("Target"))).lstrip("/")
                    assert path in z.namelist(),(member,path)
        for ix,card in enumerate(CARDS,1):
            slide=E.fromstring(z.read(f"ppt/slides/slide{ix}.xml"))
            assert (slide.get("show")=="0")==(ix>MAIN)
            ids=[s.get("id") for s in slide.findall(".//{*}cNvPr")]
            assert len(ids)==len(set(ids)),(ix,ids)
            textbox=E.fromstring(z.read(f"ppt/notesSlides/notesSlide{ix}.xml"))
            body=textbox.find(".//{*}ph[@type='body']").getparent().getparent().getparent()
            got=[p.text for p in body.findall(".//{*}t")]
            assert got==note(card,ix),(ix,got)
            words=slide.findall(".//{*}t")
            all_text+=len(words)
            if ix==20:
                from build import STAT,COLS,frac
                data=[t.text for t in words]
                for c,arm in enumerate(COLS):
                    for k,key in enumerate(("recall_at_5","answer_correctness","citation_support","wrong_edition_rate",
                                            "refusal_recall","false_refusal","unsupported_answer_incidence")):
                        assert data[10+6*k+c]==frac(arm,key),(data[:15],k,c)
                        selected+=1
        images=lambda f:{cmp_sha(f.read(n)) for n in f.namelist() if n.startswith("ppt/media/")}
        matched=len(images(z)&images(tmpl))
        assert matched>=10
    return dict(slides=len(CARDS),main=MAIN,appendix=len(CARDS)-MAIN,matched_template_images=matched,
                notes_match=len(CARDS),total_text_runs=all_text,verified_results_cells=selected,
                seconds=sum(x["seconds"] for x in CARDS),english_words=sum(len(x["en"].split()) for x in CARDS[:MAIN]))


def render():
    info=document_checks()
    # Speaker notes are not on the projected PDF. Reuse a previous export only
    # after verifying a fresh Office export has identical content and images.
    previous=PDF.read_bytes() if PDF.is_file() else None
    overflow=[]
    pres=Dispatch("PowerPoint.Application").Presentations.Open(str(PPT),ReadOnly=True,Untitled=True,WithWindow=False)
    try:
        assert pres.Slides.Count==len(CARDS)
        for s in pres.Slides:
            assert bool(s.SlideShowTransition.Hidden)==(s.SlideIndex>MAIN)
            s.SlideShowTransition.Hidden=0
            for sh in s.Shapes:
                if sh.HasTextFrame and sh.TextFrame.HasText:
                    tr=sh.TextFrame.TextRange
                    height=tr.BoundHeight-sh.Height
                    width=tr.BoundWidth-sh.Width
                    if height>1.3 or width>1.3:
                        overflow.append((s.SlideIndex,sh.Name,tr.Text[:45], round(height,1),round(width,1)))
        print("Text overflows",overflow)
        pres.ExportAsFixedFormat(str(PDF),2,2,0,1,1,-1,None)
    finally:
        pres.Saved=True
        pres.Close()
    if previous:
        with fitz.open(stream=previous,filetype="pdf") as old, fitz.open(PDF) as new:
            same=len(old)==len(new) and all(
                a.rect==b.rect and a.get_text()==b.get_text() and
                a.get_pixmap(matrix=fitz.Matrix(2,2)).digest==b.get_pixmap(matrix=fitz.Matrix(2,2)).digest
                for a,b in zip(old,new))
        if same:
            PDF.write_bytes(previous)
            print("PowerPoint re-export matches every page. Retained original PDF bytes.")
    PRE.mkdir(exist_ok=True)
    outside=[]
    missing=[]
    with fitz.open(PDF) as pdf:
        assert len(pdf)==len(CARDS)
        for row in range(0,len(pdf),9):
            overview=Image.new("RGB",(3*466,3*285),"#EDF1F6")
            draw=ImageDraw.Draw(overview)
            for i in range(row,min(row+9,len(pdf))):
                p=pdf[i]
                assert p.rect.width/p.rect.height==16/9
                rendered=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5))
                path=PRE/f"{i+1:02d}.png"
                rendered.save(path)
                thumb=Image.open(path).convert("RGB")
                thumb.thumbnail((452,255))
                x,y=(i%3)*466+7,((i-row)//3)*285+6
                overview.paste(thumb,(x,y))
                draw.text((x,y+259),f"{i+1:02d}",fill="#142E48")
                text=p.get_text()
                if "\ufffd" in text or "\u25a1" in text:
                    missing.append(i+1)
                for x0,y0,x1,y1,word,*_ in p.get_text("words"):
                    if x0<-.3 or y0<-.3 or x1>p.rect.width+.3 or y1>p.rect.height+.3:
                        outside.append((i+1,word))
            overview.save(PRE/f"overview-{row//9+1}.png")
    print(info,missing,outside[:8])
    assert not missing and not outside and not overflow
    info.update(powerpoint_text_overflow=overflow,pdf_glyph_issues=missing,pdf_outside=outside,
                pptx_sha256=cmp_sha(PPT.read_bytes()),pdf_sha256=cmp_sha(PDF.read_bytes()))
    (BASE/"checks/viva.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    render()
