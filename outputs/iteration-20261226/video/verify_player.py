"""Check the finished local player end-to-end. Never request a microphone or record the student."""
import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from edit import WORK,BASE,HERE,DRAFT,digest

PAGE=HERE/"录音与跟读.html"


def main():
    errors=[]
    visited=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.getenv("CHROME_BIN","C:/Program Files/Google/Chrome/Application/chrome.exe"),
            headless=True,args=["--disable-background-networking","--host-resolver-rules=MAP * ~NOTFOUND"])
        try:
            pg=b.new_page(viewport=dict(width=1536,height=920))
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on("request", lambda x: visited.append(x.url))
            pg.goto(PAGE.as_uri())
            expect(pg.locator("#film")).to_have_js_property("duration",267,timeout=22000)
            assert pg.locator("option").count()==21
            assert pg.locator("#film").evaluate("el=>el.duration")==267
            assert pg.locator("#save").is_hidden()
            pg.locator("#clip").select_option("5")
            expect(pg.locator("#en")).to_contain_text("magnified")
            pg.wait_for_timeout(600)
            pg.screenshot(path=WORK/"player-desktop.png")
            for width,height in ((1366,768),(768,1024),(390,844)):
                pg.set_viewport_size(dict(width=width,height=height))
                assert pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1")
            pg.set_viewport_size(dict(width=1440,height=900))
            pg.locator("#restart").click()
            expect(pg.locator("#en")).to_contain_text("Junkai")
            pg.evaluate("""() => {
                const v = document.querySelector('video');
                window.seen = new Set();window.readCues = new Set();
                v.addEventListener('timeupdate',()=>{
                   window.seen.add(document.querySelector('#clip').selectedIndex);
                   window.readCues.add(document.querySelector('#en').innerText);
                })
            }""")
            pg.locator("#read").click()
            start=time.monotonic()
            expect(pg.locator("#film")).to_have_js_property("ended", True, timeout=340000)
            elapsed=round(time.monotonic()-start,2)
            expect(pg.locator("#msg")).to_contain_text("跟读结束")
            actual=pg.evaluate("""() => ({
                sections:window.seen.size,cues:window.readCues.size,
                current:document.querySelector('video').currentTime,
                rate:document.querySelector('video').playbackRate,
                error:!!document.querySelector('video').error,
                mic_permission_requested:!!document.querySelector('#listen').src
            })""")
            assert actual["sections"]==21 and actual["cues"]==44 and not actual["error"]
            assert actual["current"]==267 and actual["rate"]==1 and not actual["mic_permission_requested"]
            assert all(v.startswith("file:") for v in visited) and not errors,(errors,visited)
            stamp=dict(video=digest(DRAFT),player=digest(PAGE),browser="Chrome",seconds_elapsed=elapsed,external_requests=0,
                       javascript_errors=errors,viewport_widths=[1536,1366,768,390],**actual)
            print(stamp)
            (BASE/"checks/player.json").write_text(json.dumps(stamp,indent=2)+"\n",encoding="utf8",newline="\n")
        finally:
            b.close()


if __name__=="__main__":
    main()
