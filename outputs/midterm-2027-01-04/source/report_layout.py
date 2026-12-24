"""WordprocessingML helpers for the original merged cells, inline figures and editable tables."""
from io import BytesIO
from zipfile import ZIP_DEFLATED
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
ink='000000'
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
        add(lines,side,val='single' if side in ['top','bottom'] else 'nil',sz=8,color=ink)
    add(pr,'tblLayout',type='fixed')
    mar=add(pr,'tblCellMar')
    for side in ['top','left','bottom','right']:add(mar,side,w=36 if side in ['top','bottom'] else 70,type='dxa')
    grid=add(t,'tblGrid')
    for width in widths:add(grid,'gridCol',w=width*20)
    for j,row in enumerate(rows):
        tr=add(t,'tr');tp=add(tr,'trPr');add(tp,'cantSplit')
        if not j:add(tp,'tblHeader')
        for k,(width,s) in enumerate(zip(widths,row)):
            tc=add(tr,'tc');prop=add(tc,'tcPr');add(prop,'tcW',w=width*20,type='dxa')
            if not j:add(add(prop,'tcBorders'),'bottom',val='single',sz=4,color=ink)
            p=paragraph(tc,270,align='left' if k==0 else 'center')
            text(p,s,22,ink,not j)
def pack(root):return E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
def fill(z,dest,root,rows):
    figs=figures()
    rels=E.fromstring(z.read('word/_rels/document.xml.rels'))
    manifest=E.fromstring(z.read('[Content_Types].xml'))
    if 'png' not in [x.get('Extension') for x in manifest]:manifest.insert(0,E.Element(ct+'Default',Extension='png',ContentType='image/png'))
    newrows=root.find('.//'+w+'tbl').findall(w+'tr')[3:]
    for i,(row,items) in enumerate(zip(newrows,sections)):
        prop=row.find(w+'trPr')
        if prop is None:prop=E.Element(w+'trPr');row.insert(0,prop)
        for child in list(prop):
            if child.tag in (w+'trHeight',w+'cantSplit'):prop.remove(child)
        add(prop,'cantSplit');add(prop,'trHeight',val=[10400,12950,12950,5690,5740][i],hRule='atLeast')
        cell=row.find(w+'tc');pr=cell.find(w+'tcPr')
        for child in list(pr):
            if child.tag in (w+'vAlign',w+'tcMar'):pr.remove(child)
        mar=add(pr,'tcMar')
        for side in ('left','right','top','bottom'):add(mar,side,w=180 if side in ('left','right') else 130,type='dxa')
        add(pr,'vAlign',val='top')
        ps=cell.findall(w+'p')
        head=''.join(t.text or '' for t in ps[0].iter(w+'t'))
        for p in ps:cell.remove(p)
        text(paragraph(cell,360,105),head,24,ink,True)
        for value in items:
            if isinstance(value,str):
                text(paragraph(cell,[326,324,302,315,309][i],120,align='both'),value,23)
            elif value[0]=='sub':
                text(paragraph(cell,330,60,45),value[1],24,ink,True)
            elif value[0]=='legend':
                p=paragraph(cell,267,60,10,'center')
                text(p,'Table '+str(value[1])+'.  ',21,ink,True);text(p,value[2],21,ink)
            elif value[0]=='table':
                table(cell,*value[1:]);paragraph(cell,115)
            else:
                _,key,n,caption=value
                data=figs[key]
                dest.writestr(f'word/media/ocs{n}.png',data,compress_type=ZIP_DEFLATED)
                E.SubElement(rels,base+'Relationship',Id=f'rIdFig{n}',Type=r+'/image',Target=f'media/ocs{n}.png')
                inline(paragraph(cell,None,30,70,'center'),n,caption,data)
                p=paragraph(cell,260,120,align='center')
                text(p,'Fig. '+str(n)+'.  ',21,ink,True);text(p,caption,21,ink)
    footer=E.Element(w+'ftr',nsmap={'w':w[1:-1]})
    p=paragraph(footer,245,align='center')
    add(p,'fldSimple',instr=' PAGE ')
    E.SubElement(rels,base+'Relationship',Id='rIdOcsFooter',Type=r+'/footer',Target='footer1.xml')
    E.SubElement(manifest,ct+'Override',PartName='/word/footer1.xml',ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml')
    sec=root.find('.//'+w+'sectPr')
    sec.insert(1,E.Element(w+'footerReference',{w+'type':'default','{'+r+'}id':'rIdOcsFooter'}))
    replacements={'word/document.xml':pack(root),'word/_rels/document.xml.rels':pack(rels),'[Content_Types].xml':pack(manifest)}
    hdr=E.fromstring(z.read('word/header1.xml'))
    picdata=hdr.find('.//{urn:schemas-microsoft-com:vml}imagedata')
    picdata.set('bilevel','t')
    picdata.set('grayscale','t')
    replacements['word/header1.xml']=pack(hdr)
    for file in z.infolist():dest.writestr(file,replacements.get(file.filename,z.read(file.filename)))
    dest.writestr('word/footer1.xml',pack(footer),compress_type=ZIP_DEFLATED)
