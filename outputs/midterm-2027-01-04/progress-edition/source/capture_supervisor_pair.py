"""Capture the local Streamlit archive without sending a new model request."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import sys

G = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(G.parent/'source'))
import demo_check as sandbox
from playwright.sync_api import expect


def capture(page):
    page.set_viewport_size(dict(width=1400, height=1600))
    page.get_by_role("tab", name="Flash 同题对照").click()
    tab = page.get_by_role("tabpanel", name="Flash 同题对照")
    expect(tab.get_by_role("combobox", name="对照题号")).to_be_visible(timeout=15000)
    tab.get_by_role("button", name="查看两份回答", exact=True).click()
    cards = tab.locator(".answer").filter(has_text="直接提问 D0").or_(tab.locator(".answer").filter(has_text="完整系统 B3"))
    expect(cards).to_have_count(2, timeout=15000)
    expect(tab.locator(".ask").first).to_contain_text("紧固力矩试验")
    expect(cards.first).to_contain_text("D0")
    expect(cards.last).to_contain_text("B3")
    page.mouse.move(6, 6)
    page.wait_for_timeout(750)
    boxes = [card.bounding_box() for card in cards.all()]
    x = math.floor(min(b["x"] for b in boxes))
    y = math.floor(min(b["y"] for b in boxes))
    w = math.ceil(max(b["x"] + b["width"] for b in boxes)) - x
    h = math.ceil(max(b["y"] + b["height"] for b in boxes)) - y
    target = G/'source'/'flash_pair_003.png'
    page.screenshot(path=target, clip=dict(x=x,y=y,width=w,height=h), scale="device")
    return sha256(target.read_bytes()).hexdigest()


if __name__ == "__main__":
    sandbox.exercise = capture
    before = sha256(sandbox.DB.read_bytes()).hexdigest()
    with TemporaryDirectory(dir=sandbox.WORK) as folder:
        print(sandbox.run(Path(folder)))
    assert before == sha256(sandbox.DB.read_bytes()).hexdigest()
