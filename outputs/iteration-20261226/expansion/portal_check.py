"""Exercise the offline guide in Chrome at phone, tablet and laptop sizes."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
from hashlib import sha256
import argparse
import json
import re

from playwright.sync_api import sync_playwright, expect
from guide import ROOT, OUT, questions

PICS = ROOT.parents[2]/"project/qa_system/runtime/iteration-20261226/flash-guide"
VIEWS = ("story", "study", "drill", "files")


def linked(page, path):
    links = set(page.locator("[href]").evaluate_all("els=>els.map(a=>a.getAttribute('href'))"))
    for raw in links:
        if raw.startswith("#"):
            assert raw[1:] in VIEWS
        elif raw.startswith("http"):
            assert raw in {"http://127.0.0.1:8516","http://127.0.0.1:8501"}
        else:
            assert (path.parent / unquote(urlsplit(raw).path)).is_file(),raw
    return len(links)


def study(pg, root):
    pg.locator('nav a[href="#study"]').click()
    expect(pg.locator("#study")).to_be_visible()
    pairs = json.loads((root/"tables/summary.json").read_text(encoding="utf-8"))["paired"]
    count=0
    for p in pairs:
        for tag,key in (("pop","population"),("ref","reference"),("metric","endpoint")):
            if pg.locator("#"+tag).input_value()!=p[key]:
                pg.locator("#"+tag).select_option(p[key])
        assert pg.locator("#grid .cell").count()==p["n"]
        for css,metric in zip(("win","loss","hit","miss"),("wins","losses","both","neither")):
            assert pg.locator("#grid ."+css).count()==p[metric], p
        for tag,key in (("bcount","wins"),("rcount","losses")):
            b=pg.locator("#"+tag).inner_text()
            assert b.startswith(str(p[key]+p["both"])+" / "+str(p["n"])), (b,p)
        assert abs(float(pg.locator("#pp").inner_text().replace("−","-"))-p["diff_pp"])<0.051
        ci=pg.locator("#ci").inner_text().replace("−","-")
        lo,hi=[float(k) for k in re.findall(r"[+-]?\d+\.\d",ci)]
        assert abs(lo-p["lo_pp"])<.051 and abs(hi-p["hi_pp"])<.051
        pg.locator("#grid button").last.click()
        assert pg.locator("#grid .selected").count()==1
        assert pg.locator("#grid .selected").get_attribute("title").split()[0] in pg.locator("#example").inner_text()
        count+=p["n"]
    pg.locator("#reset").click()
    assert pg.locator("#bcount").inner_text().startswith("52 / 64")
    pg.locator('#grid button[title^="test-041 "]').click()
    assert "暂缓展示" in pg.locator("#example").inner_text()
    for detail in pg.locator("#study details").all():
        detail.locator("summary").click()
        assert detail.locator("p").first.is_visible()
        detail.locator("summary").click()
    pg.locator("#mapping summary").click()
    assert pg.locator("#lineID option").count()==80
    if root==ROOT:
        pg.locator("#mapping").screenshot(path=str(PICS/"lineage.png"))
    for i in range(1,81):
        code=f"test-{i:03d}"
        pg.locator("#lineID").select_option(code)
        assert pg.locator("#howmany").text_content().startswith(code)
        assert pg.locator("#lineage tr").count()==5
    pg.locator("#sample").click()
    assert "有 2 份" in pg.locator("#howmany").text_content() and "有 3 份" in pg.locator("#howmany").text_content()
    pg.locator("#mapping summary").click()
    return len(pairs), count


def drill(pg):
    pg.locator('nav a[href="#drill"]').click()
    expect(pg.locator("#drill")).to_be_visible()
    total=0
    for i,(zh,en,reply,cn,sheet) in enumerate(questions()):
        pg.locator("#choices button").nth(i).click()
        assert pg.locator("#explain").is_hidden()
        assert pg.locator("#enq").text_content()==en and pg.locator("#qzh").text_content()==zh
        pg.locator("#show").click()
        assert pg.locator("#explain").is_visible()
        assert pg.locator("#enreply").text_content()==reply and pg.locator("#cnreply").text_content()==cn
        assert pg.locator("#sheet").get_attribute("href").endswith("#page="+re.match(r"\d+",sheet)[0])
        total+=1
    pg.locator("#next").click()
    assert pg.locator("#qnumber").inner_text().endswith("01 / 36")
    pg.locator("#mark").click()
    pg.locator("#another").click()
    assert not pg.locator("#qnumber").inner_text().endswith("01 / 36")
    pg.locator("#only").check()
    assert pg.locator("#choices button").count()==1 and pg.locator("#next").is_disabled()
    pg.locator("#search").fill("unlikely-sample-000")
    assert pg.locator("#empty").is_visible()
    pg.locator("#clear").click()
    pg.locator("#search").fill("Flash")
    assert 0<pg.locator("#choices button").count()<total
    pg.locator("#search").fill("")
    pg.locator("#clock").click()
    expect(pg.locator("#duration")).not_to_have_text("00:00",timeout=3000)
    pg.locator("#show").click()
    assert pg.locator("#clock").inner_text()=="继续计时"
    pg.locator("#next").click()
    assert pg.locator("#duration").inner_text()=="00:00"
    pg.reload()
    assert pg.locator("#nmarks").inner_text()=="(0)"
    return total


def check(doc, capture):
    errors, calls = [], []
    PICS.mkdir(exist_ok=True,parents=True)
    widths=[(1366,768),(768,1024),(390,844),(320,690)]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="chrome",headless=True)
        pg=b.new_page(offline=True,reduced_motion="reduce")
        pg.set_default_timeout(4500)
        pg.on("pageerror",lambda err:errors.append(str(err)))
        pg.on("console",lambda m:errors.append(m.text[:130]) if m.type=="error" else None)
        pg.on("request",lambda req:calls.append(req.url) if urlsplit(req.url).scheme in ("http","https") else None)
        pg.goto(doc.resolve().as_uri())
        for w,h in widths:
            pg.set_viewport_size(dict(width=w,height=h))
            for item in VIEWS:
                pg.locator(f'nav a[href="#{item}"]').click()
                expect(pg.locator("#"+item)).to_be_visible(timeout=3500)
                assert pg.locator(".view:visible").count()==1
                assert pg.evaluate("document.documentElement.scrollWidth")<=w,(w,item)
                if item=="story":
                    for case in ("041","003"):
                        pg.locator(f'button[data-case="{case}"]').click()
                        assert pg.locator("#photo").evaluate("async img=>{await img.decode();return img.naturalWidth>200}")
                        assert pg.locator("#photo").get_attribute("alt").startswith(case)
                        if case=="041" and w==1366 and capture:
                            pg.screenshot(path=str(PICS/"second.png"))
                if capture and w in (390,1366):
                    pg.screenshot(path=str(PICS/f"{item}{w}.png"),full_page=True)
        pg.set_viewport_size(dict(width=1366,height=768))
        pairs,n=study(pg,doc.parent)
        count=drill(pg)
        links=linked(pg,doc)
        b.close()
    assert not errors and not calls,(errors[:3],len(calls))
    return dict(sha256=sha256(doc.read_bytes()).hexdigest(),offline=True,browser="Chrome",viewports=widths,
                views=list(VIEWS),paired=pairs,november_groups=80,matched_case_cells=n,drills=count,links=links,
                citations="Viva page links matched for all questions",
                no_horizontal_overflow=True,case_views=["003","041"],external_requests=0,errors=0)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path",type=Path,default=OUT)
    opt=parser.parse_args()
    report=check(opt.path, opt.path==OUT)
    if opt.path==OUT:
        (ROOT/"reproduce/guide.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8",newline="\n")
    print(report)
