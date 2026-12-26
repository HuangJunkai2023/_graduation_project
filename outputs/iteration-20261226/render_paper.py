"""Word export and physical page audit of the standalone and combined review drafts."""
from pathlib import Path
import re
import json
from hashlib import sha256
from zipfile import ZipFile
from lxml import etree
from PIL import Image,ImageDraw
import pymupdf as fitz
import win32com.client as com
from design import HERE, PRIVATE

ROOT=HERE/"report"
PRE=ROOT/"previews"
FILES=("OCS_Final_Report_EN","OCS_Submission_Review_Draft")


def word_pdf(paths):
    word = com.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for path in paths:
            doc = word.Documents.Open(str(path.resolve()),ConfirmConversions=False, ReadOnly=True,
                                      AddToRecentFiles=False, Visible=False)
            try:
                doc.Repaginate()
                doc.ExportAsFixedFormat(str(path.with_suffix(".pdf").resolve()),17,
                                        OpenAfterExport=False,OptimizeFor=0,CreateBookmarks=1)
            finally:
                doc.Close(False)
    finally:
        word.Quit()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inspect(file,tag):
    work=PRIVATE.parent/"paper"
    work.mkdir(exist_ok=True,parents=True)
    with fitz.open(file) as doc:
        panels=[]
        clipped=[]
        texts=[]
        glyphs=[]
        for ix,p in enumerate(doc):
            name=f"{tag}-{ix+1}.png"
            p.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(PRE/name)
            p.get_pixmap(matrix=fitz.Matrix(.95,.95)).save(work/name)
            page=Image.open(PRE/name).convert("RGB")
            page.thumbnail((290,378))
            panels.append(page)
            words=p.get_text("words")
            for w in words:
                if w[0]<0 or w[1]<0 or w[2]>p.rect.width+.2 or w[3]>p.rect.height+.2:
                    clipped.append((ix+1,w[4]))
            text=p.get_text()
            texts.append(" ".join(text.split()))
            if re.search("[\ufffd\u25a1]",text):
                glyphs.append(ix+1)
        w=310
        h=414
        cols=min(3,len(panels))
        sheet=Image.new("RGB",(w*cols,h*((len(panels)+cols-1)//cols)), "#e3eaed")
        draw=ImageDraw.Draw(sheet)
        for i,p in enumerate(panels):
            x=w*(i%cols)+10
            y=h*(i//cols)+10
            sheet.paste(p,(x,y))
            draw.text((x,y+382),f"{tag.upper()}  /  {i+1}",fill="#112c42")
        sheet.save(PRE/f"{tag}-overview.png")
    (work/(tag+".txt")).write_text("\n".join(f"---{i+1}---\n{t}" for i,t in enumerate(texts)),encoding="utf-8")
    for i,t in enumerate(texts):
        print(tag,i+1,len(t),t[66:102],t[-38:])
    return dict(pages=len(texts),sha256=digest(file),outside=clipped,
                suspect_glyphs=glyphs,words=[len(t.split()) for t in texts]),texts


def main():
    PRE.mkdir(parents=True,exist_ok=True)
    files=[ROOT/(f+".docx") for f in FILES]
    word_pdf(files)
    result={"renderer":"Microsoft Word PDF, print quality","documents":{}}
    for file,tag in zip(files,("report","assembly")):
        stats,pages=inspect(file.with_suffix(".pdf"),tag)
        combined=" ".join(pages)
        marker = lambda pattern: [i+1 for i,t in enumerate(pages) if re.search(pattern,t,re.I)]
        bounds=marker(r"V\.\s*Conclusion\b")
        last=marker(r"\bLO\s*16\b")
        end=marker(r"\[12\].{0,115}2809")
        stats.update(conclusion_start=bounds,lo16=last,last_ref=end,lo_labels=sorted(
            set(map(int,re.findall(r"\bLO\s*(\d+)\b",combined,re.I)))))
        stats["docx_sha256"]=digest(file)
        with ZipFile(file) as docx:
            xml = etree.fromstring(docx.read("word/document.xml"))
            maths=xml.findall(".//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath")
            assert ["".join(e.itertext()) for e in maths]==["(1−w)B+wD"]
            stats["editable_equations"]=len(maths)
        result["documents"][tag]=stats
        print("bounds",bounds,last,end,"LO",len(stats["lo_labels"]),"issues",stats["outside"],stats["suspect_glyphs"])
    single=result["documents"]["report"]
    assert single["pages"] <= 7 and single["last_ref"] == [single["pages"]]
    assert len(single["conclusion_start"]) == len(single["lo16"]) == 1
    assert 0 <= single["lo16"][0] - single["conclusion_start"][0] <= 1
    for stats in result["documents"].values():
        assert stats["lo_labels"] == list(range(1,17))
        assert not stats["outside"] and not stats["suspect_glyphs"]
    with fitz.open(files[0].with_suffix(".pdf")) as first, fitz.open(files[1].with_suffix(".pdf")) as assembly:
        region = fitz.Rect(0,50,612,792)
        for i,page in enumerate(first):
            assert page.get_text(clip=region) == assembly[i+2].get_text(clip=region)
            assert page.get_pixmap(clip=region).samples == assembly[i+2].get_pixmap(clip=region).samples
        assert sum(len(p.get_images()) for p in first)==3
        text_blocks=[" ".join(p.get_text().split()) for p in first]
        for number,title in [("I","First attempts"),("II","Claim support"),("III","Evidence for the sixteen")]:
            assert any(f"TABLE {number} {title}" in row for row in text_blocks)
        result["content_match_excluding_running_headers"] = True
    (HERE/"checks/paper.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    update_receipt(result)


def update_receipt(result):
    p=ROOT/"build_receipt.json"
    receipt=json.loads(p.read_text(encoding="utf-8"))
    assert receipt["report_sha256"]==result["documents"]["report"]["docx_sha256"]
    receipt.update(render_required=False,render_check="../checks/paper.json",
                   release="Review draft with provisional grades, not a student declaration")
    receipt["institutional_items_pending"]+=["student review of source and scores","personal reflection verification"]
    p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
