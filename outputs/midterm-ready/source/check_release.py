"""Validate deck, evidence counts, archive hashes and offline packaging. No inference calls."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re,sys,unicodedata,json
from itertools import combinations
from lxml import etree as E
import pymupdf
from presentation import OUT,OLD,PPT,notespath,read
from rounds import rounds
ROOT=OUT.parents[1]
T=OUT/'training'
V=OUT/'validation'
KIT=OUT/'OCS_Midterm_Defense_Kit.zip'
norm=lambda s:''.join(c.lower() for c in unicodedata.normalize('NFKC',s) if not c.isspace())
digest=lambda p:sha256(p.read_bytes()).hexdigest()
def check_page(pg):
    lines=[ln for block in pg.get_text('dict',flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks'] for ln in block.get('lines',[])]
    for line in lines:
        assert pg.rect.contains(pymupdf.Rect(line['bbox'])+(.02,.02,-.02,-.02)),(pg.number,line)
    for a,b in combinations(lines,2):
        x,y=pymupdf.Rect(a['bbox']),pymupdf.Rect(b['bbox'])
        assert (x&y).get_area()/max(.01,min(x.get_area(),y.get_area()))<.17,(pg.number,a,b)
def validate():
    script=read(OUT/'source/talk.json')
    demo=read(V/'demo.json')
    reg=read(V/'regression.json')
    assert demo['passed'] and len(demo['checks'])==14 and not demo['live_calls'] and demo['database_unchanged']
    assert reg['passed']==read(V/'portable.json')['tests'] and reg['source_sha256']==digest(OUT/'OCS_QA_source.zip')
    with ZipFile(OUT/'OCS_QA_source.zip') as arc:
        for item in arc.namelist():
            assert 'runtime/' not in item and Path(item).name!='.env'
            if item.startswith('project/'):assert arc.read(item)==(ROOT/item).read_bytes(),item
    times=read(V/'rehearsal.json')['routes']
    qa=read(V/'practice.json')
    assert not qa['errors'] and not qa['requests'] and qa['key_questions']==sum(len(q) for _,q in rounds)
    for lang in ['en','zh']:
        for variant,cap in [('full',480),('short',300)]:
            assert times[lang+'_'+variant]['seconds']<=cap
    short=[r['page'] for r in script if r['short_zh']]
    pdf=PPT.with_suffix('.pdf')
    raw={}
    with ZipFile(PPT) as pkg, ZipFile(OLD/'OCS_Midterm_Defense_EN_v2.pptx') as ref, pymupdf.open(pdf) as docs, pymupdf.open(T/'OCS_Midterm_5min.pdf') as mini:
        assert pkg.testzip() is None and len(docs)==len(script)==22
        for p in ref.namelist():
            if p.startswith(('ppt/slideMasters/','ppt/slideLayouts/','ppt/theme/','ppt/media/')):assert ref.read(p)==pkg.read(p)
        rel='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
        pres=E.fromstring(pkg.read('ppt/presentation.xml'))
        ids=[e.get(rel) for e in pres.find('{*}sldIdLst')]
        shows={s.get('name'):[ids.index(i.get(rel))+1 for i in s.find('{*}sldLst')] for s in pres.find('{*}custShowLst')}
        assert shows=={'Full briefing':list(range(1,18)),'Five-minute route':short}
        for i,pg in enumerate(docs,1):
            text=norm(pg.get_text())
            root=E.fromstring(pkg.read(f'ppt/slides/slide{i}.xml'))
            marks=[t.text for t in root.findall('.//{*}t') if t.text]
            for mark in marks:assert norm(mark) in text,(i,mark)
            note=E.fromstring(pkg.read(notespath(pkg,i)))
            body=[t.text for t in note.findall('.//{*}t') if t.text]
            row=script[i-1]
            for k in ['zh','en','short_zh','short_en','source']:
                if row[k]:assert row[k] in body,(i,k)
            assert 'Sources' in body
            assert len(marks)>=4
            raw[i]=text
            check_page(pg)
        assert len(mini)==len(short)==15
        for j,i in enumerate(short):assert mini[j].get_pixmap().digest==docs[i-1].get_pixmap().digest
    sys.path.insert(0,str(OLD/'source'))
    from midterm_checks import load, replay_thresholds
    base,labels,runs=load()
    replay_thresholds(base,runs)
    score=base['configurations']
    for g in ['B1','B2','B3']:
        for key in ('recall_at_5','answer_correctness'):
            item=score[g][key]
            assert str(int(item['numerator']))+'/64' in raw[12],(g,key)
    scoped=[r for r in runs['B3'].values() if r['answerable']]
    inherited=sum(bool(r['question_snapshot']['history']) for r in scoped)
    assert len(scoped)==64 and inherited==12
    assert all(len({s['document_id'] for s in r['result']['retrieved_sources']})==1 for r in scoped)
    assert len({r['result']['retrieved_sources'][0]['document_id'] for r in scoped})==5
    first=next(r for r in scoped if r['question_id'].endswith('041'))['result']['retrieved_sources']
    for a in first[:2]:
        val=(a['dense_normalized']+a['bm25_normalized'])/2
        assert abs(val-a['score'])<1e-7 and f'{val:.3f}' in raw[19]
    for n,terms in {11:['400 first attempts','Independent review is pending'],12:['52','12','five PDFs'],13:['0/68','1/80','13/16','16/16','370','348'],15:['50/64','56/64'],16:[str(reg['passed'])+'software tests'],18:['140/141','57/64'],21:['Codex','296'],22:['56','050','008']}.items():
        assert all(norm(t) in raw[n] for t in terms),n
    paired=read(OLD/'research/paired_result.json')
    assert len(paired['rows'])==140 and paired['paired_flash_pro']=={'11':50,'01':6,'00':8}
    assert digest(T/'OCS_Demo.mp4')==read(OLD/'validation/demo_video.json')['classroom']['sha256']
    pages={}
    for f in sorted(OUT.rglob('*.pdf')):
        with pymupdf.open(f) as doc:
            pages[f.name]=len(doc)
            for pg in doc:
                content=pg.get_text()
                assert content.strip() and '\ufffd' not in content,(f,pg.number)
                assert not re.search(r'[A-Za-z]:[\\/](Users|_graduation_project)',content)
    for path in OUT.rglob('*.md'):
        for target in re.findall(r'\]\(([^)\s]+)\)',path.read_text('utf8')):
            if '://' not in target and not target.startswith('#'):
                assert (path.parent/target.split('#')[0]).exists() or target==KIT.name,(path,target)
    result=dict(time=datetime.now(timezone.utc).isoformat(timespec='seconds'),renderer='PowerPoint',shows=shows,pages=pages,
                pptx_sha256=digest(PPT),pdf_sha256=digest(pdf),original_masters_layouts_media=True,checked_notes=22,
                text_matches_export=True,slide_text_collisions=0,checked_first_attempts=len(labels),answerable=len(scoped),
                inherited=inherited,checked_paired=len(paired['rows']),software_tests=reg['passed'],browser_checks=len(demo['checks']),
                bilingual_questions=qa['question_count'],timings={k:v['seconds'] for k,v in times.items()})
    (V/'delivery.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(result)
def kit():
    # Include only audience materials and personal training resources, never the local evidence tree.
    files=[OUT/'请先打开.html',PPT,PPT.with_suffix('.pdf'),OUT/'毕设全面体检报告.pdf',OUT/'research/OCS_References.bib',
           *[T/s for s in ['OCS_Demo.mp4','OCS_Midterm_5min.pdf','中期答辩练习室.html','中文主讲图解.pdf',
              '五分钟中文讲稿.pdf','十五道必会题与三轮模拟.pdf','中期答辩随身卡.pdf','文献研读与实验答辩手册.pdf',
              '项目原理与代码学习手册.pdf','现场演示.md','OCS_Midterm_QA_CN_EN.md','OCS_Midterm_CN_EN_Script.md','OCS_Midterm_5min_CN_EN.md']],
           *sorted((OUT/'school').glob('*.docx')),*sorted((OUT/'school').glob('*.pdf'))]
    assert len(files)==22 and len(set(files))==22
    with ZipFile(KIT,'w',compression=ZIP_DEFLATED) as z:
        for f in files:z.write(f,f.relative_to(OUT).as_posix())
    with ZipFile(KIT) as z:
        assert z.testzip() is None
        for file in files:assert z.read(file.relative_to(OUT).as_posix())==file.read_bytes()
        for link in re.findall('href="([^"]+)"',(OUT/'请先打开.html').read_text('utf8')):
            if not link.startswith(('http','#')):assert link in z.namelist(),link
    summary=dict(archive=KIT.name,archive_sha256=digest(KIT),items={f.relative_to(OUT).as_posix():digest(f) for f in files})
    (V/'kit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n','utf8')
    print(len(files),'offline files',KIT.stat().st_size,'bytes')
if __name__=='__main__':
    validate()
    if '--package' in sys.argv:kit()
