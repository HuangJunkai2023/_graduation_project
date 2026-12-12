"""Add two PowerPoint custom shows and the corresponding optional short wording to each notes page."""
import json
from pathlib import Path, PurePosixPath
import posixpath
import zipfile
from lxml import etree as E

HERE = Path(__file__).resolve().parent
DECK = HERE.parent/"OCS_Midterm_Defense_EN_v2.pptx"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

def relationships(archive, part):
    path = PurePosixPath(part)
    rel = path.parent/"_rels"/(path.name+".rels")
    root = E.fromstring(archive.read(rel.as_posix()))
    return {el.get("Id"):(posixpath.normpath(posixpath.join(str(path.parent),el.get("Target"))).lstrip("/"),el.get("Type").split("/")[-1]) for el in root if el.get("TargetMode")!="External"}

def serialize(xml):
    return E.tostring(xml, encoding="UTF-8",xml_declaration=True, standalone=True)

def finalize():
    rows = json.loads((HERE/"talk.json").read_text(encoding="utf-8"))
    tmp = DECK.with_suffix(".pending")
    with zipfile.ZipFile(DECK) as src, zipfile.ZipFile(tmp,"w") as dst:
        pres = E.fromstring(src.read("ppt/presentation.xml"))
        ids = [el.get("{"+R+"}id") for el in pres.find("{"+P+"}sldIdLst")]
        assert len(ids)==len(rows)==20
        show_tag = "{"+P+"}custShowLst"
        previous = pres.find(show_tag)
        if previous is not None:
            pres.remove(previous)
        shows = E.Element(show_tag)
        pres.insert(pres.index(pres.find("{"+P+"}notesSz"))+1,shows)
        for n,name,numbers in ((0,"Full briefing",range(1,17)),(1,"Five-minute route",[r["page"] for r in rows if r["short_en"]])):
            show = E.SubElement(shows,"{"+P+"}custShow",name=name,id=str(n))
            listing = E.SubElement(show,"{"+P+"}sldLst")
            for i in numbers:
                E.SubElement(listing,"{"+P+"}sld").set("{"+R+"}id",ids[i-1])
        updates = {"ppt/presentation.xml":serialize(pres)}
        slides = relationships(src,"ppt/presentation.xml")
        for row,rid in zip(rows,ids):
            slide = slides[rid][0]
            note = next(part for part,typ in relationships(src,slide).values() if typ=="notesSlide")
            root = E.fromstring(src.read(note))
            bodies = root.xpath('//*[local-name()="sp" and .//*[local-name()="ph" and @type="body"]]/*[local-name()="txBody"]')
            assert len(bodies)==1
            body=bodies[0]
            marker="Five-minute route"
            ps=body.findall("{"+A+"}p")
            old=next((el for el in ps if "".join(el.itertext())==marker),None)
            if old is not None:
                while old.getnext() is not None:
                    body.remove(old.getnext())
                body.remove(old)
            if row["page"]<=16:
                optional = [marker, row["short_zh"],row["short_en"]] if row["short_en"] else [marker,"五分钟路线从第 6 页跳到第 8 页。","The short route resumes on slide 8."]
                for content in optional:
                    p=E.SubElement(body,"{"+A+"}p")
                    r=E.SubElement(p,"{"+A+"}r")
                    E.SubElement(r,"{"+A+"}t").text=content
            updates[note]=serialize(root)
        for part in src.infolist():
            dst.writestr(part,updates.get(part.filename,src.read(part.filename)))
    tmp.replace(DECK)

if __name__=="__main__":
    finalize()
