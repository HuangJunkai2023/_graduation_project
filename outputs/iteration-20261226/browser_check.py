"""Exercise the app on an offline test server using a disposable copy and no provider keys."""
from pathlib import Path
import sys
import json
from tempfile import TemporaryDirectory
from playwright.sync_api import expect
from design import ROOT, HERE, PRIVATE
sys.path.insert(0,str(ROOT/"outputs/midterm-2027-01-04/source"))
import demo_check as helper


def main():
    captures = PRIVATE.parent/"validation"
    captures.mkdir(exist_ok=True, parents=True)
    (captures/"show").mkdir(exist_ok=True)
    helper.OUT = captures
    exercise = helper.exercise

    def more(page):
        result = exercise(page)
        page.get_by_role("tab",name="对照案例").click()
        tab = page.get_by_role("tabpanel",name="对照案例")
        for pair, name, label, reason in [
            ("G4","长度与质量","展示前暂缓","质量"),
            ("G1","两种拨线装置","展示前暂缓","另一装置"),
            ("G2","相邻条款","模型判断依据不足","当前原文不足"),
            ("G3","试验条件","模型判断依据不足","当前原文不足")]:
            tab.get_by_text(name,exact=True).click()
            tab.get_by_role("button",name="读取对照",exact=True).click()
            expect(tab.locator(".answer .lbl").first).to_have_text("带引文的回答")
            expect(tab.locator(".answer .lbl").last).to_contain_text(label)
            expect(tab.locator(".answer .body").last).to_contain_text(reason)
            expect(tab.get_by_text("门控通过",exact=False)).to_have_count(2)
            tab.screenshot(path=captures/"show"/f"{pair}.png")
            result["checks"].append(dict(key=pair,status=label,live=False))
        return result

    helper.exercise = more
    before = helper.hashlib.sha256(helper.DB.read_bytes()).digest()
    with TemporaryDirectory(dir=captures, prefix="browser-") as folder:
        data = helper.run(Path(folder))
    assert helper.hashlib.sha256(helper.DB.read_bytes()).digest() == before
    data.update(passed=True,browser="Chrome",local_only=True,live_calls=0,database_unchanged=True,server_stopped=True)
    print("Passed offline checks",len(data["checks"]))
    (HERE/"checks/browser.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
