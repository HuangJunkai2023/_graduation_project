"""Run the archived local demo in a private, disposable Streamlit session using Python Playwright."""
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
from tempfile import TemporaryDirectory
import time
from urllib.request import ProxyHandler, build_opener

from playwright.sync_api import expect, sync_playwright


OUT = Path(__file__).resolve().parents[1]
APP = OUT.parents[1] / "project/qa_system"
WORK = APP / "runtime/midterm-ready"
DB = APP / "runtime/research/kb.sqlite3"
PYTHON = APP / ".venv-win/Scripts/python.exe"
CHROME = os.getenv("CHROME_BIN", "C:/Program Files/Google/Chrome/Application/chrome.exe")
LOCAL = "127.0.0.1"

# Restrict the child process as well as the browser. Stop on any attempt to
# open a second database or to connect outside the loopback interface.
SERVER = """
import os, runpy, sys
from pathlib import Path
def offline(event, args):
    if event == "socket.connect" and args[1][0] not in ("127.0.0.1", "::1"):
        raise PermissionError("External connections disabled")
    if event == "sqlite3.connect" and Path(args[0]).resolve() != Path(os.environ["OCS_DB_PATH"]):
        raise PermissionError("Unexpected database")
sys.addaudithook(offline)
sys.argv[0] = "streamlit"
runpy.run_module("streamlit", run_name="__main__")
"""


def exercise(page):
    expect.set_options(timeout=30000)
    page.locator(".brand").wait_for()
    counts = [int(x.replace(",", "")) for x in re.findall(r"[\d,]+", page.locator(".stats").inner_text())]
    assert counts == [25, 3341, 3341]
    expect(page.get_by_text("纯本地检索，不发送问题和原文。")).to_be_visible()
    lookup = page.get_by_role("tabpanel", name="标准问答")
    checks = []

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def clear():
        click("清空本次对话")
        expect(lookup.get_by_role("button", name="核对仪器精度")).to_be_visible()
        expect(lookup.locator(".answer")).to_have_count(0)

    def ask(key, question, status, button=False):
        if button:
            click(question)
        else:
            field = page.locator("textarea").first
            field.fill(question)
            field.press("Enter")
            expect(lookup.locator(".ask")).to_have_text(question)
        expect(lookup.locator(".answer .lbl")).to_have_text(status)
        expect(lookup.locator(".flow")).to_contain_text("未调用问答模型")
        checks.append({"key": key, "status": status})

    def capture(panel, name, selectors):
        boxes = [panel.locator(css).first.bounding_box() for css in selectors]
        x = min(b["x"] for b in boxes)
        y = min(b["y"] for b in boxes)
        w = max(b["x"]+b["width"] for b in boxes)-x
        h = max(b["y"]+b["height"] for b in boxes)-y
        page.screenshot(path=OUT/"show"/(name+".png"),full_page=True,
                        clip=dict(x=x,y=y,width=w,height=h))

    def verify_page(panel, number):
        expect(panel.locator(".ref")).to_contain_text(f"PDF第{number}页")
        image = panel.get_by_test_id("stImage")
        if number == 10:
            panel.get_by_role("button", name="放大相关段落").click()
            expect(image).to_contain_text("扭矩测试仪精度")
        panel.get_by_role("button", name="查看 PDF 原文页").click()
        expect(image).to_contain_text(re.compile(f"文件第 {number} 页.*整页"))
        expect(image.locator("img")).to_be_visible()
        handle = image.locator("img").element_handle()
        page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=handle)
        checks[-1]["pdf_file_page"] = number

    ask("079_context", "我想比较TB/T2073-2020与GB/T32578-2016。", "仅检索原文")
    follow = "那该标准的最小长度呢？"
    ask("079_follow_up", follow, "需要补充上文")
    expect(lookup.get_by_role("button", name="选择 GBT32578-2016")).to_be_visible()
    capture(lookup, "079", [".ask",".answer","button:has-text('选择 GBT32578-2016')"])
    ask("079_selected", "选择 TBT2073-2020", "依据不足", button=True)
    expect(lookup.locator(".flow")).to_contain_text("TBT2073-2020")
    expect(lookup.locator(".flow")).to_contain_text("门控保留 0 段")
    clear()
    ask("after_reset", follow, "需要补充上文")
    expect(lookup.get_by_role("button", name=re.compile("^选择 "))).to_have_count(0)
    clear()
    ask("fullwidth_dash", "请查 TB/T 2074－2010 的紧固力矩试验要求。", "未收录指定版本")
    expect(lookup.locator(".flow")).to_contain_text("TBT2074-2010")
    clear()
    ask("unbound_year", "请按2010版说明紧固力矩试验所用扭矩测试仪精度要求。", "需要补充上文")
    ask("bind_family", "TB/T 2074", "未收录指定版本")
    clear()
    ask("local_bm25", "核对仪器精度", "仅检索原文", button=True)
    verify_page(lookup, 10)
    for i, years in enumerate(("2020版或2010版", "2010版或2020版")):
        ask(f"ambiguous_{i+1}", f"那按{years}呢？", "请确认版本")
        for year in (2010, 2020):
            expect(lookup.get_by_role("button", name=f"选择 TBT2074-{year}")).to_be_visible()
        ask(f"select_{i+1}", "选择 TBT2074-2020", "仅检索原文", button=True)
    clear()

    page.get_by_role("tab", name="离线回放").click()
    playback = page.get_by_role("tabpanel", name="离线回放")
    for case, status, number in [("003", "带引文的回答", 6), ("041", "量值需核对，已暂缓展示答案", 10)]:
        if case == "041":
            playback.get_by_test_id("stSelectbox").first.locator("input").click()
            page.get_by_text(re.compile("test-041.*仪器精度")).first.click()
            expect(playback.locator(".answer")).to_have_count(0)
        click("读取本机记录")
        expect(playback.locator(".answer .lbl")).to_have_text(status)
        expect(playback.locator(".flow")).to_contain_text("deepseek-v4-pro")
        checks.append({"key": "replay_" + case, "status": status})
        expect(playback.locator(".ref").first).to_be_visible()
        capture(playback, case, [".ask",".answer",".ref"])
        verify_page(playback, number)
    return {"counts": counts, "checks": checks}


def run(tmp):
    with socket.socket() as sock:
        sock.bind((LOCAL, 0))
        port = sock.getsockname()[1]
    url = f"http://{LOCAL}:{port}/"
    copy = tmp / "kb.sqlite3"
    shutil.copyfile(DB, copy)
    env = dict(os.environ, OCS_DB_PATH=str(copy), DEEPSEEK_API_KEY="", EMBEDDING_API_KEY="",
               TEMP=str(tmp), TMP=str(tmp), NO_PROXY=LOCAL)
    cmd = [PYTHON, "-I", "-B", "-X", "utf8", "-c", SERVER, "run", "app.py",
           f"--server.port={port}", f"--server.address={LOCAL}", "--server.headless=true",
           "--server.fileWatcherType=none", "--browser.gatherUsageStats=false"]
    process = subprocess.Popen(cmd, cwd=APP, env=env, creationflags=subprocess.CREATE_NO_WINDOW,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = build_opener(ProxyHandler({}))
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Local server exited")
            try:
                with local.open(url + "_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.25)
        else:
            raise TimeoutError("Local server unavailable")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=CHROME, env=env, headless=True,
                args=["--disable-background-networking", "--no-proxy-server",
                      "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"])
            try:
                page = browser.new_page(viewport={"width": 1240, "height": 1660}, device_scale_factor=2, service_workers="block")
                page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(url)
                           else route.abort())
                page.goto(url)
                result = exercise(page)
                assert not page.get_by_test_id("stException").count()
                assert not (tmp / "api_usage.jsonl").exists()
            finally:
                browser.close()
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    # The Windows virtual-environment launcher may exit a moment before its worker.
    for _ in range(40):
        with socket.socket() as probe:
            probe.settimeout(1)
            if probe.connect_ex((LOCAL, port)) != 0:
                break
        time.sleep(.25)
    else:
        raise RuntimeError("Local test service still active")
    return result


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    before = hashlib.sha256(DB.read_bytes()).digest()
    with TemporaryDirectory(dir=WORK, prefix="browser-") as folder:
        result = run(Path(folder))
    assert hashlib.sha256(DB.read_bytes()).digest() == before
    result.update(time=datetime.now().astimezone().isoformat(timespec="seconds"), passed=True,
                  browser="Chrome", local_only=True, live_calls=0, database_unchanged=True, server_stopped=True)
    (OUT / "validation/demo.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf8")
    print(f"Passed {len(result['checks'])} browser checks. Local server stopped.")
