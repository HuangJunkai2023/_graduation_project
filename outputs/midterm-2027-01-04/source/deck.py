"""Revise the local native SWJTU deck. Keep its actual masters and theme. Windows PowerPoint for final layout."""
from pathlib import Path
import re,json,sys,zipfile,posixpath
import win32com.client as com
from lxml import etree as E
from PIL import Image
from copy import deepcopy
O=Path(__file__).resolve().parents[1]
M=O.parent/'midterm-ready'
R=O.parents[1]
W=R/'project/qa_system/runtime/midterm-ready'
W.mkdir(parents=True,exist_ok=True)
template=R/'docs/交大ppt模板-1.pptx'
ppt=O/'show/OCS_Midterm_5min_EN.pptx'
rows=[line.split('|') for line in (O/'source/talk.txt').read_text(encoding='utf8').splitlines()]
assert len(rows)==19 and all(len(v)==6 for v in rows)
plan=[13,6,3,26,31,4,38,4,35,37,33,4,34,7]
assert sum(plan)==275
order=[1,2,3,4,8,7,9,10,11,12,13,14,16,17,19,20,6,15,22]
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def pack(t):return E.tostring(t,encoding='UTF-8',xml_declaration=True,standalone=True)
def tm(s):return '%d:%02d'%divmod(s,60)
def edit(n,v):
    ts=n.findall('.//'+A+'t')
    ts[0].text=v
    for item in ts[1:]:item.text=''
def notes(book,i):
    body=book.xpath('//*[local-name()="sp" and .//*[local-name()="ph" and @type="body"]]/*[local-name()="txBody"]')[0]
    for p in body.findall(A+'p'):body.remove(p)
    def line(s='',heading=False):
        p=E.SubElement(body,A+'p')
        if not s:return
        pr=E.SubElement(p,A+'pPr')
        if heading:E.SubElement(pr,A+'buNone')
        else:
            pr.set('marL','206000');pr.set('indent','-172000');E.SubElement(pr,A+'buChar',char='•')
        run=E.SubElement(p,A+'r')
        E.SubElement(run,A+'rPr',lang='en-GB' if s.isascii() else 'zh-CN',sz='1200',b='1' if heading else '0')
        E.SubElement(run,A+'t').text=s
    title,_,en,cn,cue,source=rows[i-1]
    line('English  '+(tm(sum(plan[:i-1]))+' – '+tm(sum(plan[:i])) if i<=14 else ' / Q&A'),True)
    line(en);line('中文对照',True);line(cn);line(cue);line();line();line('Sources',True);line(source)
def stage():
    with zipfile.ZipFile(template) as z:
        assert E.fromstring(z.read('ppt/presentation.xml')).find(P+'sldSz').get('cx')=='12192000'
    with zipfile.ZipFile(M/'OCS_Midterm_Defense_EN.pptx') as src,zipfile.ZipFile(W/'stage.pptx','w') as out:
        change={}
        for i,old in enumerate(order,1):
            key=f'ppt/slides/slide{old}.xml'
            slide=E.fromstring(src.read(key));tree=slide.find('.//'+P+'spTree')
            rels=E.fromstring(src.read(f'ppt/slides/_rels/slide{old}.xml.rels'))
            note=posixpath.normpath(posixpath.join('ppt/slides',next(x.get('Target') for x in rels if x.get('Type').endswith('/notesSlide'))))
            book=E.fromstring(src.read(note));notes(book,i);change[note]=pack(book)
            if i==2:
                for j,ref in zip([10,12,14,16],[3,6,8,12]):edit(tree[j],rows[ref-1][0])
            elif i in (3,6,8,12):
                edit(tree[7],rows[i-1][0])
                edit(tree[8],{3:'A working system with traceable answers',6:'Two different requirements on one page',8:'Five configurations on the same 80 questions',12:'What works today and what needs review'}[i])
                if i==12:tree.remove(tree[9])
            elif i==14:edit(tree[10],'Readers can check the source behind an answer.')
            elif i!=1:
                edit(tree[5],f'{i:02d} / 19')
                edit(tree[2],rows[i-1][0])
                if i in [4,7,16,17]:
                    for obj in list(tree)[6:]:tree.remove(obj)
                if i==4:edit(tree[4],'Saved V4 Pro response, item 003, 12 December 2026. TB/T 2074-2020, PDF page 6.')
                if i==7:edit(tree[4],'Item 041. November retrieval comparison and December V4 Pro replay. TB/T 2074-2020, PDF page 10.')
                if i==9:edit(tree[4],'November Flash experiment. The same assistant prepared questions and scored responses. Independent review is pending.')
                if i==13:tree.remove(tree[8])
                if i==15:
                    edit(tree[2],'How the system combines retrieval scores')
                    edit(tree[8],'Item 041 at w = 0.50 gives 0.873 for accuracy and 0.859 for torque tolerance.')
                if i==16:edit(tree[4],'Fixed candidate lists from the November experiment. The replay changes only the gate decision and does not regenerate answers.')
                if i==17:edit(tree[4],'Separate BM25 diagnostic, TB/T 2073 and 2074, 2010 and 2020 editions. Each excerpt includes the standard and year.')
                if i==18:edit(tree[2],'Pro matched six more target quotations')
                if i==19:
                    edit(tree[2],'Five hits fell short of a complete answer')
                    edit(tree[4],'B3 first attempts. The same assistant prepared questions and scored 296 distinct outputs across five configurations.')
                    edit(tree[19],'Independent review of')
                    edit(tree[20],'20 cases is pending.')
            change[key]=pack(slide)
        for file in src.infolist():out.writestr(file,change.get(file.filename,src.read(file.filename)))
BLUE='134C91'; INK='162F48'; TEAL='087C78'; RUST='A55017'; GRAY='49647B'
def rgb(h):return int.from_bytes(bytes.fromhex(h),'little')
def populate(d):
    for i in range(d.SlideShowSettings.NamedSlideShows.Count,0,-1):d.SlideShowSettings.NamedSlideShows(i).Delete()
    ids=[d.Slides(i).SlideID for i in order]
    for i in range(d.Slides.Count,0,-1):
        if d.Slides(i).SlideID not in ids:d.Slides(i).Delete()
    for i,sid in enumerate(ids,1):
        slide=d.Slides.FindBySlideID(sid);slide.MoveTo(i)
        slide.SlideShowTransition.Hidden=0
        slide.SlideShowTransition.AdvanceOnTime=0
        slide.SlideShowTransition.AdvanceOnClick=-1
        def text(x,y,w,s,pt=20,color=INK,bold=False,align=1):
            t=slide.Shapes.AddTextbox(1,x,y,w,pt*1.45)
            f=t.TextFrame;f.AutoSize=0;f.WordWrap=0
            f.MarginTop=f.MarginBottom=f.MarginLeft=f.MarginRight=0
            r=f.TextRange;r.Text=s;r.Font.Name='Arial';r.Font.Size=pt;r.Font.Bold=-1 if bold else 0
            r.Font.Color.RGB=rgb(color);r.ParagraphFormat.Alignment=align
            t.Name='Evidence '+str(t.Id)
            if r.BoundWidth>w+3:print('Width',i,round(r.BoundWidth),w,s)
        def pic(file,x,y,w):
            p=O/'show'/file if not isinstance(file,Path) else file
            with Image.open(p) as im: h=w*im.height/im.width
            slide.Shapes.AddPicture(str(p),0,-1,x,y,w,h)
        if i==4:
            text(42,85,884,'How does the tightening torque test work?',26,BLUE,True)
            pic('003.png',42,157,596)
            for y,num,label,content in [(147,'01','Requested edition','TB/T 2074-2020'),(260,'02','Cited answer','Test method and checks'),(373,'03','Source location','Open PDF page 6')]:
                text(657,y,37,num,17,TEAL,True);text(695,y,231,label,19,BLUE,True)
                text(695,y+34,231,content,18)
        if i==7:
            text(42,82,885,'How accurate must the torque instrument be?',25,BLUE,True)
            pic('041.png',42,151,552)
            text(628,145,275,'Text layer',17,RUST,True);text(786,145,131,'PDF page 10',17,TEAL,True)
            text(631,184,130,'士3%',34,RUST,True)
            pic(O.parent/'midterm-v2/source/assets/symbol.png',786,183,97)
            text(625,258,310,'The check could not verify',19,INK)
            text(625,286,312,'the plus or minus sign.',19,INK)
            text(42,377,425,'Dense found the assembly tolerance',20,RUST,True)
            text(42,415,418,'A torque value in N·m',21)
            text(492,377,433,'Hybrid found the instrument accuracy',20,TEAL,True)
            text(492,415,427,'A percentage in clause 5.6.2',21)
        if i==13:pic('079.png',42,167,529)
        if i==16:
            text(42,86,875,'Keep a passage if either threshold is met',25,BLUE,True)
            text(42,134,884,'Term coverage ≥ 0.20   or   raw cosine similarity ≥ 0.50',23)
            for x,h,num,s1,s2 in [(42,'64 answerable questions','320 of 320','Every candidate passed.','All five passed on item 050.'),(500,'16 unanswerable questions','28 of 50','The gate removed 22 passages.','Four questions skipped generation.')]:
                text(x,214,420,h,21,TEAL,True);text(x,253,420,num,35,BLUE,True)
                text(x,317,430,s1,19);text(x,346,430,s2,19)
            text(42,417,888,'Both settings gave one unsupported answer in 80, on the same device mix-up.',20,RUST,True)
        if i==17:
            text(42,85,884,'A clause number can refer to different tests',26,BLUE,True)
            for x,year,test,val,num in [(42,2010,'Transmission efficiency','Year filter off','13 of 16'),(500,2020,'Dropper fatigue','Year filter on','16 of 16')]:
                text(x,158,429,f'TB/T 2074-{year}, clause 3.8',20,TEAL,True)
                text(x,196,430,test,24,INK,True)
                text(x,280,395,val+' (both editions)',19,GRAY,True)
                text(x,317,410,num,34,BLUE,True)
            text(42,410,885,'The top result had to match both the clause and the requested edition.',20,INK)
            text(42,447,885,'This comparison covers eight paired topics and tests retrieval only.',19,RUST,True)
    settings=d.SlideShowSettings;settings.RangeType=2;settings.StartingSlide=1;settings.EndingSlide=14
def main():
    stage()
    app=com.Dispatch('PowerPoint.Application')
    d=app.Presentations.Open(str(W/'stage.pptx'),0,-1,0)
    try:
        populate(d);d.SaveAs(str(ppt),24)
    finally:
        d.Saved=-1;d.Close()
    d=app.Presentations.Open(str(ppt),-1,0,0)
    try:
        print('Saved show',d.SlideShowSettings.RangeType,d.SlideShowSettings.EndingSlide)
        assert d.Slides.Count==19
        d.SaveAs(str(ppt.with_suffix('.pdf')),32)
    finally:d.Close()
if __name__=='__main__':main()
