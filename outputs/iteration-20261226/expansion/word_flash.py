"""Print with Microsoft Word. Compare the combined and standalone papers, then release locally."""
from pathlib import Path
import json
import re
import argparse
from shutil import copyfile
import pymupdf as fitz
from PIL import Image
from win32com.client import DispatchEx
from paper_flash import sha, HASHES, FORM_SHA, WORK, OUT, STEMS, REFERENCES, load, HERE


def export():
    app=DispatchEx("Word.Application")
    app.Visible=False
    app.DisplayAlerts=0
    try:
        for stem in STEMS:
            path=(WORK/(stem+".docx")).resolve()
            before=sha(path)
            doc=app.Documents.Open(str(path),ConfirmConversions=False,ReadOnly=True,
                                   AddToRecentFiles=False,Visible=False)
            try:
                doc.Repaginate()
                doc.ExportAsFixedFormat(str(path.with_suffix(".pdf")),17,OpenAfterExport=False,
                                        OptimizeFor=0,CreateBookmarks=1)
            finally:
                doc.Close(False)
            assert before==sha(path)
    finally:
        app.Quit()


def bodytxt(p):
    parts=p.get_text("blocks",sort=False)
    return " ".join(" ".join(b[4] for b in parts if b[1]>48).split())


def render(name,tag):
    target=WORK/(name+".pdf")
    pages=[]
    summaries=[]
    trouble=[]
    with fitz.open(target) as doc:
        for i,page in enumerate(doc,1):
            text=bodytxt(page)
            pages.append(text)
            print(tag,i,len(text),text[:29],text[-32:],flush=True)
            for w in page.get_text("words"):
                if min(w[0],w[1])<0 or w[2]>page.rect.width+.2 or w[3]>page.rect.height+.2 or "�" in w[4]:
                    trouble.append((i,w[4][:45]))
            page.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(WORK/f"{tag}-{i}.png")
            summaries.append(dict(words=len(text.split()),text_start=text[:36],text_end=text[-36:]))
    return pages,dict(pages=len(pages),outside_or_bad=trouble,words=sum(x["words"] for x in summaries),
                pdf_sha256=sha(target),docx_sha256=sha(target.with_suffix(".docx")))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--release",action="store_true")
    p.add_argument("--saved-pdf",action="store_true")
    opts=p.parse_args()
    if not opts.saved_pdf:
        export()
    pages,r=render(STEMS[0],"paper")
    combined,a=render(STEMS[1],"review")
    alltext=" ".join(pages)
    flat=lambda x:"".join(x.replace("\xad","").split()).casefold()
    marker=lambda pattern:[i+1 for i,s in enumerate(pages) if re.search(pattern,s,re.I)]
    bounds=marker(r"V\.\s*Conclusion\b")
    outcomes=marker(r"LO\s*16")
    refs=marker(r"\[13\].{0,42}DeepSeek")
    print("pages",len(pages),len(combined),"conclusion",bounds,"LO16",outcomes,"last ref",refs)
    equal=flat(alltext)==flat(" ".join(combined[2:-1]))
    print("Same paper",equal)
    for i,pair in enumerate(zip(pages,combined[2:-1]),1):
        if flat(pair[0])!=flat(pair[1]):
            print("different page",i)
    assert len(pages)<=7 and len(combined)==len(pages)+3 and refs==[len(pages)]
    assert len(bounds)==len(outcomes)==1 and 0<=outcomes[0]-bounds[0]<=1
    assert equal and not a["outside_or_bad"] and not r["outside_or_bad"]
    assert all(key.casefold() in alltext.casefold() for key in ("Index Terms","Reflection","52/64","48/64","27/64",
                   "744","692","0.866","71.9","59.7","83.9","25 standards","1/80","12/12","32 answerable","eight indexed documents","deepseek-flash"))
    assert all(re.search(r"\bLO\s*"+str(i)+r"\b",alltext) for i in range(1,17))
    assert "Pending actual approval" in combined[0] and "Declaration of Academic Integrity" in combined[1]
    assert "portfolio evidence status" in combined[-1].casefold()
    assert [sha(f) for f in REFERENCES]==HASHES
    with (fitz.open(WORK/(STEMS[0]+".pdf")) as direct,
          fitz.open(WORK/(STEMS[1]+".pdf")) as bundle,
          fitz.open(REFERENCES[1].with_suffix(".pdf")) as original):
        px=lambda pdf,n: pdf[n].get_pixmap().digest
        assert all(px(direct,i)==px(bundle,i+2) for i in range(len(pages)))
        assert all(px(original,i)==px(bundle,i) for i in (0,1,-1))
    stamp=dict(renderer="Microsoft Word",paper=r,assembly=a,conclusion_pages=[bounds[0],outcomes[0]],
        full_paper_text_identical=equal,full_paper_pixels_identical_72dpi=True,
        administrative_pages_identical_72dpi=True,template_sha256=FORM_SHA,source_sha256=HASHES,
        only_edited_part="word/document.xml",editable_tables=4,outcome_rows=16,index_terms=True,
        keyed_citations=13,grading="assistant provisional",submit_ready=False)
    (WORK/"paper_checks.json").write_text(json.dumps(stamp,indent=2)+"\n",encoding="utf8",newline="\n")
    board=Image.new("RGB",(3*392,((len(pages)+2)//3)*504),"#e4e9ec")
    for i in range(len(pages)):
        with Image.open(WORK/f"paper-{i+1}.png") as tile:
            tile.thumbnail((382,494),Image.Resampling.LANCZOS)
            board.paste(tile,(i%3*392+5,i//3*504+5))
    board.save(WORK/"Report_overview.png")
    if opts.release:
        OUT.mkdir(exist_ok=True,parents=True)
        for fname in [n+ext for n in STEMS for ext in [".docx",".pdf"]]+["paper_checks.json","Report_overview.png"]:
            copyfile(WORK/fname,OUT/fname)


if __name__=="__main__":
    main()
