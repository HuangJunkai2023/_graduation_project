"""Render the question booklet and exercise the local handover from disk, with networking off."""
import json
from base64 import b64encode
from io import BytesIO
from PIL import Image
from hashlib import sha256
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright, expect
import pymupdf as fitz

from guide import BASE, ROOT, GUIDE, VIVA, WEEK, build, data, read

KEEP=ROOT/'project/qa_system/runtime/iteration-20261226/guide-tests'
BINDER=VIVA/'OCS_Viva_QA_CN_EN.pdf'
SHORT=VIVA/'Week18_Symposium_Rehearsal.pdf'
SPEECH=VIVA/'OCS_Viva_CN_EN_Script.pdf'


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def sheet(index,total,short,topic,heading,body):
    return f"""<section class="{'brief' if short else 'questions'}">
      <header><span>SWJTU–LEEDS　/　OCS</span> <b>{topic}</b></header>
      <h1>{heading}</h1><div>{body}</div>
      <footer><span>黄俊凯　/　个人练习 · 本人复核前保留初评标记</span><b>{index:02d} / {total:02d}</b></footer>
    </section>"""


CSS="""@page{size:A4;margin:0}*{box-sizing:border-box}
body{font:15.3px/1.5 Arial,'Microsoft YaHei',sans-serif;color:#193044;margin:0}
section{width:210mm;height:296.5mm;padding:13mm 15mm 16mm;position:relative;break-after:page}
section:last-child{break-after:auto}
h1{letter-spacing:.1px;font-size:23px;margin:10px 0 12px}h2{font-size:17px;margin:0;line-height:1.45}
b{color:#00695e}small{font:400 13px Arial,'Microsoft YaHei',sans-serif;color:#446079}header,footer{display:flex;justify-content:space-between;font-size:13px;color:#435b72;align-items:center}
footer{position:absolute;bottom:8mm;left:15mm;right:15mm;border-top:1px solid #abc0d1;padding-top:7px}
article{border-top:1px solid #abc0d1;padding:14px 0 16px}article:not(:last-child){min-height:282px}
h3{font-size:16px;line-height:1.43;color:#174f93;margin:8px 0 4px}
p{margin:5px 0 0}p[lang=en]{font-size:15.8px;line-height:1.42}
aside{background:#eef4f9;padding:13px 17px;margin:9px 0 13px}
.brief article:not(:last-child){min-height:0}
.brief article{padding:17px 0}
.brief p[lang=en]{font-size:16.5px}
.brief p{font-size:15px;margin:8px 0 0}
.brief h2{color:#174f93}
.extra{border-left:3px solid #00695e;padding:4px 0 4px 16px;margin:12px 0 17px}
.speaker{padding:17px 0 22px;min-height:405px!important}
.speaker .preview{display:flex;align-items:center;gap:18px;margin:12px 0}
.speaker .preview img{display:block;flex:none;width:268px;border:1px solid #b9cfe1}
.speaker .preview div{flex:1}
.speaker p[lang=en]{font-size:17.2px;line-height:1.5}
.speaker small{font-size:12px;line-height:1.42;display:block;margin-top:10px}
.speaker h2{font-size:17px}
"""


def handouts(items):
    questions=items['questions']
    result=[]
    for index in range(9):
        subset=questions[index*3:index*3+3]
        body=''
        for q in subset:
            body+=f"""<article><h2><b>{q['no']}</b>　{escape(q['title'])}　<small>{q['ref']}</small></h2>
              <h3 lang="en">{escape(q['en'])}</h3><p lang="en">{escape(q['english'])}</p>
              <p>{escape(q['chinese'])}</p></article>"""
        if index==8:
            body+="<aside><b>口试练习</b>　先用英文讲一句结论，再用中文说明证据和限制。五道题合计练 3–5 分钟。实际问答语言和时间按现场要求。</aside>"
            for s in items['sets']:
                ids='、'.join(f'{n:02d}' for n in s['ids'])
                body+=f"""<div class="extra"><h2>{s['label']}　<small>{ids}</small></h2><p>{s['prompt']}。核对要点　{s['end']}。</p></div>"""
            body+="<p>复盘时只记真实练习。找出最容易说错的分母、一个当场查不到出处的判断和一个应当收窄的结论。标记相应页码后再练一遍。</p>"
        title='双语问答　/　' + ('问题 '+subset[0]['no']+'–'+subset[-1]['no'] if index<8 else '问题 25 与三轮模拟')
        result.append(sheet(index+1,9,False,'VIVA　 /　 QUESTIONS',title,body))
    blocks=read(WEEK).strip().split('\n## ')[1:]
    assert len(blocks)==7
    short=[]
    for index in range(2):
        body=''
        for block in blocks[3*index:3*(index+1)]:
            head,*parts=block.strip().split('\n\n')
            body+='<article><h2>'+escape(head)+'</h2>'
            for part in parts:
                tag=' lang="en"' if part[0].isascii() else ''
                body+='<p'+tag+'>'+escape(part)+'</p>'
            body+='</article>'
        if not index:
            body+='<aside>按 Viva 第 1–19 页顺序练习。四分钟仅为排练目标。以实际分工和本人核对数量为准。此为 Week 18 的单独练习，不代表出席或已获反馈。</aside>'
        else:
            body+='<aside>现场可追问　If a different passage supports the entire answer, how should I report the retrieval miss alongside answer quality?</aside>'
        short.append(sheet(index+1,2,True,'WEEK 18　 /　 REHEARSAL','Project Symposium　/　'+['开场、案例与方法','结果、限制与讨论'][index],body))
    script=read(VIVA/'OCS_Viva_CN_EN_Script.md').strip().split('\n## ')[1:]
    assert len(script)==26
    speaking=[]
    for index in range(13):
        body=''
        for chunk in script[index*2:index*2+2]:
            head,en,cn,source=chunk.strip().split('\n\n')
            no,title,when=head.split('　')
            with Image.open(VIVA/f'previews/{no}.png') as image:
                image.thumbnail((850,480),Image.Resampling.LANCZOS)
                payload=BytesIO()
                image.save(payload,format='PNG')
                b64=b64encode(payload.getvalue()).decode()
            body+=f"""<article class="speaker"><h2><b>{no}　{when}</b>　{escape(title)}</h2>
                <div class="preview"><img alt="Slide {no}" src="data:image/png;base64,{b64}"><div>{escape(cn)}</div></div>
                <p lang="en">{escape(en)}</p><small>{escape(source)}</small></article>"""
        label='主讲至第 19 页，20–26 备答' if index==9 else ('主讲练习 · 7:20' if index<9 else '备答 · 按问题跳转')
        speaking.append(sheet(index+1,13,False,'VIVA　 /　 SPEAKER NOTES','Viva 双语讲稿　/　'+label,body))
    return [(BINDER,result),(SHORT,short),(SPEECH,speaking)]


def render(page,items):
    summary={}
    for dest,sections in handouts(items):
        page.set_content('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>'+dest.stem+'</title><style>'+CSS+'</style></head><body>'+''.join(sections)+'</body></html>')
        assert page.evaluate("Array.from(document.images).every(im=>im.complete&&im.naturalWidth>0)")
        gaps=page.locator("section").evaluate_all("""nodes=>nodes.map(el=>Math.floor(el.querySelector('footer').getBoundingClientRect().top-el.querySelector(':scope > div').getBoundingClientRect().bottom))""")
        print(dest.name,gaps)
        assert min(gaps)>8, (dest.name,gaps)
        page.pdf(path=dest,format='A4',print_background=True,prefer_css_page_size=True,tagged=True,outline=True)
        missing=[]
        with fitz.open(dest) as doc:
            assert len(doc)==len(sections)
            for i,p in enumerate(doc):
                text=''.join(p.get_text().split())
                assert all(x not in text for x in ['\ufffd','\x00','□'])
                for x,y,x2,y2,*_ in p.get_text('words'):
                    assert x>=-1 and y>=-1 and x2<=p.rect.width+1 and y2<=p.rect.height+1
                if dest==SPEECH:
                    script=read(VIVA/'OCS_Viva_CN_EN_Script.md').strip().split('\n## ')[1:]
                    assert len(p.get_images())==2
                    for section in script[2*i:2*i+2]:
                        for paragraph in section.strip().split('\n\n')[1:3]:
                            if ''.join(paragraph.split()) not in text:
                                missing.append((i,paragraph[:30]))
                if dest==BINDER:
                    for q in items['questions'][i*3:i*3+3]:
                        for key in ['title','en','english','chinese']:
                            if ''.join(q[key].split()) not in text:
                                missing.append((i,q['no'],key))
                p.get_pixmap(matrix=fitz.Matrix(.94,.94)).save(KEEP/(dest.stem+str(i+1)+'.png'))
        assert not missing,missing
        summary[dest.stem]=dict(pages=len(sections),minimum_bottom_gap_px=min(gaps),sha256=digest(dest),missing=missing)
    return summary


def exercise(browser,guide,items,full=False):
    page=browser.new_page(viewport={'width':1380,'height':895},offline=True)
    page.set_default_timeout(6200)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('request',lambda req:errors.append(req.url) if req.url.startswith(('https:','http:')) else None)
    page.goto(guide.resolve().as_uri())
    expect(page.locator('#caseList button')).to_have_count(6)
    assert not errors,errors
    links=page.locator('a').evaluate_all("as=>as.map(a=>a.getAttribute('href'))")
    for href in links:
        if href in ('http://127.0.0.1:8516','http://127.0.0.1:8501'):
            continue
        assert (guide.parent/unquote(href)).is_file(),href
    if full:
        for c in items['cases']:
            page.locator('#caseList button[data-key="'+c['no']+'"]').click()
            assert page.inner_text('#caseQuestion')==c['title']
            assert not page.locator('#caseObs').is_visible()
            page.click('#caseDetails summary')
            assert page.inner_text('#caseLimit')==c['limit']
        page.locator('#caseList button[data-key="050"]').click()
        page.click('#caseDetails summary')
    page.click('[data-page=evidence]')
    for arm,values in items['arms'].items():
        page.locator('#arms button[data-key="'+arm+'"]').click()
        expected=[f'{n}/{d}' for n,d in values]
        expect(page.locator('#measures strong')).to_have_text(expected)
    page.locator('#arms button[data-key="B3"]').click()
    for cell,v in items['extra'].items():
        a,b=cell.split('-')
        page.select_option('#scope',a)
        page.select_option('#style',b)
        expect(page.locator('.bar>span')).to_have_text([str(n)+' / 12' for n in v])
    page.click('[data-page=quiz]')
    if full:
        page.select_option('#set','3')
        for i,q in enumerate(items['questions']):
            page.select_option('#which',str(i))
            assert not page.is_visible('#response')
            assert page.inner_text('#question')==q['title']
            assert page.inner_text('#questionEn')==q['en']
            page.click('#show')
            assert page.inner_text('#cn')==q['chinese'] and page.inner_text('#en')==q['english']
            if i in (1,5,18):
                page.click('#mark')
        page.click('#again')
        expect(page.locator('#which option')).to_have_count(3)
        assert page.inner_text('#question')==items['questions'][1]['title']
        page.click('#start')
        expect(page.locator('#timer')).to_have_text('0:01',timeout=3000)
        page.click('#start')
        page.click('#reset')
        expect(page.locator('#timer')).to_have_text('0:00')
        for i in range(3):
            page.select_option('#set',str(i))
            for n in items['sets'][i]['ids']:
                assert page.inner_text('#question')==items['questions'][n-1]['title']
                page.click('#next')
            assert items['sets'][i]['prompt'] in page.inner_text('#extra')
    page.click('#shuffle')
    assert len(set(page.locator('#which option').all_text_contents()))==5
    page.select_option('#set','1')
    page.locator('#show').focus()
    page.keyboard.press('Enter')
    expect(page.locator('#response')).to_be_visible()
    for width in [1380,1024,768,390,320] if full else [1366,390]:
        page.set_viewport_size({'width':width,'height':895})
        for current in ['intro','evidence','quiz','files']:
            page.locator('[data-page='+current+']').click()
            expect(page.locator('#'+current)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,current)
            if full and width in (1380,390):
                page.screenshot(path=KEEP/f'{current}-{width}.png',full_page=True)
    assert not errors,errors
    page.close()
    return len(links)


def main():
    KEEP.mkdir(parents=True,exist_ok=True)
    build()
    items=data()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
        page=browser.new_page(offline=True)
        pdfs=render(page,items)
        page.close()
        links=exercise(browser,GUIDE,items,True)
        browser.close()
    info=dict(guide=digest(GUIDE),pdfs=pdfs,case_count=6,question_count=25,rounds=3,
              timer=True,random_draw=5,retry=True,configurations=5,verified_primary_cells=35,
              matched_variants=4,links_including_loopback=links,viewports=[1380,1024,768,390,320],
              requests_off_machine=0,errors=[])
    (BASE/'checks/guide.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Study guide passed',links)


if __name__=='__main__':
    main()
