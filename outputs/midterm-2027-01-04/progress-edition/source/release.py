"""Check the real presentation files, then test a clean offline extraction."""
from narration import narratives
from facts import OUT, read, write, audit
from check_school import NAME as report_name, check as check_school
from pathlib import Path
import json, re, unicodedata, hashlib, tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree
import pymupdf as pdf

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def clean(t):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', t)).replace('\u200b','').replace('\xad','')

def inspect(root):
    slides=json.loads(read(root/'presentation_checks.json'))
    checks=json.loads(read(root/'practice_checks.json'))
    assert sum(checks['timing']['target'])==285
    assert digest(root/'OCS_Offline_Demo.mp4')==checks['video']['sha256']
    school=check_school(root/'school')
    assert school==json.loads(read(root/'school/checks.json'))
    result={'report_pages':len(school['pages'])}
    for tag,rows in zip(['EN','Explained'],narratives()):
        name='OCS_Midterm_Progress_'+tag
        path=root/(name+'.pptx')
        assert digest(path)==slides[tag]['sha256']
        md=read(root/(name+'_Script.md'))
        blocks=re.split(r'(?m)^## \d{2}\s+',md)[1:]
        assert len(blocks)==len(rows)==17, len(blocks)
        with pdf.open(root/(name+'_Script.pdf')) as book, ZipFile(path) as deck:
            combined=clean(''.join(p.get_text() for p in book))
            assert deck.testzip() is None
            assert not any(b'TargetMode="External"' in deck.read(k) for k in deck.namelist() if k.endswith('.rels'))
            assert b'sldRg st="1" end="8"' in deck.read('ppt/presProps.xml')
            count=0
            for i,(row,body) in enumerate(zip(rows,blocks),1):
                slide=etree.fromstring(deck.read(f'ppt/slides/slide{i}.xml'))
                assert (slide.get('show')=='0')==(i>8)
                notes=etree.fromstring(deck.read(f'ppt/notesSlides/notesSlide{i}.xml')).xpath('//*[local-name()="t"]/text()')
                text=combined
                if tag=='EN' and i<=8:
                    assert book[i-1].get_images()
                    text=clean(book[i-1].get_text())
                for en,cn in row['pairs']:
                    for phrase in (en,cn):
                        assert phrase in notes and phrase in body,(tag,i,phrase)
                        assert clean(phrase) in text,(tag,i,'PDF',phrase)
                    count+=1
            result[tag]=dict(bilingual_pairs_checked=count,script_pages=len(book),slides=17,external_relationships=0)
    with pdf.open(root/'OCS_Midterm_Progress_EN.pdf') as deck:
        assert len(deck)==17 and all(p.get_text().strip() for p in deck)
    qs=re.findall(r'(?m)^## \d{2}\s+(.+?)（PPT ([\d、]+)）',read(root/'OCS_Midterm_QA_CN.md'))
    assert len(qs)==36,len(qs)
    with pdf.open(root/'OCS_Midterm_QA_CN.pdf') as qa:
        assert len(qa)==12
        for j,(title,numbers) in enumerate(qs):
            assert all(1<=int(i)<=17 for i in numbers.split('、'))
            assert clean(title) in clean(qa[j//3].get_text()),title
    result['qa_questions']=len(qs)
    return result

def main():
    audit()
    files=['README.md','Overview.png','OCS_Midterm_Progress_EN.pdf','OCS_Offline_Demo.mp4',
           'presentation_checks.json','practice_checks.json','OCS_Midterm_QA_CN.md','OCS_Midterm_QA_CN.pdf']
    for tag in ['EN','Explained']:
        files+=['OCS_Midterm_Progress_'+tag+ext for ext in ['.pptx','_Script.pdf','_Script.md']]
    files+=[f'previews/{n:02}.png' for n in range(1,18)]
    files+=['source/'+f for f in ('facts.py','design.py','narration.py','produce.py','check_slides.py','practice.py','release.py','library.png','talk.txt')]
    files+=['school/'+report_name+ext for ext in ('.docx','.pdf')]
    files+=['school/checks.json','source/school_report.py','source/check_school.py']
    report=inspect(OUT)
    report['sha256']={f:digest(OUT/f) for f in files}
    write(OUT/'release_checks.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    files+=['release_checks.json']
    package=OUT/'OCS_Midterm_Progress_Kit.zip'
    temp=package.with_suffix('.tmp')
    with ZipFile(temp,'w',ZIP_DEFLATED) as z:
        for f in files:z.write(OUT/f,f)
    with tempfile.TemporaryDirectory() as directory, ZipFile(temp) as z:
        assert z.testzip() is None and z.namelist()==files
        z.extractall(directory)
        extracted=Path(directory)
        assert all(digest(extracted/f)==digest(OUT/f) for f in files)
        assert inspect(extracted)=={k:v for k,v in report.items() if k!='sha256'}
    temp.replace(package)
    print(len(files),package.stat().st_size,report['EN'],report['Explained'])

if __name__=='__main__':
    main()
