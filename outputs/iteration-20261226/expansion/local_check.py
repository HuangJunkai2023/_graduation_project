"""Non-submitting Windows smoke check of the owner's two loopback-only services."""
from pathlib import Path
import json
from hashlib import sha256
import re
import os
from playwright.sync_api import sync_playwright,expect

HERE=Path(__file__).resolve().parent
QA=HERE.parents[2]/"project/qa_system"
OUT=QA/"runtime/iteration-20261226/flash-ui"
DB=QA/"runtime/research/kb.sqlite3"


def storage():
    roots=[QA/"runtime/midterm-review/student", QA/"runtime/research/submission_recheck",
           QA/"runtime/comparison-v1/review/student",
           QA/"runtime/comparison-v1/review/student-results"]
    files=[p for r in roots for p in r.rglob("*") if p.is_file()]
    return [sha256(x.read_bytes()).digest() for x in [DB,*sorted(files)]]


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    before=storage()
    expect.set_options(timeout=30000)
    events=[]
    failures=[]
    state={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="chrome",headless=True,args=["--disable-background-networking",
                             "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"])
        try:
            for port in (8501,8516):
                u=f"http://127.0.0.1:{port}/"
                pg=b.new_page(viewport=dict(width=1440,height=920),service_workers="block")
                pg.on("pageerror",lambda x:failures.append(type(x).__name__))
                pg.route("**/*",lambda r:r.continue_() if r.request.url.startswith(u) else r.abort())
                pg.on("request",lambda rq:events.append(rq.url))
                pg.on("websocket",lambda ws:events.append(ws.url))
                resp=pg.goto(u+"_stcore/health")
                assert resp.status==200 and resp.text().strip()=="ok"
                try:
                    pg.goto(u,wait_until="domcontentloaded")
                    if port==8501:
                        expect(pg.get_by_role("combobox",name="问答模型")).to_have_value("deepseek-flash")
                        expect(pg.get_by_role("switch",name="使用 DeepSeek 生成答案")).not_to_be_checked()
                        expect(pg.locator(".stats")).to_contain_text("3,341")
                        pg.get_by_role("tab",name="Flash 同题对照").click()
                        tab=pg.get_by_role("tabpanel",name="Flash 同题对照")
                        tab.get_by_role("button",name="查看两份回答").click()
                        expect(tab.locator(".answer .lbl").first).to_contain_text("D0")
                        expect(tab.locator(".answer .lbl").nth(1)).to_contain_text("B3")
                        tab.get_by_text("核对 B3 引文与原件",exact=True).click()
                        expect(tab.locator(".ref")).to_contain_text("PDF第6页")
                        state.update(default_flash=True,local_only=True,saved_pair=True)
                    else:
                        switch=pg.get_by_role("switch",name="Flash 补充实验复核")
                        expect(switch).to_be_visible()
                        switch.press("Space")
                        expect(switch).to_be_checked()
                        nav=pg.get_by_role("checkbox",name="补充实验进度与导出")
                        expect(nav).to_be_visible()
                        nav.press("Space")
                        expect(nav).to_be_checked()
                        expect(pg.get_by_role("button",name="导出本人 Flash 结果")).to_be_visible()
                        expect(pg.get_by_text(re.compile("原测试题可用依据"))).to_be_visible()
                        state.update(progress_ui=True,no_grade_submitted=True)
                    expect(pg.get_by_test_id("stException")).to_have_count(0)
                    expect(pg.get_by_test_id("stAlertContentError")).to_have_count(0)
                    pg.wait_for_timeout(420)
                    pg.screenshot(path=OUT/f"{port}.png")
                except Exception:
                    pg.screenshot(path=OUT/f"{port}-fail.png")
                    raise
                finally:
                    pg.close()
        finally:
            b.close()
    assert before==storage()
    assert not failures and all(x.startswith(("ws://127.0.0.1:","http://127.0.0.1:","data:","blob:")) for x in events)
    state.update(loopback_ports=[8501,8516],external_requests=0,frozen_db_unchanged=True,
                 review_files_unchanged=True,javascript_errors=0)
    print(state)
    (HERE/"reproduce/local-ui.json").write_text(json.dumps(state,indent=2)+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    main()
