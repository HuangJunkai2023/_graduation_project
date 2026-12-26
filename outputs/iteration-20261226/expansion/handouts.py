"""Printable bilingual examiner answers and speaker notes from the reviewed Flash decks."""
from pathlib import Path
from html import escape
from hashlib import sha256
import os
import re
import json

HERE = Path(__file__).resolve().parent
DEST = HERE / "defense"
ORIGINAL = HERE.parent / "viva/OCS_Viva_QA_CN_EN.md"
WORK = HERE.parents[2] / "project/qa_system/runtime/iteration-20261226/flash-handouts"

MORE = [
("为什么同一个 Flash 的差距这么大？", "Why are the two Flash results so different?",
 "The direct system saw the question and earlier user turns. It could decline without citing a document. The complete system also selected an edition, retrieved passages, requested evidence and checked the draft. The difference estimates the combined change. A separate experiment with a fixed prompt and controlled passages would be needed to isolate retrieval.",
 "左边只有问题和上文，右边还查年版、找原文、要求引文、检查草稿。能说的是两套完整做法有差异。单独测检索贡献还要固定提示和其他检查。", "16"),
("55、52、48 到底分别数什么？", "How do 55, 52 and 48 fit together?",
 "Of 64 answerable questions, 55 produced visible answers. Three missed required content. That leaves 52 complete answers. Four of those lacked support for at least one claim, leaving 48 that passed both tests. The other nine were withheld before display. Each number refers to questions.",
 "用 64 做分母。9 份草稿没展示，展示的 55 份里有 3 份没答全。剩下 52 份里又有 4 份至少一句缺少引文支持，所以两关都过的是 48 道。", "16"),
("能现场举一个系统确实帮上忙的例子吗？", "Can you demonstrate a useful answer?",
 "In case 003 both answers mention slow loading. The direct answer adds a holding time absent from the definition. The system links the loading method and the inspection criteria to separate phrases on file page six. I can open the original and check both. The definition alone cannot settle requirements elsewhere.",
 "点开同题对照 003。两边都说缓慢施力，直接回答还加了保持时间。翻到文件第 6 页看定义，系统把施力方法和检查项目分别引出。只说这段定义没有规定保持时间，不推断整份标准。", "16"),
("744、692、400 三个数如何对应？", "Why report 744 slots, 692 generations and 400 earlier attempts?",
 "November had 80 questions and five configurations. December added 480 first slots on the same questions, 160 additional repeats, 80 slots on new questions and 24 evidence probes. Local decisions stopped 52 before generation. That left 692 Flash requests. The 120 vector requests are counted separately.",
 "十一月主实验 80 乘 5。十二月新增 480 加 160 加 80 加 24，共 744 个位置。52 次本地停止，剩下 692 次才问 Flash。120 次向量请求单列。重复运行不增加独立题量。", "16、28–30"),
("Evidence Gate 到底查什么？", "What does the Evidence Gate actually check?",
 "It screens for relevance. A passage survives with at least 20 percent coverage of distinct filtered query terms or raw cosine similarity of at least 0.50. Either signal can come from an irrelevant neighbour. After retrieval, I still need to compare the target device, quantity, unit and condition with the source.",
 "它先筛可能相关的段落。去掉标准号和停用词后看词项覆盖率，达到 0.20，或者原始余弦达到 0.50，就能通过。只碰到关键词也可能过关，最后还得逐项核对对象、数值、单位和条件。", "7、22、29"),
("做了这么多实验，费用怎么才一元左右？", "How can hundreds of model calls cost so little?",
 "Billing depends on tokens and cache use. This batch had 525,678 cached input tokens, 476,876 uncached input tokens and 94,676 output tokens. At the recorded weekend rates the Flash estimate is 0.866 yuan. It excludes embeddings and other runs. Request receipts and model names establish what ran.",
 "看回执、模型名和 token。缓存命中约 52.6 万，未命中约 47.7 万，输出约 9.5 万。按当时周末单价，这批生成估算 0.866 元。向量和历史批次另计，不能靠余额大小论证质量。", "26、30"),
("十一月 57 道，十二月 52 道，是改差了吗？", "Did the revision lose five correct answers?",
 "The two numbers come from different runs. The display rules changed, the provider may vary and the earlier study did not retain every rejected draft. To test the rule alone I would apply both versions to exactly the same saved draft, then check releases and holds against the original.",
 "两轮题目相同，但展示检查不同，服务返回也会变。原实验还没有留全失败草稿。想单独评规则，就让同一份草稿过新旧两套检查，再翻原件判定放行和误拦。", "16、18"),
("新增题是否能证明系统能处理陌生标准？", "Are the new questions an external validation?",
 "No. The 32 new answerable items draw on eight indexed documents that supplied no answerable target in the original splits. The direct system scored 3/32 and the complete system 28/32. New facts widen the comparison, but the library and question author are shared. Eight additional non-answerable cases have a separate denominator.",
 "新增题换到原开发集和测试集都没有可答目标的八份文档。32 道可答题里，直接回答 3 道答全，系统 28 道。还有 8 道不可答题另算。库和出题来源没变，不能声称外部验证。", "16、30"),
("如果你给系统打分过于宽松呢？", "How sensitive is the result to the scoring rule?",
 "I tried a deliberately uneven rule. The direct system gets credit for some partial or overextended answers, while the complete system needs every claim supported. This gives 27 versus 48 out of 64. Omitting one document’s questions at a time left a strict difference of 69.8 to 78.3 percentage points. Neither check measures human disagreement.",
 "放宽对直接回答的判定，同时给系统加上逐条引文支持要求，变成 27 对 48。每次去掉一份原文对应的题，原口径差值在 69.8 到 78.3 个百分点之间。两项都是事后敏感性分析，不能替代人的判断。", "16、30"),
("重复五次有什么用？", "What did the five rounds tell you?",
 "The first round and four repeats cover the same twenty questions. The complete system consistently answered eighteen fully and withheld the same two. Direct scores were two, three, three, three and two. This describes run-to-run variation on these inputs. The effective question count stays at twenty.",
 "20 道题的首轮加四轮重复。系统始终答全同样的 18 道，暂缓同样的 2 道。直接回答依次答全 2、3、3、3、2 道。用于观察波动，样本仍是 20 道。", "30"),
("只给干扰段落，模型也会答吗？", "What happened when only a distractor was supplied?",
 "The probe sent assigned passages directly to Flash. Seven of eight distractors would have passed the gate, yet Flash declined all eight. With a target alone or mixed with a distractor, seven answers in each set were complete. The same boundary case was withheld twice. The gate, model and display rule need separate checks.",
 "干扰测试把指定段落直接送进模型，再单独算门控。八段里有七段本会通过，模型却八次都拒答。只给目标或混入干扰，各答全七道，同一道边界题两次都被暂缓。三个环节要分开分析。", "29")
]

PAGES = ["4–7", "7、16", "7、15、18", "9", "5", "5、7", "9", "9", "8、12、16",
         "22", "8、14", "24", "11、30", "11、22", "12", "12", "13", "13", "14、25",
         "14、28", "21、23", "18", "26", "19、26", "19"]


def questions():
    old = ORIGINAL.read_text(encoding="utf-8-sig")
    rows = []
    for i, part in enumerate(old.split("### ")[1:], 1):
        title, english, reply, chinese = part.split("\n\n")[:4]
        assert int(title[:2]) == i
        title = title[3:].partition(" · ")[0]
        if i==2:
            reply = "A reader needs a checkable edition and location. The December direct comparison gave six complete answers versus fifty-two with the full system on 64 answerable questions. The scores are provisional. Updating an index is practical when documents change. I have no fine-tuning baseline."
            chinese = "读者要核对年版和出处。十二月同题初评中，直接问 Flash 答全 6 道，完整系统 52 道。标准变动时可以更新索引。这里没有与微调作性能对照。"
        if i==7:
            reply = reply.replace("The separate student review checks sources and claims, and it cannot establish inter-rater agreement.", "Student verification is pending. Even a complete check by one student cannot establish inter-rater agreement.")
        if i==9:
            reply = "The twenty development questions and eighty test questions allow a controlled comparison within this collection. All 64 answerable test items have a known scope, and 39 come from two files. A later set reached eight other indexed documents. That broadens coverage, but we still need independently written questions and a different library."
            chinese = "足以在当前资料库做受控比较。主测 64 道可答题都有范围，其中 39 道集中于两份文件。新题拓展到另八份已入库文件，仍然需要其他人出题和不同的资料库。"
        if i==10:
            reply = "Only development questions selected the settings. All three weights tied on Recall@5 and MRR@5. The declared tie rule selected 0.50. Twelve threshold pairs were assessed using 152 passage labels. I froze the main test first. Diagnostics designed after seeing failures remain separate."
            chinese = "三个权重在开发集的 Recall@5 和 MRR@5 并列，按预定规则取 0.50。152 个段落标签用于比较 12 组门槛。主实验先冻结，观察失败后增加的诊断单列。"
        if i==12:
            english = "**Why retain all nine failed attempts?**"
            reply = reply.replace("That would estimate a different service policy.", "Replacing them with retries would change the service policy being measured.")
        if i==15:
            title = "48 条改写查询里 Hybrid 和 Dense 谁更好？"
        if i==16:
            title = "把 12 个事实改写成 48 种问法会改变主结论吗？"
        if i==19:
            chinese = "主实验删掉 22 段次，省了 4 次生成。另做的四对固定段落例子全部过门控。后续两次是模型拒答，两份草稿是展示检查暂缓。"
        if i==20:
            title = "十一月 A2 多答全一道，能归因于关门控吗？"
        rows.append((title, english.strip("*"), reply, chinese.replace("；","。"), PAGES[i-1]))
    assert len(rows)==25 and len(MORE)==11
    return rows+MORE


def scripts(kind):
    source = DEST/f"OCS_{kind}_Flash_CN_EN.md"
    result = []
    for i,raw in enumerate(re.split(r"^## ", source.read_text(encoding="utf8"), flags=re.M)[1:],1):
        head, en, cn, *remaining = raw.strip().split("\n\n")
        pos, name, time = head.split("　",2)
        assert int(pos)==i
        result.append(dict(n=i, title=name, timing=time, en=en, cn=cn, extra=remaining))
    assert len(result)==(17 if kind=="Midterm" else 30)
    return result

TOPICS = ["系统和贡献","实际操作","评价可信度","受控实验","检索和不确定性","版本检查","证据与门控","演示和风险","完整系统的收益","看懂同题对照","成本和适用范围","反例与稳健性"]
STEM = "OCS_Viva_Flash_QA_CN_EN"

def markdown(rows):
    out=["# Viva · 36 道双语答辩题", "",
        "页码对应 [Flash 版 Viva](OCS_Viva_Flash_EN.pdf)。先说结论，再给一个分母，最后讲清限制。可用第 26–36 题单独练习十二月补充实验。语义正确性均为初评。说到本人工作或复核进度时，请按真实记录作答。",""]
    for j,(zh,en,answer,cn,pages) in enumerate(rows):
        if j%3==0:
            out += ["## "+TOPICS[j//3],""]
        out += [f"### {j+1:02d}　{zh} · 第 {pages} 页","",f"**{en}**","",answer,"",cn,""]
    out += ["## 限时练习","", "先用英语给 15 秒结论。再用 3–5 分钟回答每组追问，最后用屏幕或原文核实一项。","",
            "| 轮次 | 题号 | 追问 |","|---|---|---|",
            "| 实际操作 | 01、05、06、23、28 | 离线展示 003，指出第 6 页上支持两个事实的短句。 |",
            "| 评分可信度 | 07、08、10、12、13 | 画出 400 次与 296 条的映射，说明什么情况下不能共用判定。 |",
            "| 研究问题 | 14、16、17、19、22 | 用 050 和长度质量题解释三种检查各自会漏掉什么。 |",
            "| Flash 质询 | 26、27、29、32、34 | 解释一次系统对照的差值和一次事后敏感性分析。 |","",
            "[补充实验](../report/Flash_Supplement_EN.pdf) · [中文速查](../report/Flash_Defense_CN.pdf) · [英文论文](../completion/OCS_Final_Report_Flash_EN.pdf)"]
    (DEST/(STEM+".md")).write_text("\n".join(out)+"\n",encoding="utf8",newline="\n")

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font:11pt/1.43 Calibri,'Microsoft YaHei',sans-serif;color:#152e43}
article{width:210mm;height:296.7mm;padding:13mm 15mm 12mm;position:relative;break-after:page}
article:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:baseline;color:#244966}
header{border-bottom:2px solid #164e6b;padding-bottom:2.1mm;margin-bottom:3mm}
header b{font:bold 12.5pt Calibri,'Microsoft YaHei'}
header span,footer{font:10pt Calibri,'Microsoft YaHei'}
footer{position:absolute;left:15mm;right:15mm;bottom:11mm;border-top:1px solid #a8bbc9;padding-top:2.8mm}
section{padding:4.3mm 0 2.5mm;border-bottom:1px solid #c3d1da;break-inside:avoid}
section:last-child{border:0}
.top{display:flex;align-items:center;gap:11px}
.num{font:700 17pt Calibri;color:#007169;flex-shrink:0}
h2{font-weight:bold;font-size:14.7pt;line-height:1.2;margin:0;flex-grow:1;color:#153c5b}
.ref{font:700 11pt Calibri,'Microsoft YaHei';color:#00665f;flex-shrink:0}
p{margin:2.2mm 0 0}
.ask{font:bold 12.5pt/1.25 Calibri;color:#0a655e}
.en{font:12.8pt/1.26 Calibri}
.cn{font:10.45pt/1.48 'Microsoft YaHei';color:#263e50}
.extra{font:9.35pt/1.42 Calibri,'Microsoft YaHei';color:#4c6273}
figure{margin:0}
.talk .info{display:grid;grid-template-columns:1fr 56mm;gap:5mm;align-items:center}
img{width:100%;display:block;border:1px solid #c5d5df}
.talk section{padding:5mm 0 5.3mm}
.midterm section{padding:3.5mm 0 3.8mm}
.midterm .info{grid-template-columns:1fr 50mm}
.midterm .extra{margin-top:1.65mm;line-height:1.3}
.qa .cn{font-size:11pt}
.qa .ask{font-size:13pt;color:#096761}
.talk .en{font:13.1pt/1.28 Calibri;margin-top:3.4mm}
.talk .cn{font-size:11pt;line-height:1.54}
.qa section{padding:5.1mm 0 4mm}
.qa .en{font-size:14.3pt;line-height:1.32}
.qa h2{font:700 12.4pt/1.34 'Microsoft YaHei'}
"""
def sheets(title, label, pages):
    parts=['<!DOCTYPE html><html lang="zh-CN"><meta charset="UTF-8"><style>'+CSS+'</style>']
    for i, (sub, html) in enumerate(pages,1):
        parts.append(f'<article class="{label}"><header><b>{title}</b><span>{sub}</span></header>'
                     f'<main>{html}</main><footer><span>ELEC3801　 /　 Junkai Huang　 /　 语义评分待本人核验</span>'
                     f'<span>{i:02d}　/　{len(pages):02d}</span></footer></article>')
    return "".join(parts)+"</html>"

def qa_cards(rows):
    cards=[]
    for i,(zh,en,reply,cn,ref) in enumerate(rows,1):
        cards.append(f'<section><div class="top"><span class="num">{i:02d}</span><h2>{escape(zh)}</h2>'
                     f'<span class="ref">Viva　{ref}</span></div><p class="ask">{escape(en)}</p>'
                     f'<p class="en">{escape(reply)}</p><p class="cn">{escape(cn)}</p></section>')
    return sheets("Viva　 /　 中英对照答辩问答", "qa", [(TOPICS[k//3],"".join(cards[k:k+3])) for k in range(0,len(cards),3)])

def talks(kind, data):
    from base64 import b64encode
    import pymupdf
    cards=[]
    title, info=("交大中期答辩","英文主讲 4:35　 /　 第 8 页结束") if kind=="Midterm" else ("Leeds Viva","英文主讲 8:00　 /　 第 20 页结束")
    with pymupdf.open(DEST/f"OCS_{kind}_Flash_EN.pdf") as doc:
        assert len(doc)==len(data)
        for page,row in zip(doc,data):
            n=row["n"]
            thumb=b64encode(page.get_pixmap(matrix=pymupdf.Matrix(.67,.67)).tobytes("png")).decode("ascii")
            extra="".join(f'<p class="extra">{escape(line)}</p>' for line in row["extra"])
            cards.append(f'<section><div class="info"><div><div class="top"><span class="num">{n:02d}</span>'
                         f'<span class="ref">{row["timing"]}</span></div><h2>{escape(row["title"])}</h2></div>'
                         f'<figure><img alt="第 {n} 页" src="data:image/png;base64,{thumb}"></figure></div>'
                         f'<p class="en">{escape(row["en"])}</p><p class="cn">{escape(row["cn"])}</p>{extra}</section>')
    return sheets(title+"　 /　 双语讲稿","talk "+kind.lower(),[(info,"".join(cards[k:k+2])) for k in range(0,len(cards),2)])

def run():
    import pymupdf
    from playwright.sync_api import sync_playwright
    from PIL import Image
    WORK.mkdir(exist_ok=True,parents=True)
    qs=questions()
    markdown(qs)
    queue=[(STEM,qa_cards(qs),12,qs)]
    for kind,total in [("Midterm",9),("Viva",15)]:
        data=scripts(kind)
        queue.append((f"OCS_{kind}_Flash_CN_EN",talks(kind,data),total,data))
    meta={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True,args=["--disable-background-networking"])
        try:
            p=browser.new_page(offline=True)
            p.emulate_media(media="print")
            for title,html,total,data in queue:
                html_path=WORK/(title+".html")
                html_path.write_text(html,encoding="utf8")
                target=WORK/(title+".pdf")
                p.goto(html_path.as_uri())
                p.evaluate("document.fonts.ready")
                dims=p.locator("article").evaluate_all("""els=>els.map(el=>{
                    const foot=el.querySelector("footer").getBoundingClientRect()
                    const main=el.querySelector("main").getBoundingClientRect()
                    const spread=el.getBoundingClientRect()
                    return [Math.floor(foot.top-main.bottom),el.scrollWidth-el.clientWidth,Math.floor(spread.bottom-foot.bottom)]
                })""")
                print(title,[dim[0] for dim in dims],flush=True)
                p.pdf(path=str(target),format="A4",prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
                board=Image.new("RGB",(4*302,425*((total+3)//4)),"#bec9d1")
                with pymupdf.open(target) as doc:
                    assert len(doc)==total, len(doc)
                    for k,pg in enumerate(doc):
                        pm=pg.get_pixmap(matrix=pymupdf.Matrix(1.25,1.25))
                        pm.save(WORK/f"{title}-{k+1}.png")
                        img=Image.frombytes("RGB",(pm.width,pm.height),pm.samples)
                        img.thumbnail((299,422),Image.Resampling.LANCZOS)
                        board.paste(img,((k%4)*302+1,(k//4)*425+1))
                        content=pg.get_text()
                        assert "\ufffd" not in content
                        flat=lambda v: re.sub(r"\s+","",v).replace("\u00ad","").replace("ﬁ","fi")
                        per=3 if title==STEM else 2
                        for row in data[k*per:(k+1)*per]:
                            fields=row[:4] if title==STEM else (row["en"],row["cn"])
                            assert all(flat(line) in flat(content) for line in fields),(title,k,[flat(x)[:30] for x in fields if flat(x) not in flat(content)])
                board.save(WORK/(title+"-overview.png"))
                meta[title]=dict(pages=total,items=len(data),min_gap_px=min(d[0] for d in dims),
                                max_overflow_px=max(d[1] for d in dims),bottom_margin_px=min(d[2] for d in dims),
                                source=sha256((DEST/(title+".md")).read_bytes()).hexdigest(),
                                output=sha256(target.read_bytes()).hexdigest(),all_bilingual_text_checked=True)
        finally:
            browser.close()
    assert all(v["min_gap_px"]>=12 and v["max_overflow_px"]==0 and v["bottom_margin_px"]>=30 for v in meta.values())
    for key in meta:
        (DEST/(key+".pdf")).write_bytes((WORK/(key+".pdf")).read_bytes())
    (DEST/"handout_checks.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf8",newline="\n")

if __name__=="__main__":
    run()
