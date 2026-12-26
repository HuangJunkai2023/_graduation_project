"""Record genuine interactions with a loopback-only sandbox of the current Streamlit app."""
import os
import sys
import json
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import time

from playwright.sync_api import expect
import cv2

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ROOT=BASE.parents[2]
QA=ROOT/"project/qa_system"
WORK=QA/"runtime/iteration-20261226"
VIDEO=WORK/"flash-video"
os.environ["PLAYWRIGHT_BROWSERS_PATH"]=str(WORK/"pw")
sys.path.insert(0,str(ROOT/"outputs/midterm-2027-01-04/source"))
import demo_check as sandbox

# Enlarge the pointer for viewers, suppress browser chrome and mask uncited source blocks.
# The app data, requests, logic and messages are not modified.
POINTER="""
(() => {
 const dot=document.createElement('div');
 dot.style.cssText='position:fixed;pointer-events:none;z-index:2147483647;width:25px;height:25px;border:3px solid #027D85;box-shadow:0 0 0 2px #ffffffcd;border-radius:50%;background:#00948725;transition:transform .12s;display:none;';
 document.body.appendChild(dot);
 addEventListener('mousemove',e=>{dot.style.left=(e.clientX-13)+'px';dot.style.top=(e.clientY-13)+'px';dot.style.display='block';},true);
 addEventListener('mousedown',()=>dot.style.transform='scale(0.67)',true);
 addEventListener('mouseup',()=>dot.style.transform='scale(1)',true);
})()
"""
MASK="""
[data-testid=stHeader], [data-testid=stToolbar] {visibility:hidden!important}
[data-testid=stImage] img {clip-path:inset(38% 0 37% 0)}
[data-testid=stImage] {background:#ebf1f5}
[data-testid=stText] {filter:blur(10px)}
"""


def record(original):
    url=original.url
    start=time.monotonic()
    context=original.context.browser.new_context(viewport={"width":1280,"height":568},device_scale_factor=1,
        record_video_dir=str(VIDEO),record_video_size={"width":1280,"height":568},
        locale="zh-CN",service_workers="block",reduced_motion="reduce")
    pg=context.new_page()
    video=pg.video
    pg.set_default_timeout(20000)
    pg.route("**/*",lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
    expect.set_options(timeout=27000)
    marks=[]

    def move(target):
        target.scroll_into_view_if_needed()
        bounds=target.bounding_box()
        pg.mouse.move(bounds["x"]+bounds["width"]/2,bounds["y"]+bounds["height"]/2,steps=22)
        pg.wait_for_timeout(250)

    def button(label):
        control=pg.get_by_role("button",name=label,exact=True)
        move(control)
        control.click()

    def select(label):
        ctrl=pg.get_by_role("tab",name=label)
        move(ctrl)
        ctrl.click()

    def type_query(question):
        edit=pg.locator("textarea").first
        move(edit)
        edit.click()
        for c in question:
            pg.keyboard.insert_text(c)
            pg.wait_for_timeout(47)
        pg.wait_for_timeout(270)
        edit.press("Enter")

    def target(el,top=42):
        el.evaluate("""(e,t)=>{const main=document.querySelector('[data-testid="stMain"]');
            main.scrollBy({top:e.getBoundingClientRect().top-t,behavior:'smooth'})}""",top)
        pg.wait_for_timeout(700)

    def begin(key):
        marks.append({"name":key,"start":round(time.monotonic()-start,3)})
        pg.wait_for_timeout(300)

    def done():
        pg.mouse.move(1198,527,steps=14)
        pg.wait_for_timeout(1200)
        pg.screenshot(path=VIDEO/(marks[-1]["name"]+".png"))
        marks[-1]["end"]=round(time.monotonic()-start,3)
        print(marks[-1],flush=True)

    try:
        pg.goto(url,wait_until="domcontentloaded")
        pg.locator(".brand").wait_for()
        pg.add_style_tag(content=MASK)
        pg.evaluate(POINTER)
        expect(pg.get_by_role("combobox",name="问答模型")).to_have_value("deepseek-flash")
        expect(pg.locator(".stats")).to_contain_text("3,341")
        lookup=pg.get_by_role("tabpanel",name="标准问答")
        main=pg.get_by_test_id("stMain")
        begin("home")
        move(pg.get_by_text("纯本地检索，不发送问题和原文。",exact=True))
        done()

        begin("local")
        button("核对仪器精度")
        expect(lookup.locator(".answer .lbl")).to_have_text("仅检索原文")
        expect(lookup.locator(".ref")).to_contain_text("PDF第10页")
        target(lookup.locator(".ask"),12)
        done()

        begin("page")
        button("放大相关段落")
        img=lookup.get_by_test_id("stImage")
        expect(img).to_contain_text("扭矩测试仪精度")
        target(lookup.locator(".ref"),34)
        done()

        begin("year")
        type_query("那按2010版或2020版呢？")
        expect(lookup.locator(".answer .lbl")).to_have_text("请确认版本")
        target(lookup.locator(".ask"),104)
        done()

        begin("absent")
        button("选择 TBT2074-2010")
        expect(lookup.locator(".answer .lbl")).to_have_text("未收录指定版本")
        expect(lookup.locator(".flow")).to_contain_text("未调用问答模型")
        target(lookup.locator(".ask"),110)
        done()

        begin("compare")
        button("清空本次对话")
        expect(lookup.get_by_role("button",name="核对仪器精度")).to_be_visible()
        type_query("我想比较TB/T2073-2020与GB/T32578-2016。")
        expect(lookup.locator(".answer .lbl")).to_have_text("仅检索原文")
        target(lookup.locator(".ask"),45)
        done()

        begin("context")
        type_query("那该标准的最小长度呢？")
        expect(lookup.locator(".answer .lbl")).to_have_text("需要补充上文")
        expect(lookup.get_by_role("button",name="选择 GBT32578-2016")).to_be_visible()
        target(lookup.locator(".ask"),74)
        done()

        begin("stop")
        button("选择 TBT2073-2020")
        expect(lookup.locator(".answer .lbl")).to_have_text("依据不足")
        expect(lookup.locator(".flow")).to_contain_text("门控保留 0 段")
        target(lookup.locator(".ask"),74)
        done()

        begin("both")
        select("Flash 同题对照")
        panel=pg.get_by_role("tabpanel",name="Flash 同题对照")
        button("查看两份回答")
        expect(panel.locator(".answer .body").first).to_contain_text("保持规定时间")
        expect(panel.locator(".answer .lbl").nth(1)).to_contain_text("带引文的回答")
        target(panel.locator(".ask").first,20)
        done()

        begin("cited")
        ctl=panel.get_by_text("核对 B3 引文与原件",exact=True)
        move(ctl)
        ctl.click()
        expect(panel.locator(".ref")).to_contain_text("PDF第6页")
        expect(panel.locator(".quote").last).to_be_visible()
        pg.wait_for_timeout(950)
        target(panel.locator(".ask").last,10)
        qlast=panel.locator(".quote").last
        box=qlast.bounding_box()
        if box["y"]+box["height"]>553:
            target(qlast,465)
        assert 4<panel.locator(".ref").bounding_box()["y"]<525
        box=qlast.bounding_box()
        assert box["y"]+box["height"]<562,box
        done()

        begin("held")
        selector=panel.get_by_test_id("stSelectbox").first.locator("input")
        selector.scroll_into_view_if_needed()
        selector.click()
        selector.fill("041")
        pg.get_by_text(re.compile("test-041.*仪器精度")).first.click()
        expect(panel.locator(".answer")).to_have_count(0)
        button("查看两份回答")
        expect(panel.locator(".answer .lbl").nth(1)).to_contain_text("暂缓展示")
        expect(panel.locator(".ref")).to_contain_text("PDF第10页")
        target(panel.locator(".ask").first,30)
        done()

        begin("mass")
        select("对照案例")
        tab=pg.get_by_role("tabpanel",name="对照案例")
        button("读取对照")
        expect(tab.locator(".answer .lbl").last).to_contain_text("展示前暂缓")
        expect(tab.locator(".answer .body").last).to_contain_text("质量")
        expect(tab.get_by_text("门控通过",exact=False)).to_have_count(2)
        target(tab.get_by_test_id("stHorizontalBlock").last,60)
        done()

        begin("refusal")
        ctrl=tab.get_by_text("相邻条款",exact=True)
        move(ctrl)
        ctrl.click()
        button("读取对照")
        expect(tab.locator(".answer .lbl").last).to_have_text("模型判断依据不足")
        target(tab.get_by_test_id("stHorizontalBlock").last,54)
        done()
        assert not pg.get_by_test_id("stException").count()
        pg.wait_for_timeout(450)
    except Exception:
        pg.screenshot(path=VIDEO/"recording-error.png")
        raise
    finally:
        context.close()
    stream=video.path()
    capture=cv2.VideoCapture(str(stream))
    duration=capture.get(cv2.CAP_PROP_FRAME_COUNT)/capture.get(cv2.CAP_PROP_FPS)
    rate=capture.get(cv2.CAP_PROP_FPS)
    capture.release()
    # WebM duration may be estimated. Keyframe positions are rechecked during editing.
    result=dict(raw=stream.name,sha256=sha256(stream.read_bytes()).hexdigest(),
                fps=rate,duration=duration,marks=marks)
    return result


def main():
    VIDEO.mkdir(exist_ok=True,parents=True)
    sandbox.exercise=record
    before=sha256(sandbox.DB.read_bytes()).hexdigest()
    with TemporaryDirectory(dir=VIDEO,prefix="temporary-server-") as folder:
        result=sandbox.run(Path(folder))
    assert sha256(sandbox.DB.read_bytes()).hexdigest()==before
    result.update(database_unchanged=True,external_requests=0,source_version=sha256((QA/"app.py").read_bytes()).hexdigest(),
                  pair_reader=sha256((QA/"ocs_qa/flash_archive.py").read_bytes()).hexdigest())
    (VIDEO/"capture.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    print(result["raw"],result["duration"])


if __name__=="__main__":
    main()
