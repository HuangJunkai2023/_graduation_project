"""WordprocessingML helpers for the original merged cells, inline figures and editable tables."""
from io import BytesIO
from zipfile import ZIP_DEFLATED
from copy import deepcopy
from PIL import Image
from lxml import etree as E
from report_figures import figures
from report_text import sections
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
wp='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
a='{http://schemas.openxmlformats.org/drawingml/2006/main}'
pic='{http://schemas.openxmlformats.org/drawingml/2006/picture}'
r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
base='{http://schemas.openxmlformats.org/package/2006/relationships}'
ct='{http://schemas.openxmlformats.org/package/2006/content-types}'
blue='174D7D';teal='116962';ink='192D40'
def add(parent,tag,**args):return E.SubElement(parent,w+tag,{w+k:str(v) for k,v in args.items()})
def paragraph(cell,lh,after=0,before=0,align='left'):
    p=add(cell,'p');pr=add(p,'pPr')
    add(pr,'widowControl',val=0);add(pr,'snapToGrid',val=0)
    add(pr,'spacing',before=before,after=after,line=lh or 240,lineRule='exact' if lh else 'auto')
    add(pr,'jc',val=align)
    return p
def text(p,s,sz=22,color=ink,b=False,font='Times New Roman'):
    run=add(p,'r');pr=add(run,'rPr')
    add(pr,'rFonts',ascii=font,hAnsi=font,eastAsia='宋体')
    if b:add(pr,'b')
    add(pr,'color',val=color);add(pr,'sz',val=sz);add(pr,'lang',val='en-GB')
    t=add(run,'t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=s
def inline(p,n,caption,data,width=375):
    with Image.open(BytesIO(data)) as im:h=round(12700*width*im.height/im.width)
    dims=dict(cx=str(width*12700),cy=str(h))
    run=add(p,'r');add(add(run,'rPr'),'sz',val=7)
    e=E.SubElement
    item=e(add(run,'drawing'),wp+'inline',distT='0',distB='0',distL='0',distR='0',nsmap={'wp':wp[1:-1],'a':a[1:-1],'pic':pic[1:-1]})
    e(item,wp+'extent',dims)
    e(item,wp+'docPr',id=str(930+n),name='Fig. '+str(n),descr=caption)
    e(e(item,wp+'cNvGraphicFramePr'),a+'graphicFrameLocks',noChangeAspect='1')
    shape=e(e(e(item,a+'graphic'),a+'graphicData',uri=pic[1:-1]),pic+'pic')
    nv=e(shape,pic+'nvPicPr')
    e(nv,pic+'cNvPr',id=str(930+n),name=f'Figure{n}.png')
    e(nv,pic+'cNvPicPr')
    fill=e(shape,pic+'blipFill')
    e(fill,a+'blip',{'{'+r+'}embed':f'rIdFig{n}'})
    e(e(fill,a+'stretch'),a+'fillRect')
    pr=e(shape,pic+'spPr');xf=e(pr,a+'xfrm')
    e(xf,a+'off',x='0',y='0');e(xf,a+'ext',dims)
    e(e(pr,a+'prstGeom',prst='rect'),a+'avLst')
def table(cell,widths,rows):
    t=add(cell,'tbl');pr=add(t,'tblPr')
    add(pr,'tblW',w=sum(widths)*20,type='dxa');add(pr,'jc',val='center')
    lines=add(pr,'tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        add(lines,side,val='single' if side in ['top','bottom','insideH'] else 'nil',sz=4,color='C6D6E0')
    add(pr,'tblLayout',type='fixed')
    mar=add(pr,'tblCellMar')
    for side in ['top','left','bottom','right']:add(mar,side,w=36 if side in ['top','bottom'] else 70,type='dxa')
    grid=add(t,'tblGrid')
    for width in widths:add(grid,'gridCol',w=width*20)
    for j,row in enumerate(rows):
        tr=add(t,'tr')
        for k,(width,s) in enumerate(zip(widths,row)):
            tc=add(tr,'tc');prop=add(tc,'tcPr');add(prop,'tcW',w=width*20,type='dxa')
            add(prop,'shd',val='clear',fill=blue if not j else ('EEF4F8' if j%2 else 'FFFFFF'))
            p=paragraph(tc,246,align='left' if k==0 or k==4 and widths[4]>85 else 'center')
            text(p,s,19,'FFFFFF' if not j else ink,not j or k==0,'Arial')
def pack(root):return E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
def fill(z,dest,root,rows):
    figs=figures()
    rels=E.fromstring(z.read('word/_rels/document.xml.rels'))
    manifest=E.fromstring(z.read('[Content_Types].xml'))
    if 'png' not in [x.get('Extension') for x in manifest]:manifest.insert(0,E.Element(ct+'Default',Extension='png',ContentType='image/png'))
    for _ in range(2):
        continuation=deepcopy(rows[5])
        rows[5].addnext(continuation)
    newrows=root.find('.//'+w+'tbl').findall(w+'tr')[3:]
    for i,(row,items) in enumerate(zip(newrows,sections)):
        prop=row.find(w+'trPr')
        if prop is None:prop=E.Element(w+'trPr');row.insert(0,prop)
        for child in list(prop):
            if child.tag in (w+'trHeight',w+'cantSplit'):prop.remove(child)
        add(prop,'cantSplit');add(prop,'trHeight',val=[10400,12950,12950,12950,12950,4910,6590][i],hRule='atLeast')
        cell=row.find(w+'tc');pr=cell.find(w+'tcPr')
        for child in list(pr):
            if child.tag in (w+'vAlign',w+'tcMar'):pr.remove(child)
        mar=add(pr,'tcMar')
        for side in ('left','right','top','bottom'):add(mar,side,w=180 if side in ('left','right') else 130,type='dxa')
        add(pr,'vAlign',val='top')
        ps=cell.findall(w+'p')
        head=''.join(t.text or '' for t in ps[0].iter(w+'t'))+('（续）' if i in [3,4] else '')
        for p in ps:cell.remove(p)
        text(paragraph(cell,320,50),head,22,'111111',True)
        for value in items:
            if isinstance(value,str):
                text(paragraph(cell,[279,287,285,287,292,284,279][i],88,align='both'),value,22)
            elif value[0]=='sub':
                text(paragraph(cell,314,55,55),value[1],23,blue,True,'Arial')
            elif value[0]=='legend':
                p=paragraph(cell,246,50,65)
                text(p,'Table '+str(value[1])+'.  ',19,teal,True,'Arial');text(p,value[2],20,ink)
            elif value[0]=='table':
                table(cell,*value[1:]);paragraph(cell,115)
            else:
                _,key,n,caption=value
                data=figs[key]
                dest.writestr(f'word/media/ocs{n}.png',data,compress_type=ZIP_DEFLATED)
                E.SubElement(rels,base+'Relationship',Id=f'rIdFig{n}',Type=r+'/image',Target=f'media/ocs{n}.png')
                inline(paragraph(cell,None,30,70,'center'),n,caption,data)
                if key=='041':
                    p=paragraph(cell,None,50,75,'center')
                    text(p,'Original PDF, p. 10     ',19,blue,True,'Arial')
                    data=figs['symbol']
                    dest.writestr('word/media/ocs10.png',data,compress_type=ZIP_DEFLATED)
                    E.SubElement(rels,base+'Relationship',Id='rIdFig10',Type=r+'/image',Target='media/ocs10.png')
                    inline(p,10,'Magnified detail of the plus-or-minus sign in clause 5.6.2',data,51)
                    text(p,'          Extracted text     ',19,blue,True,'Arial')
                    text(p,'士3%',30,'953D1D',True,'Arial')
                p=paragraph(cell,238,114)
                text(p,'Fig. '+str(n)+'.  ',19,teal,True,'Arial');text(p,caption,20,'334D61')
    footer=E.Element(w+'ftr',nsmap={'w':w[1:-1]})
    p=paragraph(footer,245,align='center')
    text(p,'SWJTU–Leeds Joint School     /     Midterm report      ·      ',17,'4C6475',False,'Arial')
    add(p,'fldSimple',instr=' PAGE ')
    E.SubElement(rels,base+'Relationship',Id='rIdOcsFooter',Type=r+'/footer',Target='footer1.xml')
    E.SubElement(manifest,ct+'Override',PartName='/word/footer1.xml',ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml')
    sec=root.find('.//'+w+'sectPr')
    sec.insert(1,E.Element(w+'footerReference',{w+'type':'default','{'+r+'}id':'rIdOcsFooter'}))
    replacements={'word/document.xml':pack(root),'word/_rels/document.xml.rels':pack(rels),'[Content_Types].xml':pack(manifest)}
    for file in z.infolist():dest.writestr(file,replacements.get(file.filename,z.read(file.filename)))
    dest.writestr('word/footer1.xml',pack(footer),compress_type=ZIP_DEFLATED)
