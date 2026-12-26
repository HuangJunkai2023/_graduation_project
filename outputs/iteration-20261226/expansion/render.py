"""Print the same HTML offline. Save local page previews and check physical page geometry."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import pymupdf
from pypdf import PdfReader
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
FILES = {"Flash_Supplement_EN":(4,"Evidence Gate"),"Flash_Defense_CN":(2,"完整系统")}
WORK=ROOT.parents[2]/"project/qa_system/runtime/comparison-v1"
PIX=WORK/"previews"


def preview(pdf, out, pages, width=880):
    poppler=shutil.which("pdftoppm") or next((WORK/"tools").rglob("pdftoppm.exe"),None)
    if poppler:
        cmd=[str(poppler),"-png","-scale-to-x",str(width),"-scale-to-y","-1",str(pdf),str(out)]
        subprocess.run(cmd,check=True,capture_output=True)
        return "Poppler"
    for i,p in enumerate(pages,1):
        scale=width/p.rect.width
        p.get_pixmap(matrix=pymupdf.Matrix(scale,scale)).save(str(out)+f"-{i}.png")
    return "PyMuPDF"


def render():
    PIX.mkdir(parents=True,exist_ok=True)
    report={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.environ.get("CHROME_CHANNEL","chrome"),headless=True,
                                   args=["--disable-background-networking","--disable-extensions"])
        try:
            page=browser.new_page(offline=True)
            page.emulate_media(media="print")
            for name,(count,anchor) in FILES.items():
                source=ROOT/"report"/(name+".html")
                pdf=source.with_suffix(".pdf")
                page.goto(source.as_uri())
                page.evaluate("document.fonts.ready")
                sizes=page.locator("article").evaluate_all("""arr=>arr.map(a=>{
                    const b=a.getBoundingClientRect(), main=a.querySelector('main').getBoundingClientRect();
                    const foot=a.querySelector('footer').getBoundingClientRect();
                    return {tail:Math.round(b.bottom-foot.bottom),gap:Math.round(foot.top-main.bottom),
                      excess:a.scrollWidth-a.clientWidth}
                })""")
                print(name,sizes)
                page.pdf(path=str(pdf),format="A4",print_background=True,prefer_css_page_size=True,
                         tagged=True,outline=True)
                with pymupdf.open(pdf) as doc:
                    text="".join(p.get_text() for p in doc)
                    tool=preview(pdf,PIX/name,doc)
                    if not (len(doc)==count==len(PdfReader(pdf).pages) and anchor in text and "\ufffd" not in text):
                        raise ValueError(f"Unexpected PDF pages/glyphs for {name}, count = {len(doc)}")
                    if not all(v["tail"]>=28 and v["gap"]>=6 and v["excess"]<=1 for v in sizes):
                        raise ValueError("Check footer clearance and wrapping")
                    report[name]=dict(pages=count,rendered=tool,clearance=sizes)
        finally:
            browser.close()
    (ROOT/"report/layout.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8",newline="\n")

if __name__=="__main__":
    render()
