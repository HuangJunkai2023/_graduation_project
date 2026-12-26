"""Native objects for the SWJTU deck. Keep the existing layouts, master, theme and editable files."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re

from lxml import etree as E
from panel_copy import spoken_parts
from PIL import Image
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PK = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
NS = dict(p=P, a=A, c=C, r=R)
NAVY, BLUE, TEAL, RUST = "17334E", "154D8D", "006E64", "A23C15"
SKY, WHITE, LIGHT, GREY, RULE = "E8F1FC","FFFFFF","F2F6FA","3C5871","C1D4E6"
MINT, SAND, EMPH = "E8F5F1","FFF2E3","D8EAFD"
UNIT = 12700


def el(parent,ns,tag,**attr):
    return E.SubElement(parent, "{"+ns+"}"+tag, {k:str(v) for k,v in attr.items()})


def xml(node):
    return E.tostring(node,encoding="utf-8",xml_declaration=True,standalone=True)


def rel(root,rid,kind,target):
    assert all(item.get('Id')!=rid for item in root)
    el(root,PK,'Relationship',Id=rid,Type=R+'/'+kind,Target=target)


def place(parent,x,y,w,h,graphic=False):
    tr=el(parent,P if graphic else A,"xfrm")
    el(tr,A,"off",x=round(x*UNIT),y=round(y*UNIT))
    el(tr,A,"ext",cx=round(w*UNIT),cy=round(h*UNIT))


def fill(node,c):
    if c:
        el(el(node,A,'solidFill'),A,'srgbClr',val=c)
    else:
        el(node,A,"noFill")


def lines(body,value,size,color,bold,align,*,bullet=False,zh=False,ital=False):
    assert round(2*size)==2*size
    for part in str(value).split("\n"):
        p=el(body,A,'p')
        pp=el(p,A,'pPr',algn=align,marL=18*UNIT if bullet else 0,indent=-16*UNIT if bullet else 0)
        for tag in ('spcBef','spcAft'):
            el(el(pp,A,tag),A,'spcPts',val=0)
        if bullet:
            el(pp,A,'buFont',typeface='Arial')
            el(pp,A,'buChar',char='•')
        else:
            el(pp,A,'buNone')
        if part:
            run=el(p,A,'r')
            fmt=el(run,A,'rPr',lang='zh-CN' if zh else 'en-US',sz=round(size*100),b=int(bold),i=int(ital),dirty=0)
            fill(fmt,color)
            el(fmt,A,'latin',typeface='Calibri')
            el(fmt,A,'ea',typeface='Microsoft YaHei')
            el(run,A,'t').text=part
        else:
            el(p,A,"endParaRPr",sz=round(size*100))


def revise_notes(blobs,i,row):
    title,sec,en,cn,cue,source=row
    name=f"ppt/notesSlides/notesSlide{i}.xml"
    n=E.fromstring(blobs[name])
    tx=n.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
    for item in list(tx):
        if item.tag.endswith('}p'):tx.remove(item)
    lines(tx,"Notes",13,BLUE,True,'l')
    lines(tx,("Slide %d    %s"%(i, f"{sec} seconds" if sec else "Questions only")),11,GREY,True,'l',bullet=True)
    parts=spoken_parts(i)
    assert ' '.join(parts)==en
    if not sec:
        lines(tx,cn,13,NAVY,False,'l',bullet=True,zh=True)
    for part in parts:
        lines(tx,part,13 if sec else 12,NAVY,False,'l',bullet=True)
    if sec:
        lines(tx,"中文对照　"+cn,12,NAVY,False,'l',bullet=True,zh=True)
    lines(tx,"提示　"+cue,11,TEAL,False,'l',bullet=True,zh=True)
    lines(tx,'\n',8,NAVY,False,'l')
    lines(tx,"Sources",12,BLUE,True,'l')
    lines(tx,source,10,GREY,False,'l',bullet=True)
    blobs[name]=xml(n)


class Page:
    def __init__(self,parts,i,title,keep=False):
        self.parts,self.i=parts,i
        self.path=f'ppt/slides/slide{i}.xml'
        self.rpath=f'ppt/slides/_rels/slide{i}.xml.rels'
        self.sheet=E.fromstring(parts[self.path])
        self.rels=E.fromstring(parts[self.rpath])
        self.tree=self.sheet.find(".//{*}spTree")
        self.idx=1100
        self.content=[]
        self.roles=[]
        assert (self.sheet.get('show')=='0')==(i>8)
        if not keep:
            for child in list(self.tree)[2:]:
                self.tree.remove(child)
            for r in list(self.rels):
                if r.get('Type').split('/')[-1] in ('chart','image'):
                    self.rels.remove(r)
            self.text(71,4,623 if i>8 else 724,48,title,29,WHITE,True,role="Title")
            if i>8:
                self.text(702,14,86,29,"Backup",15,WHITE,True,"ctr",bg="28649B",role="Section")
        else:
            self.replace(401,title,role="Title")

    def find(self,idx):
        return next(e for e in list(self.tree)[2:] if e.find('.//{*}cNvPr').get('id')==str(idx))

    def replace(self,idx,text,size=None,role="Body"):
        item=self.find(idx)
        tx=item.find("./{*}txBody")
        assert tx is not None
        orig=tx.find(".//{*}rPr")
        st=(size or int(orig.get('sz'))/100,orig.find('.//{*}srgbClr').get('val'),
            orig.get('b')=='1',tx.find('.//{*}pPr').get('algn','l'))
        for p in tx.findall('{*}p'): tx.remove(p)
        lines(tx,text,*st)
        item.find('.//{*}cNvPr').set("name",role if role in ("Title","Subtitle","Panel heading") else f"{role} {idx}")

    def rect(self,x,y,w,h,role,sig):
        assert x>=0 and y>=0 and w>0 and h>0 and x+w<=960.01 and y+h<=540.01,(self.i,x,y,w,h,sig)
        self.idx+=1
        if role!='Rule':
            self.content.append((x,y,w,h,str(sig)[:30]))
        self.roles.append(dict(id=self.idx,role=role,position=[x,y,w,h]))
        return self.idx

    def text(self,x,y,w,h,val,size=19,color=NAVY,bold=False,al='l',*,bg=None,role='Body',ital=False):
        idx=self.rect(x,y,w,h,role,val)
        sp=el(self.tree,P,'sp')
        nv=el(sp,P,'nvSpPr')
        head=role in ('Title','Subtitle','Panel heading')
        if head:assert not val.endswith('.'),val
        el(nv,P,'cNvPr',id=idx,name=role if head else role+' '+str(idx))
        el(nv,P,'cNvSpPr',txBox=int(not bg))
        el(nv,P,'nvPr')
        pr=el(sp,P,'spPr')
        place(pr,x,y,w,h)
        el(el(pr,A,'prstGeom',prst="rect"),A,'avLst')
        fill(pr,bg)
        fill(el(pr,A,'ln',w=0),None)
        if role=="Rule":return
        tx=el(sp,P,'txBody')
        b=el(tx,A,'bodyPr',wrap="square",lIns=0,tIns=0,bIns=0,rIns=0,anchor="ctr")
        el(b,A,"noAutofit")
        el(tx,A,'lstStyle')
        lines(tx,val,size,color,bold,al,ital=ital)

    def rule(self,x,y,w,h=1):
        self.text(x,y,w,h,'',role='Rule',bg=RULE)

    def heading(self,x,y,w,val,size=21):
        self.text(x,y,w,34,val,size,BLUE,True,role='Panel heading')

    def ribbon(self,text,size=19):
        self.text(32,475,896,48,text,size,BLUE,True,'ctr',bg=SKY,role="Finding")

    def picture(self,name,x,y,w,h,alt,*,crop=None):
        blob=self.parts['ppt/media/'+name]
        with Image.open(BytesIO(blob)) as pic:
            ow,oh=pic.size
        l,t,r,b=(0,0,0,0) if not crop else crop
        iw,ih=ow*(1-l-r),oh*(1-t-b)
        scale=min(w/iw,h/ih)
        x,y=x+(w-iw*scale)/2,y+(h-ih*scale)/2
        w,h=iw*scale,ih*scale
        idx=self.rect(x,y,w,h,'Image',alt)
        rid=f"rIdClip{idx}"
        rel(self.rels,rid,'image','../media/'+name)
        pic=el(self.tree,P,'pic')
        nv=el(pic,P,'nvPicPr')
        el(nv,P,'cNvPr',id=idx,name="Source "+str(idx),descr=alt)
        el(el(nv,P,'cNvPicPr'),A,'picLocks',noChangeAspect=1)
        el(nv,P,'nvPr')
        bf=el(pic,P,'blipFill')
        el(bf,A,'blip').set('{'+R+'}embed',rid)
        if crop: el(bf,A,'srcRect',**{k:round(v*100000) for k,v in zip(('l','t','r','b'),crop)})
        el(el(bf,A,'stretch'),A,'fillRect')
        pr=el(pic,P,'spPr')
        place(pr,x,y,w,h)
        el(el(pr,A,'prstGeom',prst="rect"),A,'avLst')

    def gf(self,x,y,w,h,uri,name):
        idx=self.rect(x,y,w,h,'Exhibit',name)
        root=el(self.tree,P,'graphicFrame')
        nv=el(root,P,'nvGraphicFramePr')
        el(nv,P,'cNvPr',id=idx,name=name)
        el(nv,P,'cNvGraphicFramePr')
        el(nv,P,'nvPr')
        place(root,x,y,w,h,True)
        return el(el(root,A,'graphic'),A,'graphicData',uri=uri)

    def table(self,x,y,widths,data,rh=40,sz=18,high=(),*,name="Results",right=False,pad=9,changes=(),left=()):
        heights=[rh]*len(data) if isinstance(rh,(int,float)) else rh
        assert len(heights)==len(data)
        item=self.gf(x,y,sum(widths),sum(heights),A.rsplit("/",1)[0]+"/table",name)
        tbl=el(item,A,'tbl')
        el(tbl,A,'tblPr',firstRow="1",bandRow="0")
        grid=el(tbl,A,'tblGrid')
        for width in widths:el(grid,A,"gridCol",w=round(width*UNIT))
        for j,row in enumerate(data):
            assert len(row)==len(widths)
            tr=el(tbl,A,"tr",h=round(heights[j]*UNIT))
            for k,value in enumerate(row):
                tc=el(tr,A,'tc')
                tx=el(tc,A,"txBody")
                el(tx,A,"bodyPr")
                el(tx,A,"lstStyle")
                accent=j in high or (-k in high and k!=0)
                al='l' if k==0 or k in left else ('r' if right else 'ctr')
                color=WHITE if j==0 else (BLUE if accent else NAVY)
                shade=BLUE if j==0 else (EMPH if accent else LIGHT if j%2 else 'E9EFF6')
                if (j,k) in changes:
                    color,shade,accent=RUST,SAND,True
                lines(tx,value,sz,color,(j==0 or accent),al)
                pr=el(tc,A,'tcPr',marL=pad*UNIT,marR=pad*UNIT,marT=0,marB=0,anchor='ctr')
                for k0 in ('lnL','lnR','lnT','lnB'):fill(el(pr,A,k0,w=UNIT),WHITE)
                fill(pr,shade)

    def chart(self,num,x,y,w,h,title):
        gd=self.gf(x,y,w,h,C,title)
        rid="rIdChart"+str(num)
        rel(self.rels,rid,"chart",f"../charts/chart{num}.xml")
        el(gd,C,'chart').set("{"+R+"}id",rid)

    def save(self):
        for j,(x,y,w,h,subject) in enumerate(self.content):
            for a,b,c,d,other in self.content[:j]:
                ov=(min(x+w,a+c)-max(x,a),min(y+h,b+d)-max(y,b))
                if min(ov)>.1:
                    raise ValueError((self.i,subject,other,ov))
        self.parts[self.path]=xml(self.sheet)
        self.parts[self.rpath]=xml(self.rels)
        return self.roles


def edit_chart(parts,idx,title,categories,values,maximum,nfmt,source,*,color=BLUE,sz=19,external=False):
    """Adapt the original horizontal PowerPoint chart, including its re-openable spreadsheet."""
    path=f'ppt/charts/chart{idx}.xml'
    n=len(categories)
    assert n==len(values)
    if path not in parts:
        types=E.fromstring(parts['[Content_Types].xml'])
        el(types,CT,'Override',PartName='/'+path,ContentType='application/vnd.openxmlformats-officedocument.drawingml.chart+xml')
        parts['[Content_Types].xml']=xml(types)
    ch=E.fromstring(parts["ppt/charts/chart3.xml"])
    series=ch.find(".//{*}ser")
    for branch,place,entry in [('tx','B$1',[title]),('cat',f'A$2:$A${n+1}',categories),
                               ('val',f'B$2:$B${n+1}',values)]:
        part=series.find('./{*}'+branch)
        part.find('.//{*}f').text='Data!$'+place
        pool=part.find(".//{*}strCache") if branch!="val" else part.find(".//{*}numCache")
        for old in pool.findall('./{*}pt'):pool.remove(old)
        pool.find('./{*}ptCount').set('val',str(len(entry)))
        for i,v in enumerate(entry):el(el(pool,C,'pt',idx=i),C,'v').text=str(v)
    series.find('./{*}spPr/{*}solidFill/{*}srgbClr').set('val',color)
    for item in ch.xpath('//c:showPercent | //c:showBubbleSize | //c:varyColors | //c:roundedCorners',namespaces=NS):
        item.set("val","0")
    for ext in series.findall('./{*}extLst'):series.remove(ext)
    for e in ch.xpath('//c:dLbls/c:dLblPos',namespaces=NS):
        e.set('val','outEnd' if external else 'inEnd')
    series.find('.//{*}numFmt').set('formatCode',nfmt)
    series.find('.//{*}formatCode').text=nfmt
    for ft in ch.xpath('//a:defRPr',namespaces=NS):
        indata=ft.xpath('ancestor::c:dLbls',namespaces=NS)
        ft.set('sz',str(round(sz*100)))
        ft.set('b','1' if indata else '0')
        if indata:ft.find('./{*}solidFill/{*}srgbClr').set('val',NAVY if external else WHITE)
        for t in list(ft.findall('./{*}latin'))+list(ft.findall('./{*}ea')):ft.remove(t)
        el(ft,A,'latin',typeface='Calibri')
        el(ft,A,'ea',typeface='Microsoft YaHei')
    ax=ch.find('.//{*}valAx')
    ax.find('.//{*}numFmt').set("formatCode","0.00" if idx==4 else "0")
    ax.find('.//{*}max').set("val",str(maximum))
    ax.find('.//{*}majorUnit').set("val",str(maximum/4))
    ch.find('.//{*}gapWidth').set('val','45')
    ch.find('.//{*}date1904').set('val','0')
    parts[path]=xml(ch)
    rp=f"ppt/charts/_rels/chart{idx}.xml.rels"
    parts[rp]=parts["ppt/charts/_rels/chart3.xml.rels"].replace(b'Chart3.xlsx',f'Chart{idx}.xlsx'.encode())
    fname=f'ppt/embeddings/Chart{idx}.xlsx'
    wb=openpyxl.load_workbook(BytesIO(parts.get(fname,parts["ppt/embeddings/Chart3.xlsx"])))
    ws=wb["Data"]
    assert not any(c.data_type=='f' for row in ws for c in row)
    if idx==1:
        # Keep the original two rates together on a separate sheet, with their previous labels.
        ws.title="November rates"
        ws.column_dimensions["A"].width=22
        ws.column_dimensions["B"].width=18
        ws.column_dimensions["C"].width=33
        ws["A6"]="Source: November 2026 first attempts. Correctness grades remain provisional."
        for r in range(2,5):
            for k in (2,3):
                ws.cell(r,k).number_format='0.0%'
        ws=wb.create_sheet("Data",0)
    else:
        ws.delete_rows(1,ws.max_row)
    wb.active=0
    ws.column_dimensions["A"].width=31
    ws.column_dimensions["B"].width=35
    for i,row in enumerate([["Setting" if idx==2 else "Method" if idx in [1,5] else "Model",title]]+
                           list(zip(categories,values)),1):
        for k,s in enumerate(row,1):
            c=ws.cell(i,k,s)
            c.font=Font(name='Calibri',size=12,bold=i==1,color=WHITE if i==1 else NAVY)
            c.fill=PatternFill(patternType='solid',fgColor=BLUE if i==1 else LIGHT)
            c.alignment=Alignment(horizontal='left' if k==1 or i==1 else 'right')
            if k==2 and i>1:c.number_format=nfmt
    row=n+3
    ws.merge_cells(start_row=row,end_row=row,start_column=1,end_column=2)
    info=ws.cell(row,1,"Source: "+source)
    info.font=Font(name="Calibri",size=11,color=GREY,italic=True)
    info.alignment=Alignment(wrap_text=True,vertical='center')
    ws.row_dimensions[row].height=74
    data=BytesIO()
    wb.save(data)
    parts[fname]=data.getvalue()
