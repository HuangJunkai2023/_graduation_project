"""Editable PowerPoint graphics on the supplied SWJTU template masters. No flattened text."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
import re

from lxml import etree as E
from PIL import Image

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ROOT=BASE.parents[1]
SOURCE=ROOT/"outputs/closing/viva/OCS_Viva_EN.pptx"
ORIGINAL=ROOT/"docs/交大ppt模板-1.pptx"
SHOTS=ROOT/"project/qa_system/runtime/iteration-20261226/validation/show"
NAME="OCS_Viva_EN"
MAIN=19
A="http://schemas.openxmlformats.org/drawingml/2006/main"
P="http://schemas.openxmlformats.org/presentationml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PK="http://schemas.openxmlformats.org/package/2006/relationships"
CT="http://schemas.openxmlformats.org/package/2006/content-types"
NAVY="142E48"
BLUE="134D8F"
TEAL="006D69"
DARK="253D55"
NOTE="465F76"
GOLD="944709"
PALE="E8F0F8"
ICE="E0F1EE"
SILVER="F2F5F9"
WHITE="FFFFFF"
RULE="C5D6E5"
EMU=12700


def el(p,ns,tag,**kw):
    return E.SubElement(p,"{"+ns+"}"+tag,{k:str(v) for k,v in kw.items()})


def xml(t):
    return E.tostring(t,encoding="UTF-8",standalone=True,xml_declaration=True)


def cmp_sha(data):
    return sha256(data).hexdigest()


def read(p):
    return json.loads(p.read_text("utf-8-sig"))


def clock(seconds):
    return f"{seconds//60}:{seconds%60:02d}"


def note(t,i):
    return [f"{i:02d}  {t['title']}    ·    "+(clock(t["seconds"]) if t["seconds"] else "Backup"),
            "English",t["en"],"中文",t["cn"],"Evidence",t["source"]]


def rel(t,idx,typ,path):
    return el(t,PK,"Relationship",Id=idx,Type=R+"/"+typ,Target=path)


def note_xml(original,t,i):
    base=E.fromstring(original["ppt/notesSlides/notesSlide4_tf1.xml"])
    root=base.find(".//{*}ph[@type='body']").getparent().getparent().getparent()
    body=root.find("{*}txBody")
    for p in body.findall("{*}p"):
        body.remove(p)
    for k,line in enumerate(note(t,i)):
        p=el(body,A,"p")
        run=el(p,A,"r")
        f=el(run,A,"rPr",lang="zh-CN" if k in (3,4) else "en-US",
             sz=1150 if k!=6 else 1000,b=int(k in (0,1,3,5)))
        el(f,A,"latin",typeface="Calibri")
        el(f,A,"ea",typeface="Microsoft YaHei")
        el(run,A,"t").text=line
    relation=E.Element("{"+PK+"}Relationships",nsmap={None:PK})
    rel(relation,"rId1","notesMaster","../notesMasters/notesMaster1.xml")
    rel(relation,"rId2","slide",f"../slides/slide{i}.xml")
    return xml(base),xml(relation)


def frame(sp,x,y,w,h):
    tr=el(sp,A,"xfrm")
    el(tr,A,"off",x=round(x*EMU),y=round(y*EMU))
    el(tr,A,"ext",cx=round(w*EMU),cy=round(h*EMU))


class Slide:
    def __init__(self,original,work,i,card):
        self.idx=10
        self.work=work
        self.i=i
        self.labels=[]
        self.regions=[]
        n=card.get('template',4)
        self.slide=E.fromstring(original[f"ppt/slides/slide{n}.xml"])
        self.rels=E.fromstring(original[f"ppt/slides/_rels/slide{n}.xml.rels"])
        self.tree=self.slide.find(".//{*}spTree")
        for e in list(self.slide):
            if E.QName(e).localname not in ("cSld","clrMapOvr"):
                self.slide.remove(e)
        self.slide.attrib.pop("show",None)
        if i>MAIN:
            self.slide.set("show","0")
        for r in list(self.rels):
            if r.get("Type").endswith("notesSlide") or n==4 and r.get("Type").endswith("image"):
                self.rels.remove(r)
        rel(self.rels,"rIdNotes","notesSlide",f"../notesSlides/notesSlide{i}.xml")
        if n==4:
            for e in list(self.tree)[2:]:
                self.tree.remove(e)
            self.text(64,4,812,49,card["title"],26,WHITE,True,role="title")
            self.box(42,494,876,1,RULE)
            self.text(42,498,800,27,card["cite"],11.7,NOTE,role="foot")
            self.text(842,498,76,27,f"{i:02d} / {MAIN}" if i<=MAIN else f"APP. {i-MAIN}",
                      12,BLUE,True,"r",role="page")
        for x in self.tree.findall(".//{*}t"):
            if x.text in card.get("edits",{}):
                x.text=card["edits"][x.text]

    def shape(self,x,y,w,h,kind,colour=None,name="Shape"):
        assert min(x,y)>=0 and w>0 and h>0 and x+w<=960.1 and y+h<=540.1,(self.i,x,y,w,h)
        self.idx+=1
        sp=el(self.tree,P,"sp")
        nv=el(sp,P,"nvSpPr")
        el(nv,P,"cNvPr",id=self.idx,name=f"{name} {self.idx}")
        el(nv,P,"cNvSpPr",txBox=int(not colour))
        el(nv,P,"nvPr")
        prop=el(sp,P,"spPr")
        frame(prop,x,y,w,h)
        el(el(prop,A,"prstGeom",prst=kind),A,"avLst")
        if colour:
            el(el(prop,A,"solidFill"),A,"srgbClr",val=colour)
        else:
            el(prop,A,"noFill")
        el(el(prop,A,"ln",w=0),A,"noFill")
        return sp

    def text(self,x,y,w,h,value,size=20,color=NAVY,bold=False,align="l",role="body"):
        self.regions.append((x,y,w,h,str(value)[:35]))
        self.labels.append(dict(id=self.idx+1,text=value,size=size,role=role))
        sp=self.shape(x,y,w,h,"rect",name=role.capitalize())
        body=el(sp,P,"txBody")
        bp=el(body,A,"bodyPr",wrap="square",lIns=0,tIns=0,bIns=0,rIns=0,anchor="ctr",rtlCol=0)
        el(bp,A,"noAutofit")
        el(body,A,"lstStyle")
        for line in str(value).split("\n"):
            p=el(body,A,"p")
            pp=el(p,A,"pPr",algn=align,marL=0,indent=0)
            for tag in ("spcBef","spcAft"):
                el(el(pp,A,tag),A,"spcPts",val=0)
            el(pp,A,"buNone")
            r=el(p,A,"r")
            style=el(r,A,"rPr",lang="en-US",sz=round(size*100),b=int(bold),dirty=0)
            el(el(style,A,"solidFill"),A,"srgbClr",val=color)
            el(style,A,"latin",typeface="Calibri")
            el(style,A,"ea",typeface="Microsoft YaHei")
            el(r,A,"t").text=line

    def box(self,x,y,w,h,colour=PALE,kind="rect"):
        return self.shape(x,y,w,h,kind,colour,kind)

    def image(self,path,x,y,w,h,alt):
        path=Path(path)
        with Image.open(path) as img:
            ww,hh=img.size
        scale=min(w/ww,h/hh)
        x,y=x+(w-ww*scale)/2,y+(h-hh*scale)/2
        w,h=ww*scale,hh*scale
        self.regions.append((x,y,w,h,"Image "+alt[:17]))
        data=path.read_bytes()
        name=cmp_sha(data)[:16]+path.suffix
        self.work["ppt/media/"+name]=data
        self.idx+=1
        rid="rIdMedia"+str(self.idx)
        rel(self.rels,rid,"image","../media/"+name)
        sp=el(self.tree,P,"pic")
        nv=el(sp,P,"nvPicPr")
        el(nv,P,"cNvPr",id=self.idx,name="Figure "+str(self.idx),descr=alt)
        el(el(nv,P,"cNvPicPr"),A,"picLocks",noChangeAspect=1)
        el(nv,P,"nvPr")
        fill=el(sp,P,"blipFill")
        bl=el(fill,A,"blip")
        bl.set("{"+R+"}embed",rid)
        el(el(fill,A,"stretch"),A,"fillRect")
        prop=el(sp,P,"spPr")
        frame(prop,x,y,w,h)
        el(el(prop,A,"prstGeom",prst="rect"),A,"avLst")

    def lead(self,line):
        self.text(42,73,876,39,line,24,NAVY,True)

    def take(self,line,colour=TEAL):
        self.box(42,429,5,48,colour)
        self.text(59,423,859,59,line,18.5,colour,True)

    def table(self,x,y,widths,rows,h=44,highlight=None,size=18):
        for j,row in enumerate(rows):
            xpos=x
            for k,cell in enumerate(row):
                shade=BLUE if j==0 else ICE if k==highlight else SILVER if j%2 else WHITE
                self.box(xpos,y+h*j,widths[k]-1,h-1,shade)
                self.text(xpos+9,y+h*j+1,widths[k]-19,h-3,cell,size,
                          WHITE if not j else TEAL if k==highlight else NAVY,
                          not j or not k or k==highlight,"l" if not k else "ctr",role="cell")
                xpos+=widths[k]

    def finish(self):
        for j,(x,y,w,h,title) in enumerate(self.regions):
            for a,b,c,d,other in self.regions[:j]:
                overlap=(min(x+w,a+c)-max(x,a),min(y+h,b+d)-max(y,b))
                assert min(overlap)<0.15,(self.i,title,other,overlap)
        self.work[f"ppt/slides/slide{self.i}.xml"]=xml(self.slide)
        self.work[f"ppt/slides/_rels/slide{self.i}.xml.rels"]=xml(self.rels)
        return self.labels


def build(cards,draw):
    with ZipFile(SOURCE) as z, ZipFile(ORIGINAL) as school:
        original={name:z.read(name) for name in z.namelist()}
        match={cmp_sha(b) for k,b in original.items() if k.startswith("ppt/media/")} & {
            cmp_sha(school.read(k)) for k in school.namelist() if k.startswith("ppt/media/")}
        assert len(match)>=10
    work={k:v for k,v in original.items() if not k.startswith(("ppt/slides/","ppt/notesSlides/","ppt/media/image_"))}
    p=E.fromstring(work["ppt/presentation.xml"])
    rels=E.fromstring(work["ppt/_rels/presentation.xml.rels"])
    types=E.fromstring(work["[Content_Types].xml"])
    for item in list(types):
        if item.get("PartName","").startswith(("/ppt/slides/","/ppt/notesSlides/")):
            types.remove(item)
    for item in list(rels):
        if item.get("Type").endswith("/slide"):
            rels.remove(item)
    for ext in p.findall("{*}extLst"):
        p.remove(ext)
    ids=p.find("{*}sldIdLst")
    ids.clear()
    all_text={}
    script=["# OCS Viva · English and Chinese","\n英文主讲 19 页，含目录与四个过渡页。第 20 页起为隐藏备答。时长为练习分配，服从导师的实际安排。具体技术数字采用已冻结的初评和另行标识的补充实验。"]
    elapsed=0
    for i,card in enumerate(cards,1):
        s=Slide(original,work,i,card)
        draw(i,s)
        all_text[i]=s.finish()
        root,nr=note_xml(original,card,i)
        work[f"ppt/notesSlides/notesSlide{i}.xml"]=root
        work[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"]=nr
        link=f"rIdCard{i}"
        node=el(ids,P,"sldId",id=255+i)
        node.set("{"+R+"}id",link)
        rel(rels,link,"slide",f"slides/slide{i}.xml")
        for item in ["slide","notesSlide"]:
            el(types,CT,"Override",PartName=f"/ppt/{item}s/{item}{i}.xml",
               ContentType=f"application/vnd.openxmlformats-officedocument.presentationml.{item}+xml")
        stamp=clock(elapsed)+"–"+clock(elapsed+card["seconds"]) if i<=MAIN else "备答"
        elapsed+=card["seconds"]
        script.extend([f"\n## {i:02d}　{card['title']}　{stamp}\n",card["en"]+"\n",card["cn"]+"\n",
                       "依据见 "+card["source"].rstrip(".。")+"。"])
    count=sum(len(t["en"].split()) for t in cards[:MAIN])
    script.insert(2,f"\n主讲英文共 {count} 词，预计 {clock(elapsed)}。按空格分词，数字、缩写和页间停顿需本人实际计时。")
    (HERE/"OCS_Viva_CN_EN_Script.md").write_text("\n".join(script)+"\n",encoding="utf8",newline="\n")
    work["ppt/presentation.xml"]=xml(p)
    work["ppt/_rels/presentation.xml.rels"]=xml(rels)
    work["[Content_Types].xml"]=xml(types)
    metadata=E.fromstring(work["docProps/app.xml"])
    for e in list(metadata):
        tag=E.QName(e).localname
        if tag in ("Slides","Notes","HiddenSlides"):
            e.text=str(len(cards)-MAIN if tag=="HiddenSlides" else len(cards))
        if tag in ("HeadingPairs","TitlesOfParts"):
            metadata.remove(e)
    work["docProps/app.xml"]=xml(metadata)
    core=E.fromstring(work["docProps/core.xml"])
    for e in core:
        if E.QName(e).localname in ("title","creator","lastModifiedBy","modified","created"):
            e.text={"title":cards[0]["title"],"creator":"Junkai Huang","lastModifiedBy":"OCS project review"}.get(
                E.QName(e).localname,datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    work["docProps/core.xml"]=xml(core)
    generated=HERE/(NAME+".pptx")
    with ZipFile(generated,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for k,v in work.items():
            z.writestr(k,v)
    evidence=dict(main=MAIN,total=len(cards),words=count,target_s=elapsed,matched_school_assets=len(match),
                  slide_text_boxes_checked=sum(len(x) for x in all_text.values()),source=cmp_sha(ORIGINAL.read_bytes()))
    print(evidence)
    return evidence
