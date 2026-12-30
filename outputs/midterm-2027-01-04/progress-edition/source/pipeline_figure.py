"""Editable monochrome Word group for the implemented Streamlit pipeline."""
from lxml import etree as E

NS = {
    'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'wpg':'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup',
    'wps':'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
    'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
}


def tag(name):
    prefix, local = name.split(':')
    return '{'+NS[prefix]+'}'+local


def add(parent, element, **attrs):
    return E.SubElement(parent,tag(element),{
        tag(k) if ':' in k else k: str(v) for k,v in attrs.items()})


def word(parent, name, **attrs):
    return add(parent,'w:'+name,**{'w:'+k:v for k,v in attrs.items()})


def colour(parent, value):
    add(add(parent,'a:solidFill'),'a:srgbClr',val=value)


def emu(value):
    return round(value * 12700)


def pipeline(cell):
    width,height = 380,420
    para = word(cell,'p')
    pr = word(para,'pPr')
    word(pr,'snapToGrid',val=0)
    word(pr,'spacing',before=15,after=40,line=240,lineRule='auto')
    word(pr,'jc',val='center')
    run = word(para,'r')
    word(word(run,'rPr'),'sz',val=6)
    inline = E.SubElement(word(run,'drawing'),tag('wp:inline'),nsmap=NS,
                          distT='0',distB='0',distL='0',distR='0')
    add(inline,'wp:extent',cx=emu(width),cy=emu(height))
    add(inline,'wp:docPr',id=4100,name='Implemented QA pipeline',descr=(
        'Documents are indexed before search. The application resolves the edition, ranks '
        'passages, screens evidence, requests a draft and checks the answer before display.'))
    add(inline,'wp:cNvGraphicFramePr')
    graphic = add(add(inline,'a:graphic'),'a:graphicData',uri=NS['wpg'])
    grp = add(graphic,'wpg:wgp')
    add(grp,'wpg:cNvGrpSpPr')
    xf = add(add(grp,'wpg:grpSpPr'),'a:xfrm')
    for prefix in ('','ch'):
        add(xf,'a:'+('chOff' if prefix else 'off'),x=0,y=0)
        add(xf,'a:'+('chExt' if prefix else 'ext'),cx=emu(width),cy=emu(height))

    def shape(x,y,w,h,lines=(),kind='rect',header=False,dashed=False):
        assert 0<=x<x+w<=width and 0<=y<y+h<=height
        node = add(grp,'wps:wsp')
        add(node,'wps:cNvSpPr',txBox=int(bool(lines)))
        prop = add(node,'wps:spPr')
        tf = add(prop,'a:xfrm')
        add(tf,'a:off',x=emu(x),y=emu(y))
        add(tf,'a:ext',cx=emu(w),cy=emu(h))
        add(add(prop,'a:prstGeom',prst=kind),'a:avLst')
        colour(prop,'FFFFFF' if lines else '000000')
        ln = add(prop,'a:ln',w=emu(.85))
        if header or not lines:
            add(ln,'a:noFill')
        else:
            colour(ln,'000000')
            if dashed:
                add(ln,'a:prstDash',val='dash')
        if lines:
            box = word(add(node,'wps:txbx'),'txbxContent')
            for i, txt in enumerate(lines):
                p = word(box,'p')
                pp = word(p,'pPr')
                word(pp,'snapToGrid',val=0)
                word(pp,'spacing',before=0,after=0,line=260,lineRule='exact')
                word(pp,'jc',val='left' if header else 'center')
                r = word(p,'r')
                rp = word(r,'rPr')
                word(rp,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='宋体')
                if i==0:
                    word(rp,'b')
                word(rp,'color',val='000000')
                word(rp,'sz',val=22 if i==0 else 21)
                word(rp,'lang',val='en-GB')
                word(r,'t').text=txt
        settings = add(node,'wps:bodyPr',rot=0,vert='horz',wrap='square',
                       lIns='0',tIns=emu(max(0,(h-13*len(lines))/2)) if lines else 0,
                       rIns='0',bIns='0',anchor='t')
        add(settings,'a:noAutofit')

    def arrow(x,y,right=False):
        shape(x,y,15 if right else 9,9 if right else 12,kind='rightArrow' if right else 'downArrow')

    shape(1,0,378,18,['A.   Building the document index'],header=True)
    shape(1,21,100,52,['Import standards','PDF or DOCX'])
    arrow(104,42,True)
    shape(122,21,120,52,['Split into passages','Keep edition and','source location'])
    arrow(245,42,True)
    shape(263,21,116,52,['Index in SQLite','Store text and','BGE-M3 vectors'])
    shape(1,84,378,18,['B.   Answering a question in Streamlit'],header=True)
    flow=[
        ('Resolve the question','Use the question and prior turns'),
        ('Check the standard and edition','Restrict the search to eligible text'),
        ('Rank passages in the index','BM25, Dense or Hybrid'),
        ('Screen up to five passages','Apply the Evidence Gate'),
        ('Generate a draft with DeepSeek','Use permitted passages only'),
        ('Check citations and quantities','If valid, show the answer and source'),
    ]
    exits={
        0:('Unclear reference','Ask for clarification'),
        1:('Edition unavailable','Report the missing year'),
        3:('No passage qualifies','Stop before generation'),
        5:('Check fails','Withhold the answer'),
    }
    for i, texts in enumerate(flow):
        y = 107 + 54*i
        shape(1,y,208,39,texts)
        if i<5:
            arrow(100.5,y+40.5)
        if i in exits:
            arrow(215,y+15,True)
            shape(236,y,143,39,exits[i],dashed=True)
    return para
