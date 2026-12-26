"""Recheck the actual current presentation, handouts and silent Q&A clip."""
import json
import cv2
import numpy as np
from current_deck import BASE, O, ROOT, parse, plan, verify, fitz, sha256, E, ZipFile

def check():
    rows=parse()
    receipts=ROOT/'outputs/iteration-20261226/checks'
    tests=json.loads((receipts/'software.json').read_text(encoding='utf8'))
    browser=json.loads((receipts/'browser.json').read_text(encoding='utf8'))
    assert tests['current']['passed']==tests['isolated_source_zip']['tests']==249
    assert tests['isolated_source_zip']['sha256']==sha256((O/'OCS_QA_source.zip').read_bytes()).hexdigest()
    assert browser['passed'] and len(browser['checks'])==21 and browser['live_calls']==0
    assert '249 automated tests and 21 browser checks' in rows[8][2]
    assert '249 项自动化测试和 21 项浏览器检查' in rows[8][3]
    f=O/'show/OCS_Midterm_5min_EN.pptx'
    verify(f,rows)
    for ext in ('.pptx','.pdf'):
        assert f.with_suffix(ext).read_bytes()==BASE.with_suffix(ext).read_bytes()
    results=json.loads((ROOT/'outputs/research/closing-experiment/measured_results.json').read_text(encoding='utf8'))
    metrics=['recall_at_5','answer_correctness','citation_support','wrong_edition_rate',
             'refusal_recall','false_refusal','unsupported_answer_incidence']
    with ZipFile(f) as z:
        table=E.fromstring(z.read('ppt/slides/slide12.xml'))
        cells=[[''.join(c.xpath('.//*[local-name()="t"]/text()')) for c in row.xpath('./*[local-name()="tc"]')]
               for row in table.xpath('//*[local-name()="tr"]')]
        assert cells[0][1:]==['B1','B2','B3','A1','A2']
        for i,name in enumerate(metrics,1):
            for k,arm in enumerate(cells[0][1:],1):
                value=results['configurations'][arm][name]
                assert cells[i][k]==f"{int(value['numerator'])}/{value['denominator']}"
    with fitz.open(f.with_suffix('.pdf')) as doc:
        text=[' '.join(page.get_text().split()) for page in doc]
        assert len(doc)==13 and 'English summary' in text[1]
        for i, phrases in {
            2:['Q003','TB/T 2074-2020','December V4 Pro replay','3,341 passages'],
            3:['Q041','better than ±3%','士3%','November Flash','12 of 64','9 initially judged correct'],
            4:['If asked for the 2020 edition','Same standard, any year','All retrieved passages','80 questions × 5 configurations = 400','9 citation failures','same AI assistant','Human review is pending.'],
            5:['64 questions across 5 standards','4 other standards','62/64','49/64','61/64','2/12','8/12','9/12','Torque tolerance','Jieba','BGE-M3','cosine similarity'],
            6:['0/68','Q065–068','13/16','16/16','dropper fatigue test'],
            7:['072–075','answer to Q050','≥ 600 mm','> 600 mm','Lifting and shifting device','1/80','14/16','0/64'],
            8:['Check 100 questions','Rescore 296 records','Week 21 draft and Week 24 submission'],
            10:['0.25','0.50','0.75','0.873','0.859','No ID, everyday'],
            11:['0.20','0.50','320/320','28/50'],
            12:['296 grades cover 400 attempts.','240 apply once each','56 cover 160 attempts'],
            13:['Matches on 64 answerable questions','50/64','56/64','1.24','2.01']}.items():
            assert all(v in text[i-1] for v in phrases),(i,[v for v in phrases if v not in text[i-1]])
        assert 'second reader' not in text[7]
    with fitz.open(next((O/'school').glob('5*.pdf'))) as doc:
        assert len(doc)==5
        body=' '.join(' '.join(p.get_text().split()) for p in doc)
        assert '249 software tests' in body and '21 offline browser checks' in body
        assert '12 plain-language queries' in body and 'length when asked for mass' in body
        assert 'retrospective review by one reader' in body and 'second authorised' not in body
        for p in doc:
            pix=p.get_pixmap()
            rgb=np.frombuffer(pix.samples,dtype=np.uint8).reshape((-1,3)).astype(int)
            assert np.ptp(rgb,axis=1).max()<=2
    video=O/'show/OCS_Demo.mp4'
    cap=cv2.VideoCapture(str(video))
    frames=0
    while True:
        ok,img=cap.read()
        if not ok:break
        assert img.shape[:2]==(720,1280)
        frames+=1
    fps=cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    assert frames==1378 and fps==30
    voice=json.loads((O/'validation/voice.json').read_text(encoding='utf-8-sig'))
    assert len(voice['seconds'])==8
    assert voice['script_sha256']==sha256('\n'.join(row[2] for row in rows[:8]).encode()).hexdigest()
    receipt=dict(renderer='Windows Word and PowerPoint',main=8,hidden=5,report_pages=5,
                 report_monochrome=True,matched_metric_cells=35,slots=plan,
                 video_frames=frames,video_sha256=sha256(video.read_bytes()).hexdigest(),
                 seconds=frames/fps,synthetic_timing_seconds=sum(voice['seconds']),
                 student_rehearsal='not recorded',words=sum(len(row[2].split()) for row in rows[:8]))
    (O/'validation/delivery.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(receipt)

if __name__=='__main__':check()
