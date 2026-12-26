from pathlib import Path
from training import *
import tempfile,hashlib
from urllib.parse import unquote
from zipfile import ZipFile, ZIP_DEFLATED
page=O/'打开练习室.html'
raw=get('practice.html')
for key,data in [('SLIDES',rows),('BANK',qa),('TIMES',[clock(i) for i in range(1,9)])]:
    raw=raw.replace('__'+key+'__',json.dumps(data,ensure_ascii=False))
page.write_text(raw,encoding='utf8')
dest=O/'OCS_中期答辩离线包.zip'
with ZipFile(dest,'w',compression=ZIP_DEFLATED) as archive:
    for file in sorted(O.rglob('*')):
        if not file.is_file() or file.name.startswith('~') or file.name.startswith('.'):continue
        if file.suffix not in ('.pptx','.html','.png','.pdf','.mp4','.docx','.md'):continue
        if file.relative_to(O).parts[0] not in ['training','previews','show','school',page.name,'README.md']:continue
        if file.parent.name=='previews' and file.stem.isdigit() and int(file.stem)>13:continue
        archive.write(file,file.relative_to(O).as_posix())
with tempfile.TemporaryDirectory() as tmp:
    with ZipFile(dest) as archive:
        assert not archive.testzip()
        archive.extractall(tmp)
        files=len(archive.namelist())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
        p=browser.new_page(viewport={'width':1366,'height':800},offline=True)
        errors=[]
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.set_default_timeout(20000)
        p.set_default_navigation_timeout(60000)
        p.goto((Path(tmp)/page.name).as_uri())
        for a in p.locator('a').all():assert (Path(tmp)/unquote(a.get_attribute('href'))).is_file()
        for i in range(13):
            p.select_option('#goto',str(i))
            p.wait_for_function("()=>document.querySelector('img').complete && document.querySelector('img').naturalWidth>0")
            assert p.inner_text('#en')==rows[i][2]
        p.select_option('#goto','7')
        assert p.inner_text('#next')=='结束计时'
        p.click('#next')
        assert p.inner_text('#counter')=='8 / 8'
        p.select_option('#goto','0')
        p.click('#play');p.wait_for_timeout(1150);p.click('#play');assert p.inner_text('#timer')=='0:01'
        p.click('#hide');assert not p.is_visible('#en')
        p.click('#hide');p.keyboard.press('ArrowRight');assert p.inner_text('#heading')==rows[1][0]
        p.click('#modeQuiz')
        for i in range(4):
            p.select_option('#group',index=i)
            ids=set()
            for j in range(5):
                q=p.inner_text('#question')
                assert q not in ids
                ids.add(q)
                if i<3:assert q==qa[5*i+j][1]
                p.click('#answer summary');p.click('#more>summary');p.click('#reply summary')
                assert p.inner_text('#resp')
                p.click('#retry' if j==0 else '#pass')
            assert '本轮完成' in p.inner_text('#index')
        p.click('#revise');assert p.is_enabled('#pass')
        p.click('#modeTalk');p.select_option('#goto','6')
        for width in [1366,390]:
            p.set_viewport_size({'width':width,'height':820})
            assert p.evaluate('()=>document.body.scrollWidth<=innerWidth')
        browser.close();assert not errors,errors
(O/'validation/kit.json').write_text(json.dumps(dict(files=files,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),slides=13,questions=30,tested='Offline unpack, links, image loads, script alignment, timer, keyboard, 3 rounds, random round, retry, mobile width.'),indent=2)+'\n',encoding='utf8')
print('Verified',files,'files')
