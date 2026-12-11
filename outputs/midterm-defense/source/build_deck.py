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
WORK=ROOT/'project/qa_system/runtime/midterm-20261211'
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


def assets(ws):
    assets=HERE/'assets';assets.mkdir(exist_ok=True)
    browser=WORK/'browser'
    # Only the project's own interface is redistributed; the scanned PDF stays local.
    for name,source,box in [
        ('midterm-ui.png','normal-screen.png',(367,100,1379,666)),
        ('midterm-choice.png','clarification.png',(0,0,972,58)),
        ('midterm-citation.png','normal.png',(38,78,965,133))]:
        dest=assets/name
        if (browser/source).is_file():
            with Image.open(browser/source) as im: im.crop(box).save(dest)
        shutil.copy2(dest,ws/'images'/name)
    photo=ROOT/'outputs/proposal-defense/v2/source/assets/overhead-lines-railway.jpg'
    shutil.copy2(photo,ws/'images/midterm-overhead.jpg')


def build(ws):
    assets(ws)
    talk=json.loads((HERE/'talk.json').read_text(encoding='utf8'))
    formal=json.loads((ROOT/'outputs/research/closing-experiment/measured_results.json').read_text(encoding='utf8'))
    diag=json.loads((OUT/'research/observations.json').read_text(encoding='utf8'))
    sw=json.loads((OUT/'validation/software.json').read_text(encoding='utf8'))
    score=formal['configurations'];control=diag['edition_probe']['summary'];gate=diag['gate']['counts']
    draft=[]
    def keep(n,r):draft.append((n,r))
    # Title and closing retain the official logo, colours, native photographs and decoration.
    r=native_slide(ws,1)
    label(r,640,147,'SWJTU–Leeds Joint School  /  Undergraduate midterm defence',24,WHITE,False,center=True)
    label(r,640,208,'A Study on a Large-Model-Based Intelligent',42,WHITE,True,center=True)
    label(r,640,262,'Question-Answering System for the Overhead Contact System Field',33,WHITE,True,center=True)
    label(r,640,360,'Junkai Huang    /    SWJTU ID 2023115799',29,WHITE,True,center=True)
    label(r,640,404,'Supervisor  Prof. Deqing Huang',25,WHITE,False,center=True)
    keep(1,r)
    r=native_slide(ws,3)
    label(r,137,100,'CONTENTS',49,WHITE,True)
    for i,(n,t) in enumerate([('01','The reading problem'),('02','From question to page'),('03','What the experiments show'),('04','Progress and next checks')]):
        y=267+i*91
        label(r,111,y,n,32,TEAL,True);label(r,194,y,t,36,INK,True,limit=690)
    keep(3,r)
    keep(4,section(ws,4,1,'The reading problem','Two uses of torque in the same standard'))
    r=content(ws,'What exactly is the reader asking for?','Photo by AlexHe34, CC BY-SA 3.0. Context photo only.   •   Formal test question 041.',4)
    image(r,'midterm-overhead.jpg',53,120,640,498)
    section_tag(r,733,175,'A READER LOOKS UP A TEST')
    paragraph(r,733,244,'How precise must the torque instrument be?',480,44,INK,True,53)
    line(r,733,417,473)
    paragraph(r,733,465,'Which instrument?\nWhich edition?\nWhere is the requirement?',478,28,GRAY,False,42)
    keep(8,r)
    r=content(ws,'A citation can support the wrong answer','Frozen case test-041  •  TB/T 2074-2020, PDF file p. 10, clause 5.6.2.',5)
    label(r,56,146,'The question asks about the instrument used in a tightening torque test.',31,INK,True,limit=1160)
    rect(r,55,198,563,315,PALE);rect(r,642,198,583,315,'#EAF5F3')
    section_tag(r,80,245,'DENSE ANSWERED',RUST);section_tag(r,669,245,'HYBRID ANSWERED')
    label(r,80,322,'Assembly tolerance',39,INK,True,limit=520);label(r,669,322,'Instrument precision',39,INK,True,limit=530)
    label(r,80,382,'±1.0 or ±1.5 N·m',36,RUST,True);label(r,669,382,'Better than ±3%',38,TEAL,True)
    paragraph(r,80,442,'The cited tolerance concerns the assembly operation.',485,24)
    paragraph(r,669,442,'The source explicitly describes the torque tester.',490,24)
    label(r,58,598,'A claim can have a valid citation and still miss the question.',33,BLUE,True,limit=1158)
    keep(8,r)
    keep(5,section(ws,5,2,'From question to page','How the reader can open the source'))
    r=content(ws,'How a question reaches its source','Working system  •  PDF file pages and DOCX paragraph or table-row locations are retained.',7)
    section_tag(r,57,137,'PREPARE THE COLLECTION')
    top=[('PDF / DOCX','Permitted files'),('Parse and split','Keep original locations'),('Metadata and indices','Standard, year, BM25, vectors')]
    for i,(h,b) in enumerate(top):
        x=55+i*396;rect(r,x,166,365,107,PALE);label(r,x+17,208,h,27,BLUE,True);label(r,x+17,248,b,20,GRAY,limit=335)
        if i<2:label(r,x+366,231,'›',38,TEAL,True)
    section_tag(r,57,346,'ANSWER ONE QUESTION')
    lower=[('Select edition','Resolve the user’s document and year.'),('Retrieve Top 5','Rank words, meaning, or both.'),('Screen evidence','Check coverage or raw cosine.'),('Draft and cite','DeepSeek drafts. Quotes are checked.')]
    for i,(h,b) in enumerate(lower):
        x=55+i*299;rect(r,x,377,277,125,'#EAF5F3')
        label(r,x+14,418,h,26,TEAL,True,limit=251);paragraph(r,x+14,457,b,246,21,INK,False,27)
        if i<3: label(r,x+278,449,'›',34,TEAL,True)
    label(r,56,582,'Streamlit shows the answer and opens its source.',34,BLUE,True)
    label(r,57,628,'Missing edition, unclear reference or insufficient evidence can stop the answer earlier.',24,GRAY,limit=1160)
    keep(8,r)
    r=content(ws,'The reader can open the cited page','Actual local browser session, 11 December 2026  •  BM25 and DeepSeek  •  Subject to source permissions.',8)
    image(r,'midterm-ui.png',55,138,770,427)
    section_tag(r,859,164,'READ THE ANSWER')
    paragraph(r,859,218,'One claim includes a numbered source.',342,28,INK,True,36)
    section_tag(r,859,367,'CHECK THE PAGE')
    paragraph(r,859,418,'The first source opens PDF page 10 of the requested edition.',342,27,INK,False,35)
    line(r,56,574,1160)
    label(r,56,614,'Source 1',24,BLUE,True)
    label(r,191,614,'TB/T 2074-2020',26,INK,True)
    label(r,487,614,'PDF file p. 10',26,INK,True)
    label(r,775,614,'Clause 5.6.2',26,INK,True)
    keep(8,r)
    keep(6,section(ws,6,3,'What the experiments show','Three research questions, five comparisons'))
    r=content(ws,'One benchmark tests three questions','Development only for tuning. All five configurations use the same 80 test items. Nine recovery attempts are separate.',10)
    section_tag(r,56,145,'20 DEVELOPMENT QUESTIONS')
    label(r,56,213,'16 answerable  +  4 unanswerable',31,INK,True,limit=560)
    section_tag(r,655,145,'80 FROZEN TEST QUESTIONS')
    label(r,655,213,'64 answerable  +  16 unanswerable',31,INK,True,limit=560)
    line(r,55,258,1170)
    questions=[
        (302,'RQ1','Does Hybrid retrieval improve evidence recall compared with\nBM25-only and Dense-only retrieval?','B1 BM25  /  B2 Dense  /  B3 Hybrid'),
        (420,'RQ2','Does edition filtering reduce answers using a non-requested edition?','B3 vs A1, year check off'),
        (510,'RQ3','Does an Evidence Gate reduce unsupported answers without excessive refusal?','B3 vs A2, Evidence Gate off')
    ]
    for y,rq,q,m in questions:
        label(r,57,y,rq,27,TEAL,True)
        next_y=paragraph(r,155,y,q,1040,25,INK,True,30)
        label(r,156,next_y+3,m,23,GRAY)
    rect(r,56,588,1166,54,PALE);label(r,75,625,'80 questions  ×  5 configurations  =  400 first attempts',30,BLUE,True)
    keep(8,r)
    r=content(ws,'BM25 led on the frozen questions','RQ1  •  Frozen first attempts  •  The additional 12 questions form a separate BM25 retrieval diagnostic.',11)
    section_tag(r,56,141,'CORRECT EVIDENCE IN THE FIRST FIVE PASSAGES')
    start=230;bar=660
    for i,(name,arm,col) in enumerate([('BM25','B1',BLUE),('Dense','B2','#7891A6'),('Hybrid','B3',TEAL)]):
        n=int(score[arm]['recall_at_5']['numerator']);y=200+90*i
        label(r,55,y+30,name,31,INK,True);rect(r,start,y,bar,37,PALE);rect(r,start,y,bar*n/64,37,col)
        label(r,932,y+31,f'{n} / 64',32,col,True)
    line(r,start,450,bar);label(r,start,478,'0',19,GRAY);label(r,start+bar/2-12,478,'32',19,GRAY);label(r,start+bar-16,478,'64',19,GRAY)
    rect(r,56,522,1167,110,'#EAF5F3')
    label(r,78,566,f"{diag['held_aside_sources']['hits']} / 12",41,TEAL,True)
    paragraph(r,276,565,'BM25 found the target passage in four previously untested documents. Three missed locations remain in the record.',914,24,INK,False,31)
    keep(8,r)
    r=content(ws,'Edition and evidence checks have different limits','RQ2 and RQ3  •  Primary answer outcomes and the separate eight-question edition retrieval probe.',12)
    rect(r,628,123,2,515,LIGHT)
    section_tag(r,58,157,'RQ2   EDITION FILTER');section_tag(r,659,157,'RQ3   EVIDENCE GATE')
    label(r,58,230,'0 / 68',53,BLUE,True);label(r,659,230,'1 / 80',53,TEAL,True)
    paragraph(r,58,280,'Wrong-edition answers in each arm. The frozen corpus had one admitted year per family.',517,25)
    paragraph(r,659,280,'Unsupported answers in each arm. Refusal recall was 14/16, false refusals 0/64 in both.',535,25)
    line(r,58,398,520);line(r,659,398,535)
    section_tag(r,58,446,'SEPARATE REAL-EDITION PROBE');section_tag(r,659,446,'WHAT THE GATE CHANGED')
    label(r,58,509,f"{control['on']['first_is_target']}/8 on    {control['off']['first_is_target']}/8 off",33,INK,True)
    label(r,659,509,f"{gate['pre_gate_candidates']} → {gate['post_gate_candidates']} passages",33,INK,True)
    paragraph(r,58,555,'Correct first card when the same bibliographic question changes year. Two real edition pairs.',522,23)
    paragraph(r,659,555,'Five questions lost evidence. Four lost all candidates. A threshold cannot establish semantic support.',533,23)
    keep(8,r)
    keep(7,section(ws,7,4,'Progress and next checks','A corrected failure and remaining work'))
    r=content(ws,'An ambiguous follow-up now asks for a choice','Archived failure test-079  •  Revised local Streamlit session  •  Both standards remain available for explicit comparisons.',14)
    label(r,56,152,'“What is the minimum length in that standard?”',37,BLUE,True,limit=1170)
    paragraph(r,57,203,'The previous turn mentioned TB/T 2073-2020 and GB/T 32578-2016.',1158,26)
    line(r,55,241,1170)
    section_tag(r,58,305,'ARCHIVED FIRST ATTEMPT',RUST);section_tag(r,663,305,'REVISED INTERFACE')
    paragraph(r,58,362,'Picked one standard and supplied table values.',527,34,INK,True,45)
    paragraph(r,663,362,'Asks which standard the reader means.',525,34,INK,True,45)
    paragraph(r,58,473,'A source was present. The intended standard was still unresolved.',520,24,GRAY)
    paragraph(r,663,473,'A short selection resumes the pending question with the chosen standard.',520,24,GRAY)
    rect(r,58,558,1161,79,PALE)
    image(r,'midterm-choice.png',72,568,1105,59)
    keep(8,r)
    r=content(ws,'What remains before the final defence','Proposal milestones are planned weeks. Implementation, frozen runs and the December recheck retain their actual dates.',15)
    section_tag(r,55,145,'PROPOSAL MILESTONES')
    for i,(w,h,b) in enumerate([('W11','Corpus','25 documents'),('W16','Integration','Working interface'),('W17','Freeze','100 fixed questions'),('W20','Evaluation','400 first attempts'),('W24','Submission','Pending review')]):
        x=55+i*237;rect(r,x,182,217,119,PALE if i<4 else '#F8F0E7')
        label(r,x+13,218,w,24,TEAL if i<4 else RUST,True)
        label(r,x+13,252,h,23,INK,True);label(r,x+13,284,b,19,GRAY,limit=192)
    section_tag(r,56,367,'NEXT CHECKS')
    for i,(h,b) in enumerate([('Independent review','Have another reader grade answers against the original pages.'),('Edition coverage','Extend the two bibliographic pairs to substantive clauses.'),('Retrieval errors','Recheck separated Word definitions and distorted PDF text.')]):
        y=424+70*i;label(r,59,y,h,26,BLUE,True);label(r,400,y,b,25,INK,limit=788)
    label(r,59,642,f"{sw['full_regression']['passed']} regression tests passed in the revised project.",22,GRAY)
    keep(8,r)
    r=native_slide(ws,9)
    label(r,640,211,'Questions',62,WHITE,True,center=True)
    label(r,640,266,'Follow an answer back to the requested source.',31,WHITE,False,center=True)
    label(r,640,362,'Thank you',33,WHITE,True,center=True)
    label(r,640,411,'Junkai Huang   /   SWJTU–Leeds Joint School',25,WHITE,False,center=True)
    keep(9,r)
    r=content(ws,'Controlled comparisons and denominators','Backup  •  Full first-attempt metrics and paired intervals are in Results_Supplement_EN.md.',17)
    section_tag(r,58,148,'CONFIGURATION');section_tag(r,680,148,'WHAT COUNTS')
    for i,(k,v) in enumerate([('B1 / B2 / B3','BM25 / Dense / Hybrid'),('A1','Hybrid with the year check off. The family filter stays active.'),('A2','Hybrid with the gate off. The prompt, citation checks and error handling stay active.')]):
        y=218+i*119;label(r,58,y,k,26,BLUE,True);paragraph(r,58,y+37,v,514,23)
    for i,(a,b) in enumerate([('64 answerable items','Recall@5 and complete correctness'),('Displayed cited claims','Citation support, e.g. B3 140/141'),('68 clear edition requests','Wrong-edition rate, available or missing'),('16 / 64 questions','Refusal recall / false refusal')]):
        y=208+i*89;label(r,678,y,a,25,TEAL,True);paragraph(r,678,y+32,b,508,22)
    label(r,58,636,'B3 minus Dense recall  +18.75 points [6.90, 32.00]     •     B3 minus BM25  −1.56 [−4.35, 0.00]',22,GRAY,limit=1160)
    keep(8,r)
    r=content(ws,'Hybrid scoring and the Evidence Gate','Backup  •  Calibration used development evidence only  •  Paired intervals use 50 groups, seed 3801 and 2,000 resamples.',18)
    section_tag(r,56,146,'RANKING')
    label(r,57,225,'S = (1 − w)B + wD',48,BLUE,True)
    paragraph(r,58,291,'B and D are normalised over eligible passages for each query.\nConstant positive scores map to one. Other constants map to zero.',1080,26)
    paragraph(r,58,382,'Weights tested on development data: 0.25, 0.50 and 0.75.\nRecall@5, then MRR@5, then the 0.50 tie preference selected w = 0.50.',1080,24)
    line(r,57,451,1167);section_tag(r,57,502,'GATE')
    label(r,58,554,'Term coverage ≥ 0.20   OR   raw cosine ≥ 0.50',35,TEAL,True,limit=1150)
    paragraph(r,58,610,'Semantic support, units, values and conditions require comparison with the original source.',1143,24)
    keep(8,r)
    r=content(ws,'What changed between the two editions?','Backup  •  Four source PDFs checked visually  •  Eight local bibliographic cards  •  SAMR replacement records.',19)
    section_tag(r,55,145,'NORMATIVE REFERENCES IN TWO EDITIONS')
    for i,(k,old,new,where) in enumerate([('TB/T 2073','GB/T 197-2003','GB/T 197-2018','Thread tolerances • PDF page 4 in both editions'),('TB/T 2074','GB/T 228-2002','GB/T 228.1','Tensile testing • PDF pages 4 and 5 respectively')]):
        y=194+i*184
        label(r,57,y+22,k,30,BLUE,True);label(r,58,y+67,'2010 edition',20,GRAY,True);label(r,510,y+67,'2020 edition',20,GRAY,True)
        label(r,58,y+109,old,32,INK,True);label(r,438,y+109,'→',30,TEAL,True);label(r,510,y+109,new,32,INK,True)
        label(r,58,y+146,where,22,GRAY);line(r,57,y+164,1155)
    paragraph(r,58,601,'The old PDFs are scans. The separate index covers the cover and one reference per edition.',1142,25)
    keep(8,r)
    r=content(ws,'Sources, scoring and reproducibility','Backup  •  Full source links, hashes, methods and evidence locators accompany this deck.',20)
    section_tag(r,57,143,'RESEARCH RECORD')
    paragraph(r,58,197,'Signed proposal scope • November frozen run and masked scoring • December source checks and software regression.',1150,26)
    paragraph(r,58,292,'296 blinded answer–evidence tuples map to 400 first attempts. The same assistant workflow helped prepare and score the questions. Independent expert agreement remains open.',1143,26)
    line(r,58,400,1156);section_tag(r,57,452,'METHOD AND PHOTO CREDITS')
    paragraph(r,58,500,'Lewis et al. (2020), retrieval-augmented generation.\nRobertson and Zaragoza (2009), BM25. Karpukhin et al. (2020), dense passage retrieval.',1110,24)
    paragraph(r,58,594,'Overhead-lines-railway.JPG by AlexHe34, CC BY-SA 3.0. Original SWJTU PowerPoint template supplied for this defence.',1150,22,GRAY)
    keep(8,r)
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


if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('--workspace',type=Path,default=WORK/'template')
    build(arg.parse_args().workspace)
