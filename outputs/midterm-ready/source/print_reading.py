"""Print the two A4 reading documents from their Markdown sources with local Chrome.

Requires Python-Markdown, Beautiful Soup, Playwright and PyMuPDF. No web access,
private study files, intermediate HTML or print-driver settings are required.
"""

from html import escape
from pathlib import Path
import re

from bs4 import BeautifulSoup
import markdown
from playwright.sync_api import sync_playwright
import pymupdf


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "毕设全面体检报告.md"
GUIDE = ROOT / "training" / "项目原理与代码学习手册.md"

# Each page starts at a stable heading or lead-in paragraph. No slicing by length.
BREAKS = {
    AUDIT: [
        ("接触网规范问答系统", "中期准备"),
        ("2　对照开题目标", "开题目标"),
        ("3　哪些研究结论", "检索和回答"),
        ("RQ2　指定年份", "版次与证据"),
        ("4　哪些因素", "结果的适用范围"),
        ("5　代码、参考资料", "实现与贡献"),
        ("6　从中期", "交付检查"),
    ],
    GUIDE: [
        ("从能运行到能讲清", "问题与场景"),
        ("2　用一张图", "系统结构"),
        ("3　文件怎样", "文档与索引"),
        ("4　同一个问题", "检索原理"),
        ("亲手重算 041", "计算与校准"),
        ("5　怎样决定", "版本与门控"),
        ("引文和量值", "校验与评分"),
        ("三个研究问题各对应", "实验与贡献"),
        ("8　三轮闭卷", "闭卷自测"),
        ("参考答案与检查点", "自测答案"),
    ],
}

# Tables are sized to the actual reading sequence, with space for long identifiers.
WIDTHS = {
    AUDIT: [(14, 31, 20, 35), (19, 41, 40), (25, 13, 13, 14, 18, 17),
            (39, 22, 24, 15), (14, 46, 40), (21, 32, 47)],
    GUIDE: [(23, 40, 37), (19, 36, 45), (26, 14, 14, 16, 16, 14),
            (31, 36, 33), (24, 34, 42), (16, 36, 48)],
}

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: 11pt/1.68 "Microsoft YaHei", sans-serif; color: #183042;
       print-color-adjust: exact; -webkit-print-color-adjust: exact; }
.sheet { height: 296.85mm; width: 210mm; position: relative; padding: 11mm 16mm 10mm;
         break-after: page; --accent:#006e69; --ink:#133951; --pale:#e9f4f3; }
.audit { --accent:#135a88; --pale:#ebf2f9; --ink:#13364e; }
.sheet:last-child { break-after: auto; }
header, footer { display: flex; align-items: center; justify-content: space-between;
                 color: #496074; line-height: 1.3; font-size: 9pt; }
header { height: 9mm; border-bottom: 1.5pt solid var(--ink); padding-bottom: 2mm; }
header b { font: bold 9pt Arial; color: var(--accent); letter-spacing: .5pt;
           border-right: 1pt solid #9eb5bc; margin-right: 8pt; padding-right: 8pt; }
header span:last-child { color: var(--accent); font-weight: bold; }
footer { position:absolute; left:16mm; right:16mm; bottom:9mm; height:8mm;
         border-top: .65pt solid #b4c7cf; padding-top: 3mm; }
footer b { font:bold 10pt Arial; color:var(--ink); }
main { position:absolute; left:16mm; right:16mm; top:26mm; bottom:22mm; }
article { display:flow-root; font-size:var(--size,11pt); }
article > :first-child { margin-top:0; }
article > :last-child { margin-bottom:0; }
h1,h2,h3 { margin:1.1em 0 .58em; line-height:1.36; color:var(--ink); font-weight:700; }
h1 { font-size:1.81em; margin-bottom:.54em; }
h2 { font-size:1.45em; letter-spacing:.01em; }
h3 { color:var(--accent); font-size:1.14em; }
article > h3:first-child { color:var(--ink); font-size:1.48em; }
h2 span { color:var(--accent); font-family:Arial; margin-right:.6em; font-size:.93em; }
.audit h1 + p { color:#496477; margin:-.38em 0 1.35em; font-size:.88em; }
p { margin:.65em 0; line-break:strict; orphans:2; widows:2; }
strong { color:var(--ink); }
blockquote { margin:1em 0; padding:.75em 1em; font-size:1.08em; font-weight:bold;
             background:var(--pale); color:var(--accent); border-left:3pt solid var(--accent); }
blockquote p { margin:0; }
ol,ul { margin:.55em 0; padding:0 0 0 1.9em; }
li { margin:.5em 0; padding-left:.22em; }
li::marker { color: var(--accent); font-weight:bold; }
table { border-collapse:collapse; width:100%; margin:1em 0; table-layout:fixed;
        font-size:.9em; line-height:1.53; font-variant-numeric:tabular-nums; }
th,td { text-align:left; vertical-align:top; overflow-wrap:anywhere;
        padding:.62em .72em; border-bottom:.5pt solid #c9d8df; }
th { background:var(--ink); color:white; vertical-align:middle; }
tbody tr:nth-child(even) { background:#f2f6f8; }
td:first-child { color:var(--accent); font-weight:bold; }
.numbers th,.numbers td { padding:.57em .35em; text-align:center !important; vertical-align:middle; }
.numbers td:first-child, .numbers th:first-child { text-align:left !important; padding-left:.6em; }
.numbers .focus { background:var(--pale); font-weight:bold; }
pre { background:var(--pale); margin:1em 0; padding:.72em 1em; line-height:1.62;
      border-left:2.5pt solid var(--accent); white-space:pre-wrap; overflow-wrap:anywhere; }
code { font: .95em/1.5 Consolas, "Microsoft YaHei", monospace;
       color:#124d66; overflow-wrap:anywhere; }
pre code { font-size: .96em; }
.flow { margin:1em 0 1.25em; background:#f2f7f7; padding:.52em 1.1em; }
.step { display:grid; grid-template-columns:5.6em 1fr; gap:1em; padding:.4em 0;
        font-size:.91em; border-bottom:.5pt solid #bed6d4; }
.step:last-child { border:0; }
.step b { color:var(--accent); }
.step em { font-style:normal; color:#536778; }
.questions li { padding-bottom:.75em; border-bottom:.5pt solid #ccd9df; margin:.28em 0; }
.solutions > p strong { color:var(--accent); font-size:1.08em; }
.solutions li { margin:.32em 0; }
.todo ol { list-style-type:decimal-leading-zero; padding-left:2.25em; }
.todo li { padding:.45em .15em .9em .6em; border-bottom:.5pt solid #c9d8df; }
.todo li:last-child { border:0; }
.todo li::marker { font-family:Arial; font-size:1.12em; }
"""

# Reflow the ASCII flow diagram into labelled rows so that arrow alignment is
# independent of font substitution. Preserve both the happy path and all stops.
FLOW = """
<div class="flow">
  <div class="step"><b>01　建库</b><div>PDF / DOCX → 带位置的文本 → 分块 → SQLite<br>
    <em>获准后向量化，按块存回。</em></div></div>
  <div class="step"><b>02　提问</b><div>当前问句和用户上文 → 确定对象、标准、年份<br>
    <em>指代或版次不清 → 请用户澄清。请求的年份未收录 → 告知缺版。</em></div></div>
  <div class="step"><b>03　排序</b><div>符合范围的文本块 → BM25 / Dense / Hybrid → 前五段</div></div>
  <div class="step"><b>04　筛选</b><div>证据门控 → 无保留段则停止</div></div>
  <div class="step"><b>05　生成</b><div>选择是否生成 → 仅查原文，或检查权限后调用 DeepSeek</div></div>
  <div class="step"><b>06　展示</b><div>检查引用、摘录和部分量值 → 展示或拦截，保留原文入口</div></div>
</div>"""

COMPARISONS = """
<h3>核对四个分母</h3>
<table class="numbers">
  <colgroup><col style="width:44%"><col style="width:18%"><col style="width:19%"><col style="width:19%"></colgroup>
  <thead><tr><th>观察对象</th><th>所切换的功能</th><th>关闭</th><th>开启</th></tr></thead>
  <tbody>
    <tr><td>冻结实验 · 发生错版的回答</td><td>版次检查</td><td>0/68</td><td>0/68</td></tr>
    <tr><td>补充检索 · 首位选对目标节选</td><td>版次检查</td><td>13/16</td><td>16/16</td></tr>
    <tr><td>冻结实验 · 不可答题保留的段落</td><td>证据门控</td><td>50/50</td><td>28/50</td></tr>
    <tr><td>冻结实验 · 含无支持陈述的回答</td><td>证据门控</td><td>1/80</td><td>1/80</td></tr>
  </tbody>
</table>"""


def page_html(path):
    doc = BeautifulSoup(markdown.markdown(path.read_text(encoding="utf-8"),
                        extensions=["tables", "fenced_code"]), "html.parser")
    for link in doc.find_all("a"):
        link.unwrap()  # No links to private local files survive in the PDF.
    for node in doc.find_all("hr"):
        node.decompose()
    tables = doc.find_all("table")
    for table, widths in zip(tables, WIDTHS[path], strict=True):
        assert len(table.select("thead th")) == len(widths) and sum(widths) == 100
        cols = doc.new_tag("colgroup")
        for size in widths:
            cols.append(doc.new_tag("col", style=f"width:{size}%"))
        table.insert(0, cols)
        if len(widths) >= 4 and "优先级" not in table.get_text():
            table["class"] = "numbers"
            for row in table.select("tbody tr"):
                if row.td.get_text().startswith(("B3", "493", "合计")):
                    row["class"] = "focus"
    blocks = doc.find_all(recursive=False)
    indices = []
    for prefix, _ in BREAKS[path]:
        i, = [i for i, node in enumerate(blocks) if node.get_text(strip=True).startswith(prefix)]
        indices.append(i)
    assert sorted(indices) == indices and indices[0] == 0
    for heading in doc.find_all("h2"):
        n, title = heading.get_text(strip=True).split("　", 1)
        heading.clear()
        label = doc.new_tag("span")
        label.string = n.zfill(2)
        heading.extend([label, title])
    pages = []
    name = path.stem
    kind = "audit" if path == AUDIT else "guide"
    for page_no, ((_, label), begin, end) in enumerate(
            zip(BREAKS[path], indices, indices[1:] + [len(blocks)], strict=True), 1):
        extra = {"闭卷自测":"questions", "自测答案":"solutions", "交付检查":"todo"}.get(label,"")
        body = "".join(FLOW if x.name == "pre" and x.get_text().startswith("建库") else str(x)
                       for x in blocks[begin:end])
        if label == "实验与贡献":
            body = "<h3>三项对照，各自能说明什么</h3>" + body
        if label == "版次与证据":
            body += COMPARISONS
        pages.append(f"""
        <section class="sheet {kind}">
        <header><span><b>OCS / QA</b>{escape(name)}</span><span>{escape(label)}</span></header>
        <main><article class="{extra}">{body}</article></main>
        <footer><span>黄俊凯　·　交大中期答辩　/　2026.12.17</span>
        <b>{page_no:02d}　/　{len(indices):02d}</b></footer></section>""")
    return f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{escape(name)}</title>' \
        f'<style>{CSS}</style><body>{"".join(pages)}</body></html>'


def render(page, path):
    page.set_content(page_html(path))
    page.evaluate("document.fonts.ready")
    layout = page.evaluate("""() => Array.from(document.querySelectorAll('main'), m => {
        const article = m.firstElementChild;
        let pt = 12.25;
        for (; pt >= 9.25; pt-=.125) {
            article.style.setProperty('--size',pt+'pt');
            if (article.offsetHeight <= m.clientHeight-3 && article.scrollWidth <= m.clientWidth+1) break;
        }
        return {pt, fill:Math.round(100*article.offsetHeight/m.clientHeight),
                text:article.innerText};
    })""")
    print(path.name, [(x["pt"],x["fill"]) for x in layout])
    if any(x["pt"] < 9.25 or x["fill"] > 100 for x in layout):
        raise RuntimeError("Reading page overflows. Adjust the semantic page boundaries.")
    data = page.pdf(print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        assert len(doc) == len(layout) == len(BREAKS[path])
        for idx, pdf_page in enumerate(doc):
            text = pdf_page.get_text()
            assert not pdf_page.get_links()
            assert not re.search(r"file:///|[A-Z]:[\\/]|�", text)
            # Chrome may emit table cells out of order. Check the Chinese text
            # as a multiset so no paragraph or table cell can silently disappear.
            from collections import Counter
            chinese = lambda value: Counter(re.findall(r"[\u4e00-\u9fff]", value))
            missing = chinese(layout[idx]["text"]) - chinese(text)
            if missing:
                raise RuntimeError(f"Page {idx+1} missing text: {missing}")
        doc.set_toc([[1, label, i] for i, (_,label) in enumerate(BREAKS[path],1)])
        doc.set_metadata({"title":path.stem, "subject":"接触网规范问答系统 · 交大中期答辩"})
        path.with_suffix(".pdf").write_bytes(doc.tobytes(garbage=4, deflate=True))


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.emulate_media(media="print")
        page.route("**/*", lambda route: route.abort())
        for source in (AUDIT, GUIDE):
            render(page, source)
        browser.close()
