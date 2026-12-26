"""Capture the real December 26 Flash view, isolated from the network and the frozen DB."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import sys
import re
import json
import math
from playwright.sync_api import expect

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
QA=ROOT/"project/qa_system"
TEMP=QA/"runtime/iteration-20261226/flash-slides"
OUT=TEMP/"actual"
sys.path.insert(0,str(ROOT/"outputs/midterm-2027-01-04/source"))
import demo_check as sandbox


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def capture(p):
    expect.set_options(timeout=25000)
    p.set_viewport_size(dict(width=1274,height=2150))
    p.get_by_role("tab",name="Flash 同题对照").click()
    tab=p.get_by_role("tabpanel",name="Flash 同题对照")
    trigger=tab.get_by_role("button",name="查看两份回答",exact=True)
    sel=tab.get_by_role("combobox",name="对照题号")
    expect(p.get_by_role("combobox",name="问答模型")).to_have_value("deepseek-flash")
    rows={}
    for key,number in [("003",6),("041",10),("065",None),("079",None)]:
        if key!="003":
            sel.click()
            sel.fill(key)
            p.get_by_text(re.compile("^test-"+key)).first.click()
            expect(tab.locator(".answer")).to_have_count(0)
        trigger.click()
        expect(tab.locator(".answer .body").first).to_be_visible()
        if not number:
            expect(tab.get_by_text("归档时在本地停止",exact=False)).to_be_visible()
            expect(tab.locator(".answer .lbl").nth(1)).to_contain_text("未收录指定版本" if key=="065" else "需要补充上文")
            if key=="079":
                expect(tab.get_by_text(re.compile("^上文.*我想比较.*2073"))).to_be_visible()
            continue
        ctl=tab.get_by_text("核对 B3 引文与原件",exact=True)
        ctl.click()
        viewer=tab.get_by_test_id("stExpander").first
        expect(viewer.locator(".ref")).to_be_visible()
        expect(viewer.locator(".ref")).to_contain_text(f"PDF第{number}页")
        expect(viewer.locator(".flow")).to_contain_text("deepseek-flash")
        expect(viewer.locator(".answer .lbl")).to_contain_text("带引文的回答" if key=="003" else "暂缓展示")
        p.wait_for_timeout(850)
        p.mouse.move(6,6)
        title=viewer.locator(".ask").bounding_box()
        answer=viewer.locator(".answer").bounding_box()
        last=viewer.locator(".ref").bounding_box() if key=="003" else answer
        boxes={"case-"+key:dict(x=math.floor(title["x"]),y=math.floor(title["y"]),
                          width=math.ceil(title["width"]),height=math.ceil(last["y"]+last["height"]-title["y"]))}
        if key=="041":
            boxes["notice-041"]=dict(x=math.floor(answer["x"]), y=math.floor(answer["y"]),
                               width=600,height=math.ceil(answer["height"]))
        for name,rect in boxes.items():
            target=OUT/(name+".png")
            p.screenshot(path=target,clip=rect,scale="device")
            rows[name]=dict(file=target.name,sha256=sha(target),css_box=rect)
            print(name,rect,flush=True)
        viewer.get_by_role("button",name="放大相关段落").click()
        expect(viewer.get_by_test_id("stImage")).to_contain_text(f"文件第 {number} 页")
    assert not p.get_by_test_id("stException").count()
    return rows


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    sandbox.exercise=capture
    before=sha(sandbox.DB)
    with TemporaryDirectory(dir=TEMP) as tmp:
        records=sandbox.run(Path(tmp))
    assert sha(sandbox.DB)==before
    proof=dict(screen=records,database_unchanged=True,external_calls=0,source=sha(QA/"app.py"),
               flash=sha(QA/"ocs_qa/flash_archive.py"),checked=["003","041","065","079"])
    (OUT/"source.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf8",newline="\n")
