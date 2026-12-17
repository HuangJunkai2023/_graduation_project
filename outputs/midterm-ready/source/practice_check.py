"""Browser regression for the actual standalone HTML, including all mock sessions."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parents[1]
WORK=OUT.parents[1]/'project/qa_system/runtime/midterm-ready'
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':1360,'height':875},accept_downloads=True)
        page.set_default_timeout(6000)
        requests=[];errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r: requests.append(r.url) if r.url.startswith('http') else None)
        page.context.set_offline(True)
        page.goto((OUT/'training/中期答辩练习室.html').as_uri())
        click=lambda sel: page.locator('#'+sel).click()
        assert page.locator('#pages button').count()==17,errors
        click('timer');page.wait_for_timeout(1350);click('timer')
        assert page.inner_text('#clock')!='00:00'
        click('hide');assert page.is_hidden('#notes')
        click('hide');click('reset')
        for sel,size in [('pages',17),('backup',5)]:
            for i in range(size):
                page.locator('#'+sel+' button').nth(i).click()
                page.locator('#slide').evaluate('im=>im.decode()')
                assert page.locator('#slide').evaluate('im=>im.naturalWidth')==1440
                assert len(page.inner_text('#text'))>5 and page.inner_text('#key')
                if i==11:page.screenshot(path=str(OUT/'previews/练习室.png'))
        page.select_option('#route','short')
        assert page.locator('#pages button').count()==15
        page.locator('#pages button').nth(5).click();click('next')
        assert page.inner_text('#position')=='第 9 页'
        page.select_option('#lang','en');assert page.inner_text('#text').startswith('The system')
        click('exam')
        for i in range(36):
            page.select_option('#question',str(i));click('reveal')
            assert all(len(page.text_content('#'+k))>5 for k in ('qtitle','zanswer','eanswer','follow','followAns'))
        click('random');assert page.is_hidden('#answers')
        click('testtab')
        for n in range(3):
            page.select_option('#round',str(n));click('begin')
            for i in range(5):
                assert page.is_hidden('#judgebox') and page.is_hidden('#challenge')
                click('more');assert page.inner_text('#probe')
                click('judge');assert page.inner_text('#brief')
                if n==1 and i==0:page.screenshot(path=str(OUT/'previews/模拟.png'))
                click('ok' if i!=1 else 'review')
            assert '已完成 5 题' in page.inner_text('#progress')
            with page.expect_download() as download: click('save')
            data=json.loads(download.value.path().read_text('utf8'))
            assert len(data['marks'])==5 and data['selfAssessed'] and not data['marks'][1]['ok']
            click('weak');assert '1 / 1' in page.inner_text('#stage')
            click('more');click('judge');click('ok');assert page.is_disabled('#weak')
        page.set_viewport_size({'width':390,'height':820})
        for t in ('speak','exam','testtab'):
            click(t)
            if t=='exam':click('reveal')
            if t=='testtab':click('begin');click('more');click('judge')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),t
        assert not errors and not requests,(errors,requests)
        browser.close()
    report=dict(full=17,short=15,backup=5,question_count=36,rounds=3,key_questions=15,
                retry=True,download=True,timer=True,desktop_mobile=True,errors=errors,requests=requests)
    (OUT/'validation/practice.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
    print(report)
if __name__=='__main__':main()
