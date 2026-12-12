"""Populate the nine-slide original SWJTU template through PPT Master's native round trip."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
from lxml import etree as ET
from PIL import Image, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=HERE.parent
WORK=ROOT/'project/qa_system/runtime/midterm-20261212'
NS='http://www.w3.org/2000/svg'
FONT=Path('C:/Windows/Fonts')
BLUE='#134C91'
INK='#172F47'
TEAL='#087C78'
RUST='#A55017'
GRAY='#52687B'
LIGHT='#E4ECF3'
PALE='#EEF4F8'
WHITE='#FFFFFF'


def obj(tag, **attributes):
    return ET.Element('{'+NS+'}'+tag,{k.replace('_','-'):str(v) for k,v in attributes.items()})


def rect(root,x,y,w,h,fill):
    root.append(obj('rect',x=x,y=y,width=w,height=h,fill=fill))


def word_width(s,sz,bold=False):
    return ImageFont.truetype(str(FONT/('arialbd.ttf' if bold else 'arial.ttf')),round(sz)).getlength(s)


def label(root,x,y,s,size=26,color=INK,bold=False,limit=None,center=False):
    """One editable line, placed from a measured Arial advance and its baseline."""
    width=word_width(s,size,bold)
    if limit and width>limit:
        size=max(14,int(size*limit/width)-1)
        width=word_width(s,size,bold)
    if center: x-=width/2
    group=obj('g')
    frame_width=min(1278-x,max(45,width*1.16+14))
    group.set('data-pptx-bounds',f'{x:.2f} {y-size:.2f} {frame_width:.2f} {size*1.5:.2f}')
    node=obj('text',x=round(x,2),y=y,font_family='Arial',font_size=size,fill=color,
             font_weight='bold' if bold else 'normal')
    node.text=s
    group.append(node);root.append(group)


def paragraph(root,x,y,s,width,size=25,color=INK,bold=False,leading=None):
    for block in s.split('\n'):
        words=block.split();line=''
        for word in words:
            longer=(line+' '+word).strip()
            if line and word_width(longer,size,bold)>width:
                label(root,x,y,line,size,color,bold);y+=leading or size*1.33;line=word
            else: line=longer
        if line: label(root,x,y,line,size,color,bold);y+=leading or size*1.33
    return y


def image(root,name,x,y,w,h):
    root.append(obj('image',href='../images/'+name,x=x,y=y,width=w,height=h,preserveAspectRatio='xMidYMid meet'))


def line(root,x,y,w,color=LIGHT):
    rect(root,x,y,w,2,color)


def native_slide(ws,n):
    xml=ET.parse(str(ws/f'authoring-svg-flat/slide_{n:02}.svg')).getroot()
    r=deepcopy(xml)
    for c in list(r):
        # The import's white preview canvas would become a foreground PowerPoint shape
        # and hide the content layout's inherited blue ribbon and university mark.
        if c.tag=='{'+NS+'}rect' and c.get('width')=='1280' and c.get('height')=='720' and not c.get('data-pptx-source-ref'):
            r.remove(c)
            continue
        if c.get('data-pptx-source-ref','').startswith('slide:') and (
                c.xpath('.//*[local-name()="text"]') or (n==8 and c.get('id')=='shape-2')):
            r.remove(c)
    return r


def section(ws,n,part,name,description):
    r=native_slide(ws,n)
    label(r,253,67,'PART',30,WHITE,True,center=True)
    label(r,253,222,f'{part:02}',100,WHITE,True,center=True)
    paragraph(r,560,134,name,635,46,BLUE,True,51)
    paragraph(r,564,235,description,620,26,INK,False,35)
    return r


def content(ws,title,source,page):
    r=native_slide(ws,8)
    label(r,91,51,title,34,WHITE,True,limit=933)
    line(r,55,675,1170)
    label(r,57,699,source,15,GRAY,limit=1020)
    label(r,1170,699,f'{page:02} / 20',15,GRAY)
    return r


def section_tag(r,x,y,text,color=TEAL):
    label(r,x,y,text,20,color,True)


def emit(ws,draft,talk):
    assert len(draft)==len(talk)==20
    (ws/'notes').mkdir(exist_ok=True)
    plan=[]; animations={}
    for i,((source,r),s) in enumerate(zip(draft,talk),1):
        stem=f'midterm_{i:02}';plan.append({'source_slide':source,'svg':stem+'.svg'})
        for j,c in enumerate(r):
            if not c.get('id') and c.tag not in ('{'+NS+'}defs',):
                c.set('id',f'mid-{i}-{j}')
        (ws/'authoring-svg-flat'/(stem+'.svg')).write_bytes(ET.tostring(r,encoding='utf8'))
        all_notes='中文逐字稿\n\n'+s['zh']+'\n\nEnglish Script\n\n'+s['en']+'\n'
        (ws/'notes'/(stem+'.md')).write_text(all_notes,encoding='utf8')
        animations[stem]={'animation':{'effect':'none'}}
    (ws/'page_plan.json').write_text(json.dumps({'schema':'ppt-master.roundtrip-page-plan.v1','pages':plan},indent=2),encoding='utf8')
    existing=json.loads((ws/'animations.json').read_text(encoding='utf8'))
    existing['slides']=animations
    (ws/'animations.json').write_text(json.dumps(existing,indent=2),encoding='utf8')
    print('Wrote 20 editable pages and their bilingual notes.')
