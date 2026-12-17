"""Exercise a fresh USB-kit extraction, without any network or server."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile
import json
import re

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1]
WORK = OUT.parents[1]/'project/qa_system/runtime/midterm-ready'
V = OUT/'validation'


def wait_video(video, predicate, timeout):
    # Poll from the test harness, keeping the landing page's no-script CSP intact.
    deadline = monotonic() + timeout
    while not video.evaluate(predicate):
        if monotonic() >= deadline:
            raise AssertionError(video.evaluate('(v)=>[v.currentTime,v.error?.message,v.paused]'))
        video.page.wait_for_timeout(125)


def main():
    manifest = json.loads((V/'kit.json').read_text('utf8'))
    kit = OUT/manifest['archive']
    assert sha256(kit.read_bytes()).hexdigest() == manifest['archive_sha256']
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK, prefix='答辩 副本 ') as temp, sync_playwright() as pw:
        folder = Path(temp).resolve()
        with ZipFile(kit) as z:
            assert set(z.namelist()) == set(manifest['items'])
            for name, expected in manifest['items'].items():
                assert (folder/name).resolve().is_relative_to(folder)
                assert sha256(z.read(name)).hexdigest() == expected
            z.extractall(folder)
        for md in folder.rglob('*.md'):
            for link in re.findall(r'\]\(([^)\s]+)\)', md.read_text('utf8')):
                if not link.startswith(('http', '#')):
                    assert (md.parent/link).is_file(), (md, link)
        browser = pw.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1360, 'height': 900})
        page.set_default_timeout(30000)
        errors, remote = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: remote.append(r.url) if r.url.startswith('http') else None)
        page.context.set_offline(True)
        home = folder/'请先打开.html'
        page.goto(home.as_uri())
        links = [a.get_attribute('href') for a in page.locator('a').all()]
        local = [s for s in links if not s.startswith(('http', '#'))]
        assert all((folder/s).is_file() for s in local)
        video = page.locator('video')
        video.evaluate('(v) => { v.muted=true; v.playbackRate=2; return v.play() }')
        wait_video(video, '(v)=>v.currentTime>0.2', 30)
        video.evaluate('(v) => v.pause()')
        dur = video.evaluate('(v) => v.duration')
        assert 45 < dur < 47
        page.screenshot(path=str(OUT/'previews/入口.png'), full_page=True)
        video.evaluate('(v) => v.play()')
        wait_video(video, '(v)=>v.ended', 155)
        assert video.evaluate('(v) => v.error === null && v.videoWidth>0')
        page.get_by_text('进入离线练习室', exact=True).click()
        page.wait_for_selector('#slide')
        page.locator('#slide').evaluate('im=>im.decode()')
        assert page.locator('#pages button').count() == 17
        page.go_back()
        assert page.url == home.as_uri()
        page.set_viewport_size({'width': 390, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert not errors and not remote, (errors, remote)
        browser.close()
    receipt = dict(time=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                   archive_sha256=manifest['archive_sha256'], files=len(manifest['items']),
                   local_links=len(local), chrome_offline=True, video_seconds=dur,
                   playback='reached end at 2x', practice_opened=True,
                   mobile_width_checked=390, errors=errors, network_requests=remote)
    (V/'offline.json').write_text(json.dumps(receipt, indent=2)+'\n', 'utf8')
    print(receipt)


if __name__ == '__main__':
    main()
