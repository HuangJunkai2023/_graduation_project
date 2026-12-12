"""Connect Office objects, PDFs, rendered pixels, notes, scripts and experiment receipts."""
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import re
import subprocess
import unicodedata
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image
import pymupdf

from finalize_presentation import relationships, P, R

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
ROOT=HERE.parents[2]
WORK=ROOT/'project/qa_system/runtime/midterm-20261212'
SOURCE=ROOT/'docs/交大ppt模板-1.pptx'
BODY=[4,5,6,8,9,11,12,13,15,16,18,19,20,21,22]
def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def norm(value):
    return ''.join(c.lower() for c in unicodedata.normalize('NFKC',value) if not c.isspace())
def native_archive_check(deck):
    prefs=Path.home()/'.codex'
    check=subprocess.run([str(prefs/'skill-runtimes/ppt-master/.venv/Scripts/python.exe'),'-X','utf8',str(prefs/'skills/ppt-master/scripts/pptx_delivery_check.py'),str(deck)],capture_output=True,check=True)
    result=json.loads(check.stdout.decode('utf8'))
    assert not result['errors'] and not result['package']['relationships']['problems']
    return result
def page_lines(page):
    blocks=page.get_text('dict',flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks']
    return [ln for block in blocks for ln in block.get('lines',[])]
def check_page(page):
    lines=page_lines(page)
    assert lines
    for line in lines:
        box=pymupdf.Rect(line['bbox'])
        assert page.rect.contains(box+(.02,.02,-.02,-.02)), line
        assert '\ufffd' not in ''.join(s['text'] for s in line['spans'])
    collisions=[]
    for a,b in combinations(lines,2):
        pa,pb=pymupdf.Rect(a['bbox']),pymupdf.Rect(b['bbox'])
        ratio=(pa&pb).get_area()/max(.01,min(pa.get_area(),pb.get_area()))
        if ratio>.17:
            collisions.append((a,b))
    return len(lines),collisions
def main():
    deck=OUT/'OCS_Midterm_Defense_EN_v2.pptx'
    pdf=OUT/'OCS_Midterm_Defense_EN_v2.pdf'
    talk=read(HERE/'talk.json')
    timing=read(OUT/'validation/rehearsal.json')
    research=read(OUT/'research/observations.json')
    score=read(ROOT/'outputs/research/closing-experiment/measured_results.json')['configurations']
    sw=read(OUT/'validation/software.json')
    entry=read(OUT/'validation/demo_entry.json')
    assert entry['corpus_counts']==[25,3341,3341] and entry['first_pdf_file_page']==10 and entry['original_page_opened']
    school=sorted((OUT/'school').glob('*.pdf'))
    assert len(school)==2
    raw=read(WORK/'template/validation/OCS_Midterm_Defense_EN_v2.report.json')
    svg=read(WORK/'template/validation/svg_quality_report.json')
    assert raw['status']=='passed' and svg['summary']=={'total':22,'passed':22,'warnings':0,'errors':0}
    office=native_archive_check(deck)
    assert office['package']['parts']['layouts']==14 and office['package']['parts']['masters']==1
    full=(OUT/'training/OCS_Midterm_CN_EN_Script.md').read_text(encoding='utf8')
    short=(OUT/'training/OCS_Midterm_5min_CN_EN.md').read_text(encoding='utf8')
    quiz=(OUT/'training/OCS_Midterm_QA_CN_EN.md').read_text(encoding='utf8')
    assert len(re.findall('^### \\d{2}　',quiz,re.M))==quiz.count('**追问 / Follow-up**')==30
    full_head=[int(x) for x in re.findall('^## 第 (\\d+) 页',full,re.M)]
    short_head=[int(x) for x in re.findall('^## 第 (\\d+) 页',short,re.M)]
    assert full_head==list(range(1,23)) and short_head==[p for p in range(1,18) if p not in (6,8)]
    for route,lo,hi in [('full',450,470),('short',275,300)]:
        for lang in ('zh','en'):
            assert lo<=timing['routes'][lang+'_'+route]['seconds']<=hi
    assert research['exact_summary_match'] and (research['documents'],research['chunks'],research['vectors'])==(25,3341,3341)
    assert research['primary_slots']==400 and research['test_evidence_documents']==5
    assert int(score['B1']['recall_at_5']['numerator'])==62 and int(score['B2']['recall_at_5']['numerator'])==49 and int(score['B3']['recall_at_5']['numerator'])==61
    assert research['held_aside_sources']['hits']==9 and research['edition_probe']['summary']['on']['first_is_target']==8 and research['edition_probe']['summary']['off']['first_is_target']==2
    assert research['gate']['counts']['pre_gate_candidates']-research['gate']['counts']['post_gate_candidates']==22
    assert sw['full_regression']['passed']==129 and sw['browser_offline']['passed'] and sw['live_calls']==2
    paired=read(OUT/"research/paired_result.json")
    assert len(paired["rows"])==140 and paired["paired_flash_pro"]=={"11":50,"01":6,"00":8}
    assert read(OUT/"research/replay_audit.json")["raw_records_verified"]==140
    slides=[]
    with ZipFile(deck) as package, ZipFile(SOURCE) as original,pymupdf.open(pdf) as document:
        assert len(document)==len(talk)==22
        identical={}
        for prefix in ('ppt/slideMasters/slideMaster','ppt/slideLayouts/slideLayout','ppt/theme/theme'):
            names=[n for n in original.namelist() if n.startswith(prefix) and n.endswith('.xml')]
            assert names and all(original.read(n)==package.read(n) for n in names)
            identical[prefix.split('/')[1]]=len(names)
        presentation=E.fromstring(package.read('ppt/presentation.xml'))
        rels=relationships(package,'ppt/presentation.xml')
        ids=[e.get('{'+R+'}id') for e in presentation.find('{'+P+'}sldIdLst')]
        shows={}
        for show in presentation.find('{'+P+'}custShowLst'):
            shows[show.get('name')]=[ids.index(n.get('{'+R+'}id'))+1 for n in show.find('{'+P+'}sldLst')]
        assert shows=={'Full briefing':list(range(1,18)),'Five-minute route':short_head}
        for i,(r,row,pg) in enumerate(zip(ids,talk,document),1):
            slide=rels[r][0]
            xml=E.fromstring(package.read(slide))
            note=next(part for part,kind in relationships(package,slide).values() if kind=='notesSlide')
            nr=E.fromstring(package.read(note))
            body=nr.xpath('//*[local-name()="sp" and .//*[local-name()="ph" and @type="body"]]/*[local-name()="txBody"]')[0]
            paragraphs=[''.join(el.xpath('.//*[local-name()="t"]/text()')) for el in body]
            for lang in ('zh','en'):
                assert row[lang] in paragraphs and row[lang] in full,(i,lang)
                if row['short_'+lang]:
                    assert row['short_'+lang] in paragraphs and row['short_'+lang] in short,(i,lang,'short')
            assert (paragraphs.count('Five-minute route')==1)==(i<=17)
            expected=[''.join(el.xpath('.//*[local-name()="t"]/text()')) for el in xml.xpath('//*[local-name()="sp"]//*[local-name()="p"]')]
            visible=norm(pg.get_text())
            assert all(norm(t) in visible for t in expected),i
            assert abs(pg.rect.width/pg.rect.height-16/9)<1e-6
            count,collisions=check_page(pg)
            assert not collisions,(i,collisions)
            pic=sum(1 for _ in xml.xpath('//*[local-name()="pic"]'))
            native=sum(1 for _ in xml.xpath('//*[local-name()="sp"]'))
            assert native>=3
            png=OUT/'previews'/f'slide-{i:02}.png'
            with Image.open(png) as im:
                assert im.size==(1440,810)
                if i in BODY:
                    # Sample a clear portion of the inherited SWJTU title bar.
                    color=im.getpixel((round(im.width*.805),round(im.height*.035)))[:3]
                    assert max(abs(a-b) for a,b in zip(color,(19,76,145)))<12,(i,color)
            if i in (3,7,10,14):assert 'part' in visible
            if i==1:assert norm('A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field') in visible
            if i==6:assert all(x in visible for x in ('versionrag','beir','alce','rq3','unisig'))
            if i==22:assert all(norm(x) in visible for x in ('56 questions','5 hits','1 miss'))
            if i==11:assert all(norm(q) in visible for q in (
                'Does Hybrid retrieval improve evidence recall compared with BM25-only and Dense-only retrieval?',
                'Does edition filtering reduce answers using a non-requested edition?',
                'Does an Evidence Gate reduce unsupported answers without excessive refusal?'))
            if i==12:assert all(norm(f'{int(score[g]["recall_at_5"]["numerator"])} / 64') in visible for g in ('B1','B2','B3'))
            if i==13:assert all(norm(needle) in visible for needle in ('0 / 68','1 / 80','16/16 on','13/16 off','370 → 348'))
            if i==15:
                assert all(norm(t) in visible for t in ("50 / 64","56 / 64","1.24 s","2.01 s"))
            if i==16:assert "129" in visible
            slides.append({'page':i,'text_lines_in_pdf':count,'editable_shapes':native,'pictures':pic,'two_language_notes':True,'rendered_text_matches_native':True,'text_collisions':0})
    assert len(list((OUT/'previews').glob('slide-*.png')))==22
    with pymupdf.open(pdf) as full_doc, pymupdf.open(OUT/'training/OCS_Midterm_5min.pdf') as mini:
        assert len(mini)==len(short_head)
        for original,pg in zip(short_head,mini):
            assert full_doc[original-1].get_pixmap().digest == pg.get_pixmap().digest
    info={}
    for file in school+[OUT/'training'/name for name in
                        ('中期答辩随身卡.pdf','文献研读与实验答辩手册.pdf','导师沟通与中期核对单.pdf')]:
        with pymupdf.open(file) as doc:
            limit=1 if file.name.startswith('4.') else 3 if file.name.startswith('5.') else 9 if file.name.startswith('文献') else 2
            assert len(doc)==limit
            for pg in doc:
                lines,collisions=check_page(pg)
                assert lines>10 and not collisions,(file.name,pg.number,len(collisions))
            info[file.name]=len(doc)
    citations=(OUT/'research/OCS_References.bib').read_text(encoding='utf8')
    bibkeys=re.findall(r'^@\w+\{([^,]+),',citations,re.M)
    assert len(bibkeys)==len(set(bibkeys))==17
    urls=re.findall(r'^  url = \{(https://[^}]+)\}',citations,re.M)
    with pymupdf.open(OUT/'training/文献研读与实验答辩手册.pdf') as guide:
        links={l.get('uri') for page in guide for l in page.get_links()}
        assert len(set(urls))==17 and not set(urls)-links,set(urls)-links
        gate=read(OUT/'research/item_checks.json')['fixed_rank_gate_replay']
        assert gate['arms']['B3']==gate['arms']['A2']
        for row in gate['arms']['B3'].values():
            cells=''.join(str(row[k]) for k in ('off','both','coverage_only','cosine_only','neither','on'))
            assert cells in norm(guide[5].get_text())
    movie=read(OUT/'validation/demo_video.json')
    assert movie['frame_size']==[1280,720] and movie['fps']==30
    assert movie['classroom']['sha256']==digest(OUT/'training/OCS_Demo.mp4')
    checks=read(OUT/'research/clause_result.json')
    assert checks['plan_sha256']==sha256((OUT/'research/clause_plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    for index,correct,tied in [('body_only',8,8),('identifier_prefix',13,0)]:
        total=checks[index]['total']
        assert total['off']['n']==total['on']['n']==16
        assert (total['off']['target'],total['off']['tied'],total['on']['target'])==(correct,tied,16)
    practice=read(OUT/'validation/practice.json')
    assert practice['bilingualQA']==30 and not practice['externalRequests'] and not practice['errors']
    # All local Markdown targets in the delivery package must resolve on this computer.
    for m in OUT.rglob('*.md'):
        for link in re.findall(r'\]\(([^)\s]+)\)',m.read_text(encoding='utf8')):
            if '://' not in link and not link.startswith('#'):
                assert (m.parent/link.split('#')[0]).exists(),(m.name,link)
    facts={'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
           'renderer':'Microsoft PowerPoint for the slide PDF; LibreOffice for Word; PyMuPDF for pixel previews',
           'ppt_master_postflight':raw['status'],'svg_quality':svg['summary'],'pptx_zip_check':office['status'],
           'package_errors':office['errors'],'font_advisories':office['advisories'],'template_xml_identical':identical,
           'template_sha256':digest(SOURCE),'pptx_sha256':digest(deck),'pdf_sha256':digest(pdf),
           'five_minute_pdf_verified':len(short_head),'custom_shows':shows,'slides':slides,'school_and_handout_pages':info,'bilingual_qa_with_followup':30,
           'timed_routes_seconds':{k:v['seconds'] for k,v in timing['routes'].items()},
           'bibliography_links_matched_in_handbook':len(urls),'video_verified':movie['classroom'],
           'paired_clause_filter':checks['identifier_prefix']['total'],
           'visual_check':'All 22 slides, four school pages, two field-card pages, nine reading pages and two meeting pages reviewed as images. Source labels, captured examples and question wrapping were checked against their records.'}
    (OUT/'validation/delivery.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Verified 22 slides with notes, 2 shows, 17 school/handout pages, 17 references, edition comparisons, video and local Markdown links.')

if __name__=='__main__':
    main()
