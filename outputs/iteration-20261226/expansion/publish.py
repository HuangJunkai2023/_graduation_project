"""Assemble two print-ready documents and stand-alone SVGs from the verified public tables."""
from pathlib import Path
from html import escape
import csv
import json
import os
import subprocess
import sys

from verify_public import verify, table

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"report"
GFX=ROOT/"figures"
SUMMARY = ROOT/"tables/summary.json"
TITLE="Overhead contact system question answering"
BLUE="#08335b"
TEAL="#007368"
GOLD="#a24c1d"
SLATE="#526578"
INK="#162e42"


def svg(inner,w,h,title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}" style="font-family:Arial,sans-serif">'
            f'<title>{escape(title)}</title><rect width="{w}" height="{h}" fill="white"/>'+inner+'</svg>')


def label(x,y,text,size=14,weight=400,colour=INK,align="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}" '
            f'text-anchor="{align}" stroke="white" stroke-width="3" paint-order="stroke">{escape(str(text))}</text>')


def line(x1,y1,x2,y2,colour="#ced8de",width=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{width}"/>'


def chart(rows):
    body=""
    for tick in range(0,101,25):
        x=132+4.6*tick
        body+=line(x,27,x,203)+label(x,16,f"{tick}%",13,400,SLATE,"middle")
    for i,key in enumerate(("original","transfer")):
        y=48+i*97
        body+=label(0,y-9,"Original test" if i==0 else "New targets",15,700)
        for k,arm in enumerate(("D0","B3")):
            r=rows[key,arm]
            cy=y+k*33+13
            width=r["accuracy"]*460
            color=SLATE if not k else TEAL
            body+=label(0,cy+5,"D0   Direct" if not k else "B3   Full system",14,400,color)
            body+=f'<rect x="132" y="{cy-9}" width="{width}" height="18" fill="{color}"/>'
            body+=label(142+width,cy+5,f'{r["correct"]}/{r["answerable"]}   {r["accuracy"]*100:.2f}%',15,700,color)
    return svg(body,680,211,"Complete answers among answerable questions, provisional")


def intervals(pairs):
    body=""
    for n in (-25,0,25,50,75,100):
        x=171+(n+25)*2.75
        body+=line(x,22,x,182,SLATE if n==0 else "#d2dee3",1.5 if n==0 else 1)
        body+=label(x,15,n,12,400,SLATE,"middle")
    for i,arm in enumerate(["D0","B1","B2","A1","A2"]):
        y=40+32*i
        t=pairs["original",arm,"strict_complete"]
        lo,hi,mid=[t[k] for k in ("lo_pp","hi_pp","diff_pp")]
        a,b,c=[171+(z+25)*2.75 for z in (lo,hi,mid)]
        body+=label(0,y+5,["D0   Direct","B1   BM25","B2   Dense","A1   No edition check","A2   No gate"][i],14,400)
        body+=line(a,y,b,y,TEAL,3)+line(a,y-5,a,y+5,TEAL,2)+line(b,y-5,b,y+5,TEAL,2)
        body+=f'<circle cx="{c}" cy="{y}" r="4.8" fill="{BLUE}"/>'
        body+=label(674,y+5,f"{mid:+.1f}  [{lo:.1f}, {hi:.1f}]",14,700,BLUE,"end")
    return svg(body,680,190,"B3 minus comparator on 64 questions, percentage points with 95% paired intervals")


def repeat_chart(stability):
    body=""
    for v in (0,5,10,15,20):
        y=151-v*6.2
        body+=line(38,y,579,y)+label(27,y+5,str(v),13,400,SLATE,"end")
    for a, row in enumerate(stability):
        colour=SLATE if a==0 else TEAL
        xy=[(66+i*125,151-v*6.2) for i,v in enumerate(row["rounds"])]
        for x,y in zip(xy,xy[1:]):
            body+=line(*x,*y,colour,2.4)
        for i,(x,y) in enumerate(xy):
            body+=f'<circle cx="{x}" cy="{y}" r="4.4" fill="{colour}"/>'
            body+=label(x,y-10,row["rounds"][i],15,700,colour,"middle")
            if a==0:
                body+=label(x,176,f"Round {i+1}",13,400,SLATE,"middle")
        body+=label(592,xy[-1][1]+5,row["arm"],15,700,colour)
    return svg(body,680,185,"Complete responses to the same 20 questions in five rounds")


def html_table(head,rows):
    body="".join("<tr>"+"".join(f"<td>{x}</td>" for x in cells)+"</tr>" for cells in rows)
    return "<table><thead><tr>"+"".join(f"<th>{x}</th>" for x in head)+"</tr></thead><tbody>"+body+"</tbody></table>"


def page(no,n,section,headline,lead,body,lang="en"):
    tag="Junkai Huang   /   SWJTU-Leeds Joint School" if lang=="en" else "黄俊凯　/　西南交通大学利兹学院"
    warning="Supplementary evidence   /   Provisional assessment" if lang=="en" else "补充实验　/　软件辅助初评，待本人核对"
    return f"""<article><header><b>OCS &nbsp; / &nbsp; {section}</b><span>26 DEC 2026</span></header>
    <main><h1>{headline}</h1><p class="lead">{lead}</p>{body}</main>
    <footer><span>{tag}</span><span>{warning}</span><b>{no} / {n}</b></footer></article>"""


def document(title,lang,pages):
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{title}</title>
    <style>{(ROOT/"print.css").read_text(encoding="utf8")}</style><body>{''.join(pages)}</body></html>"""


def english(m,rows,pairs,charts):
    orig=rows["original","B3"]
    direct=rows["original","D0"]
    def ci(pop,form="strict_complete"):
        z=pairs[pop,"D0",form]
        return f'{z["diff_pp"]:+.1f} pp [{z["lo_pp"]:.1f}, {z["hi_pp"]:.1f}]'
    fields=[]
    for key,name in (("original","Original · 36 groups"),("transfer","New · 26 groups")):
        r=pairs[key,"D0","strict_complete"]
        fields.append([name,r["wins"],r["losses"],r["both"],r["neither"],ci(key)])
    split=html_table(["Question set","B3 only","D0 only","Both","Neither","Difference [95% interval]"],fields)
    pg1=page(1,4,"Flash comparison","Does access to standards improve answers?",
        f"With the same Flash model, the full system gave {orig['correct']-direct['correct']} more complete "
        "answers on 64 answerable questions. A second set of questions showed the same direction.",
        f"""<p>Junkai Huang · 2023115799 &nbsp; / &nbsp; Supervisor &nbsp; Prof. Deqing Huang</p>
        <h2>Complete answers to the same questions</h2>{charts[0]}
        <p class="note">D0 used model knowledge and user turns only. B3 used the approved index, hybrid retrieval,
        edition checks, evidence screening and citation checks. No citation was required of D0.</p>
        <h2>Which questions changed outcome?</h2>{split}
        <p>Counts show which system gave a complete answer. The difference is B3 minus D0 in percentage points.
        I resampled whole question groups 2,000 times with seed 3801, keeping both answers together.
        These intervals describe sampling variation conditional on the provisional grades.</p>
        <h2>How much does the marking rule matter?</h2>
        <p>Full credit required every specified fact, correct units and conditions, and no material unsupported additions.
        This can penalise a concise answer that addresses only the narrow question. Counting incomplete, partial and
        overextended replies for D0 alone raises its score to {direct['generous']}/64. The gap is still
        <strong>{ci('original','generous_D0_only')}</strong>. This deliberately generous check is exploratory.</p>
        <aside><b>Who checked the answers?</b> The same software assistant prepared the questions and made the initial
        judgments with condition labels hidden. Wording can still reveal the method. Independent human checks remain
        outstanding. These estimates apply to this collection and cannot establish performance on unseen standards.</aside>""")
    arm_names=["Direct","BM25","Dense","Hybrid","No edition check","No gate"]
    grid=[]
    for i,k in enumerate(["D0","B1","B2","B3","A1","A2"]):
        z=rows["original",k]
        grid.append([f"{k} &nbsp; {arm_names[i]}",str(int(z["exact_hits"])) if i else "n/a",z["displayed_a"],
                     z["correct"],z["held_a"],z["false_refusal"],
                     f"{z['supported']}/{z['claims']}" if i else "n/a"])
    table2=html_table(["System","Found","Shown","Complete","Held","Declined","Claims backed"],grid)
    pg2=page(2,4,"Retrieval and controls","BM25 found one more reference than hybrid",
        "BM25 located the reference for 62 of 64 answerable questions. Hybrid found 61 and dense retrieval found 49. "
        "The correct-answer totals followed the same order.",
        f"""<h2>Original answerable items, with 64 trials per system</h2>{table2}
        <p class="note">Found requires a top-five match on the document, page or paragraph and reference span. Shown
        includes partial answers. Held means validation blocked the draft. Claims backed counts supported claims among
        those shown. These counts use a different denominator from answer correctness.</p>
        <h2>Complete-answer difference from each comparison system</h2>{charts[1]}
        <p class="note">Points and 95% intervals show B3 minus the listed system, in percentage points. All five
        comparisons use the same 64 questions. Only the D0 comparison was the primary supplemental contrast.</p>
        <h2>What did each safeguard change?</h2>
        <p><b>Edition check.</b> On four missing-year requests, A1 retained the standard family but supplied another
        year on all four. B3 stopped all four locally. A1 still declined all four, so neither system showed a
        wrong-edition answer. This tests absent versions. Selection between two available editions remains untested.</p>
        <p><b>Evidence Gate.</b> B3 saved four model calls relative to A2. All 64 answerable pairs had the same
        generation inputs. The one-answer difference arose with identical prompts, so it cannot be credited to the gate.</p>
        <aside><b>Coverage matters.</b> B3 displayed 55 answers, of which 52 were complete. Only 48 of 64 were both
        complete and fully supported by their quoted evidence. Of the 16 other items, B3 declined 12 and requested
        clarification on four. D0 took the appropriate action on 12 of 16.</aside>""")
    probe=html_table(["Evidence supplied","Sets","Would pass gate","Model declined","Held","Complete"],
        [[name,r["n"],r["gate_pass"],r["decline"],r["held"],r["correct"] if k!="foil" else "n/a"]
         for k,name in (("gold","Target only"),("mixed","Target plus distractor"),("foil","Distractor only"))
         for r in [m["stress"][k]]])
    pg3=page(3,4,"Evidence and stability","A high match score can admit the wrong passage",
        "Seven of eight distractors would have passed the evidence threshold. Given just those distractors, "
        "Flash declined all eight questions.",
        f"""<h2>Eight fixed pairs, with each question asked three ways</h2>{probe}
        <p class="note">Each pair tested similar equipment, nearby clauses, similar numbers with different units or
        different conditions. Both-passage order alternated. We sent the assigned passages directly and computed
        the gate decisions separately. The eight declines came from the model.</p>
        <h2>A correct boundary can still trigger a hold</h2>
        <p>For probe d01 the draft preserved the inclusive lower limit for the wire-shifting device. Restating the
        boundary as an equality triggered a relation mismatch in both conditions with the target present. The system
        withheld both drafts. A hold is a loss of coverage even if the draft appears correct.</p>
        <p class="note">Probe d01 uses TB/T 2180-2018, file page 8, clauses 4.10.5 and 4.10.11.2.
        The two devices use different comparison operators. This is a document-reading exercise only.</p>
        <h2>Complete answers on the same 20 questions in five rounds</h2>{charts[2]}
        <p>Each round used identical inputs per system and temperature zero. The sample comprised eight clause,
        four term, four edition and four follow-up questions. B3 answered the same 18 completely each time.
        It withheld the same two each time. D0 changed from correct to incorrect or back on one item.</p>
        <aside><b>Consistency depends on what is compared.</b> Among pairs with two displayed responses, wording
        matched after normalisation in 120/180 B3 pairs and 42/171 D0 pairs. In pairs with a measured value,
        number and unit sets matched in 60/60 and 19/29 respectively. Pairs share responses and are dependent.</aside>""")
    rsrc=m["cost"]
    grid=[]
    for x in m["overview"][:6]:
        grid.append([x["arm"],x["calls"],f'{x["per100_yuan"]:.3f}',f'{x["per_complete_yuan"]:.4f}',
                     *[f'{x["total_ms_"+k]/1000:.2f}' for k in ("mean","median","p95")]])
    cost=html_table(["System","Chats","CNY/100","CNY/complete","Mean (s)","Median (s)","p95 (s)"],grid)
    pg4=page(4,4,"Cost and reproducibility","744 trials required 692 Flash calls",
        "The system could decline or ask for clarification locally. Across the five batches, 52 trials stopped "
        "before generation. The two providers returned 812 successful responses, including 120 embeddings.",
        f"""<h2>Resource use across the original 80 questions per system</h2>{cost}
        <p class="note">CNY/100 scales the observed chat cost. CNY/complete divides the full 80-question cost by
        complete answers among 64. Service times combine measured local work, the associated query embedding,
        generation and checks. They exclude queue time. Cached inputs and batch order affect cost comparisons.</p>
        <h2>What does the bill cover?</h2>
        <p>Flash processed {rsrc['in_tokens']:,} input tokens ({rsrc['cache_hit']:,} cached and
        {rsrc['cache_miss']:,} uncached) and {rsrc['out_tokens']:,} output tokens. Weekend rates imply
        <strong>CNY {rsrc['est_cny']:.4f}</strong> in total, or CNY {rsrc['cold']:.4f} without input cache hits.
        The observed account-level change was CNY 0.86, rounded to cents. This is an estimate pending provider billing.</p>
        <p>We requested 120 query embeddings ({rsrc['vector_tokens']:,} tokens) from BAAI/bge-m3, listed as free.
        All chat calls requested <b>deepseek-flash</b> in JSON mode without thinking, at temperature zero and a
        2,400-token cap. A provider alias cannot certify identical model weights across months.</p>
        <h2>How to check the numbers</h2>
        <p>The 744 slots comprise 160 direct and full-system attempts, 320 controls, 160 additional repetitions,
        80 new-question attempts and 24 evidence probes. The 40 new questions use fresh target facts in the same
        corpus. B3 completed 11/12 clause items, 5/8 paraphrases, 4/4 two-source questions and 8/8 final turns.
        It took the expected action on all eight other items.</p>
        <p>Identical displayed content and repeated claims were checked once per masked task, then mapped back
        to the original slots. The worksheet has 416 content and 284 claim records. The November study is separate.
        Run <b>verify_public.py</b> with NumPy to recompute the anonymous tables and intervals.</p>
        <p class="note">Run ocs-comparison-flash-01 · Registered design 32657af · Provisional labels e98e1c3<br>
        Rates checked 26 Dec 2026 · <a href="https://api-docs.deepseek.com/zh-cn/quick_start/pricing/">DeepSeek pricing</a>
        · <a href="https://www.siliconflow.cn/models/BAAI%2Fbge-m3">SiliconFlow BAAI/bge-m3</a></p>""")
    return document(TITLE+" | Supplemental results","en",[pg1,pg2,pg3,pg4])


def chinese():
    def qa(a,b):
        return "<h2>"+a+"</h2><p>"+b+"</p>"
    one=page(1,2,"中期答辩备答","直接问 Flash 和查完原文再回答，差多少？",
        "每道题都用同一个 Flash 回答两次。一次只给问题，一次让系统先查标准，再核对回答。",
        """<aside><b>英文备答 · 约 25 秒</b><br>On the same 64 answerable questions, Flash alone gave six complete
        answers. With access to the standards and our checks, it gave 52. The labels are provisional. With BM25 retrieval and the same checks, Flash gave 53. That leaves the benefit of hybrid retrieval open.</aside>"""+
        qa("为什么用了不到一元，也能跑这么多实验？","裸答只传问题和上文，检索组最多再传五个片段。744 个位置中有 52 个在本地结束，692 次真正调用 Flash。共约 110 万个 token，其中约 52.6 万个输入 token 命中缓存。按周末价估算 0.866 元，另外有 120 次向量请求。")+
        qa("6/64 会不会对裸答太苛刻？","两边都按冻结要点判完整，裸答不要求引用。简答有时会漏掉参考答案列出的附带条件。即使只给裸答放宽，把缺项、部分作答和多写了无依据内容的也算对，它是 27/64，完整系统仍为 52/64。这个敏感性分析不能代替人工评分。")+
        qa("能不能举个一听就懂的例子？","第 26 题问一个线夹系数何时取 1。裸答说正常安装即可，否则应大于 1。原件的判断条件其实是两种抗拉强度的比例。系统找到了 GB/T 32578-2016 第 5.3.6 条，保留了 95% 的边界和未达标时的比值规则。这只是查阅示例。")+
        qa("答对 52 题是否意味着 52 题都有完整引文？","不是。64 题里 55 题展示了内容，52 题符合完整答案标准，其中 48 题的所有主张也都获得了引文支持。第 20 题的监测参数答对了，但引用截在半句话，少了次数。能找到原文和引文能证明整句话，是两道不同的检查。")+
        qa("如果评委质疑出题和评分的客观性呢？","同一软件助手参与了出题和初评。隐藏配置能减少看到组名后的偏好，但措辞仍可能泄露来源，也不能消除同源偏差。我还需要逐条对照原件核查，并留下自己的判断记录。当前只能说初评，不能说已经独立验证。"),"zh-CN")
    two=page(2,2,"中期答辩备答","三项研究问题分别能说到哪一步？",
        "把“进入提示词”“模型写出草稿”和“最终显示给用户”分开。它们发生在不同环节，不能互相替代。",
        qa("RQ1　混合检索是不是最好？","原题中，前五段找到参考证据的题数是 BM25 62、Dense 49、Hybrid 61，分母都是 64。混合比 Dense 多找到 12 题，却比 BM25 少一题。这里的技术查询和标准号给了关键词方法很强的线索。不能把完整系统与裸答的差距归给混合检索。")+
        qa("RQ2　两个版本凑不齐，如何证明版本检查有用？","我只检验了本地没有请求年份时的行为。四题中，关闭检查后其他年份材料四次进入提示词，开启时是零次。最后关闭组也全部拒答，因此无法证明最终错版回答率下降，更不能推到两个版本同时可用的情况。")+
        qa("RQ3　Evidence Gate 到底拦住了什么？","与关闭门控相比，完整系统省了四次生成。64 道可答题的两组输入完全一样，正确题数相差一题不能归因给门控。另做八组固定片段，只有干扰材料时，七组仍会通过门槛，但模型八组都拒答了。相关性分数不能证明证据足够。")+
        qa("有正确答案却被拦下的例子吗？","有。导线拨线装置和抬拨线装置的条款都出现 600 mm，但等号是否包含不同。d01 的草稿保留了“不应小于”，又用“下限为”复述，被量值规则判为不一致。正确做法是记为暂缓展示，检查规则的代价，不能把它计作正确拒答。")+
        qa("五轮重复和 40 道新题说明什么？","20 道原题重复五轮，完整系统始终答对同样的 18 题，另两题始终被挡住。32 道可答新题中完整系统答对 28，裸答答对 3。完整系统在八道口语改写题里只答对五题，这提示检索对措辞仍敏感。新题沿用同一批文档，外部泛化仍待检验。")+
        qa("结论应如何收住？","拿到正确版本的原文，回答更有依据，也更方便复核。今天能展示的是系统在这批题上的收益、失败和适用范围。系统用于文档学习和查询，工程决策要由有资质的人按正式文件核定。"),"zh-CN")
    return document("Flash 补充实验答辩备答","zh-CN",[one,two])


def export():
    verify()
    m=json.loads(SUMMARY.read_text(encoding="utf8"))
    rows={(r["population"],r["arm"]):r for r in m["overview"]}
    pairs={(p["population"],p["reference"],p["endpoint"]):p for p in m["paired"]}
    charts=[chart(rows), intervals(pairs),repeat_chart(m["stability"])]
    GFX.mkdir(exist_ok=True)
    for f,c in zip(("answer_rates","paired_intervals","five_rounds"),charts):
        (GFX/(f+".svg")).write_text(c+"\n",encoding="utf8",newline="\n")
    REPORT.mkdir(exist_ok=True)
    for f,body in [("Flash_Supplement_EN",english(m,rows,pairs,charts)),("Flash_Defense_CN",chinese())]:
        (REPORT/(f+".html")).write_text(body+"\n",encoding="utf8",newline="\n")
    py = os.environ.get("RENDER_PYTHON",str(Path.home()/"anaconda3/python.exe"))
    subprocess.run([py,"-B","-X","utf8",str(ROOT/"render.py")],check=True)

if __name__=="__main__":
    export()
