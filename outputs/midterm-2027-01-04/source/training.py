from current_deck import O, plan, tm, parse, json
rows=parse()
(O/'source/talk.txt').write_text(''.join('|'.join(map(str,r))+'\n' for r in rows),encoding='utf8',newline='\n')
words=sum(len(row[2].split()) for row in rows[:8])
from html import escape
from panel_rehearsal import panel_handout
from panel_copy import spoken_parts
from playwright.sync_api import sync_playwright
import pymupdf as fitz
T=O/'training'
def get(f):return (O/'source'/f).read_text(encoding='utf8').strip()
qa=[v.split('|') for v in get('qa.txt').splitlines()]
assert len(qa)==30 and all(len(item)==6 for item in qa)
panel=[v.split('|') for v in get('panel_questions.txt').splitlines()]
learn=get('learn.txt').split('\n---\n')
def write(name,text):(T/name).write_text(text.strip()+'\n',encoding='utf8')
def clock(n):return tm(sum(plan[:n-1]))+'–'+tm(sum(plan[:n]))
def frame(title,subtitle,content,idx):
    return f'<section><header><b>SWJTU–LEEDS　 /　 OCS</b><span>{subtitle}</span></header><h1>{title}</h1>{content}<footer>黄俊凯　 /　 MIDTERM DEFENCE　　2027<span>{idx:02}</span></footer></section>'
style="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#19364b;font:16px/1.65 Arial,'Microsoft YaHei',sans-serif}section{break-after:page;width:210mm;height:296.6mm;padding:14mm 15mm 17mm;position:relative}section:last-child{break-after:auto}header,footer{display:flex;justify-content:space-between;align-items:center;font-size:13px;letter-spacing:.5px;color:#436078}footer{position:absolute;bottom:8mm;left:15mm;right:15mm;border-top:1px solid #a1b7c8;padding-top:5px}h1{font-size:28px;line-height:1.24;color:#134c91;margin:9px 0 21px}h2{font-size:18px;line-height:1.38;color:#134c91;margin:12px 0 7px}b{color:#08776f}strong{color:#91430d}p{margin:7px 0}article{border-top:1px solid #b6ccd9;padding:6px 0 12px}small{font-size:13px;color:#436078}div.en{font-size:18px;line-height:1.47;margin:5px 0}article.qa{font-size:15.5px;line-height:1.62;min-height:280px}article.qa h2{font-size:18px}aside{padding:12px 16px;background:#eef5fa;border-left:4px solid #134c91;margin:12px 0}div.learn{font-size:17px;line-height:1.82}div.learn h2{margin:24px 0 9px;font-size:20px}div.learn p{margin:0 0 16px}div.speak{line-height:1.5;font-size:15px}div.mem{font-size:20px;line-height:1.46}article:has(.mem){padding:1px 0 6px}article:has(.mem) h2{font-size:17px;margin:10px 0 6px}div.mem h2{font-size:16px;color:#08776f}div.mem p{margin-bottom:18px}"""
style+="""div.scorepair{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px}div.scorepair table{width:100%;border-collapse:collapse;font-size:13.5px;line-height:1.5}div.scorepair th,div.scorepair td{padding:5px 3px;border-bottom:1px solid #d0dce3;text-align:center;font-variant-numeric:tabular-nums}div.scorepair th:first-child,div.scorepair td:first-child{text-align:left}div.scorepair th{color:#fff;background:#154d8d}div.scorepair tr:last-child{font-weight:bold;background:#eef5fa;color:#134c91}article.drill{font-size:15.3px;line-height:1.58;padding:4px 0 14px}article.drill h2{font-size:17.5px;margin:11px 0 9px}article.drill p{margin:6px 0}"""
style+="""
.script h2{font-size:17.5px;line-height:1.35;margin:7px 0 8px}
.script h2 b{font-variant-numeric:tabular-nums;margin-right:6px}
.script .oral{font:18px/1.39 Arial;color:#122e47}
.script .oral span{display:block;margin:0 0 4px}
.script .translate{font:15px/1.57 'Microsoft YaHei';color:#324e64;margin:9px 0}
.script .cue{font:14px/1.55 'Microsoft YaHei';color:#60441e;margin:6px 0 1px}
.script .cue b{font-size:13px;color:#81501d}
.script article{padding:6px 0 14px}
.script.only .oral{font-size:19px;line-height:1.35}
.script.only article{padding:4px 0 9px}
.script.only .oral span{margin-bottom:4px}
.script.qaonly .translate{font-size:16px;color:#122e47}
.script.qaonly .oral{font-size:16.5px;color:#324e64}
.script aside{font-size:15px}
.script .prompt{color:#0b6c66;font-weight:bold;margin:5px 0}
"""
pdfs={}
panel_handout(panel,frame,write,words,pdfs,plan)
prompts={
    9:('系统收到问题后，怎么一步步找到原文？','How does the system get from a question to the source?'),
    10:('Q041 的第一名为什么会变？权重怎么选？换个问法有何影响？','Why did the top passage change, how did you choose the weight, and does wording matter?'),
    11:('门控实际筛掉了什么？为什么还会混淆装置？','What does the gate remove, and why did it miss the device error?'),
    12:('400 次首次运行，为什么只有 296 条评分记录？','Why are there 296 grades for 400 first attempts?'),
    13:('为什么界面用 Pro，主实验却用 Flash？换模型更准吗？','Why do the examples show Pro? Was it more accurate than Flash?')
}
md=['# 中期答辩逐页双语讲稿',f'英文主讲 {words} 词，目标 4:35，包含翻页和指图。第 8 页结束主讲。第 9–13 页按需作答，中文在前。']
eng=['# Midterm defence','Slides 1–8 form the five-minute talk. Use slides 9–13 only for questions.']
for i,(title,sec,en,cn,cue,src) in enumerate(rows,1):
    head=f'## {i:02}　{clock(i) if sec else "Q&A"}　{title}'
    turns=spoken_parts(i)
    md.append(head)
    eng.append(head)
    if sec:
        md.extend([*turns,cn])
    else:
        md.extend(['**评委可能会问**　'+prompts[i][0],cn,*turns])
        eng.append('**'+prompts[i][1]+'**')
    md.extend(['**指图提示**　'+cue,'**核对依据**　'+src])
    eng.extend(turns)
write('逐页双语讲稿.md','\n\n'.join(md))
write('English.md','\n\n'.join(eng))
for name,groups in [('逐页双语讲稿',[(1,2),(3,4),(5,6),(7,8),(9,10),(11,12),(13,13)]),
                    ('English',[(1,4),(5,8),(9,11),(12,13)])]:
    pages=[]
    single=name=='English'
    for ix,(first,last) in enumerate(groups,1):
        qa_page=first>8
        items=''
        for i in range(first,last+1):
            h,sec,en,cn,cue,_=rows[i-1]
            label=f'{i:02}' if qa_page else f'{i:02}　{clock(i)}'
            items+=f'<article><h2><b>{label}</b> {escape(h)}</h2>'
            en_html='<div class="oral" lang="en">'+''.join(f'<span>{escape(part)}</span>' for part in spoken_parts(i))+'</div>'
            zh_html=f'<p class="translate">{escape(cn)}</p>'
            if qa_page:
                items+=f'<p class="prompt">{escape(prompts[i][int(single)])}</p>'
            items+=en_html if single else (zh_html+en_html if qa_page else en_html+zh_html)
            if not single:
                items+=f'<p class="cue"><b>提示　</b>{escape(cue)}</p>'
            items+='</article>'
        if first==1 and not single:
            items+='<aside>英文分段处可停一下，留给评委看图。中文是对照稿，棕色提示帮助指图。第 8 页讲完后，停在总结页听问题。</aside>'
        if first==13 and not single:
            items+='<aside><b>问题对应哪一页</b><br>03　符号提取出错与显示检查　　05、10　关键词和语义检索<br>06　缺版请求与双版本节选　　　　07、11　门控与两种装置<br>09　系统工作流程　　　　　　　　12　评分记录和人工复核<br>13　Flash 与 Pro 的引文匹配和耗时</aside>'
        if qa_page:
            title='Questions from the panel' if single else '中文备答与英文对照'
            sub='Q&A ONLY　 /　 '+f'{first:02}–{last:02}' if first!=last else 'Q&A ONLY　 /　 13'
        else:
            title='English rehearsal' if single else '英文汇报与中文对照'
            sub=f'{tm(sum(plan[:first-1]))} – {tm(sum(plan[:last]))}　 /　 4:35'
        tag='only' if single else ('qaonly' if qa_page else 'paired')
        pages.append(frame(title,sub,f'<div class="script {tag}">{items}</div>',ix))
    pdfs[name]=pages
pages=[];md=['# 中文问答 30 题\n\n前15题优先。先读题合上答案，用一句话作答。展开时选一个数字或案例，最后说清适用范围。短答与展开按约15秒和40秒的上限准备，无须填满时间。']
for i,(page,q,short,long,follow,reply) in enumerate(qa,1):
    head=f'{i:02}　{q}'
    md.extend(['## '+head+f'（PPT {page}）','**15 秒简答**　'+short,'**40 秒展开**　'+long,'**追问**　'+follow,reply])
    if i%3==1:items=''
    items+=f'<article class="qa"><h2>{head}　<small>PPT {page}</small></h2><p><b>15 秒内　</b>{short}</p><p><b>40 秒内　</b>{long}</p><p><strong>追问　{follow}</strong>　{reply}</p></article>'
    if i%3==0:pages.append(frame('核心问答' if i<=15 else '延伸追问',f'QUESTIONS　{i-2:02}–{i:02}',items,i//3))
pdfs['中文问答30题']=pages
write('中文问答30题.md','\n\n'.join(md))
md=['# 用大白话理解接触网问答系统'];pages=[]
for i,chapter in enumerate(learn,1):
    title,intro,*paras=chapter.splitlines()
    md.extend(['## '+title,intro]);items='<aside>'+intro+'</aside><div class="learn">'
    for j in range(0,len(paras),2):
        md.extend(['### '+paras[j],paras[j+1]])
        items+=f'<h2>{paras[j]}</h2><p>{paras[j+1]}</p>'
    pages.append(frame(title,'项目原理与答辩思路',items+'</div>',i))
pdfs['大白话项目手册']=pages
write('大白话项目手册.md','\n\n'.join(md))
card="""<aside><b>英文主讲 4:35　　中文问答 3–5 分钟　　交大报告纸质两份</b><br>1 月 4 日暂定，核实教室、场次、签字和填表信息。只共享放映窗口。</aside>
<h2>8 页主讲节奏</h2>"""
for i,word in enumerate([
    'First show how the system answers a question. Then explain the tests.',
    'Q003. Point to the answer and page six. Does a correct citation guarantee a correct answer?',
    '041. The answer was correct. The check used text that had lost the ± sign.',
    'Read B3 across. A1 drops the year check. A2 skips the relevance screen.',
    'Q041. Words, vector directions, then both. Compare % with N·m.',
    '0/68 in both groups. Four missing editions. The excerpts test search only.',
    'Four fewer calls. Only the first device allows exactly 600 mm.',
    'Answer the opening question. Check 100 questions and rescore 296 records.'],1):
    card+=f'<p><b>{i:02}　{clock(i)}　</b>{word}</p>'
card+="""
<h2>追问时用 PDF 页码直达</h2>
<p><b>09　系统</b>　核对标准与年份，查找证据，检查引用并定位到原文。</p>
<p><b>10　混合</b>　Q041 两分各占一半。精度 0.873，扭矩允许误差 0.859。</p>
<p><b>11　门控</b>　覆盖率 ≥ 0.20 或余弦 ≥ 0.50。不可答题 50 段留 28 段。</p>
<p><b>12　评分</b>　240 条各覆盖一次，56 条覆盖 160 次。初评存在同源偏差。</p>
<p><b>13　模型</b>　Flash 50/64，Pro 56/64。引文匹配无法证明答案正确。</p>
<aside><strong>留足结尾时间</strong>　__LAST__ 进入总结，保留第 4 页评分限制。讲完第 8 页停留，问答时再打开备用页或演示视频。</aside>"""
card=card.replace('__LAST__',tm(sum(plan[:7])))
pdfs['考前一页卡']=[frame('中期答辩随身卡',f'5 MINUTES　 /　 {words} WORDS',card,1)]
def build():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
        page=browser.new_page()
        summary={}
        for name,pages in pdfs.items():
            page.set_content('<meta charset="utf-8"><style>'+style+'</style>'+''.join(pages))
            gaps=page.evaluate("""()=>Array.from(document.querySelectorAll('section')).map(s=>{const f=s.querySelector('footer');return Math.round(f.getBoundingClientRect().top-f.previousElementSibling.getBoundingClientRect().bottom)})""")
            print(name,gaps)
            assert min(gaps)>1,name
            path=T/(name+'.pdf')
            page.pdf(path=str(path),print_background=True,prefer_css_page_size=True)
            d=fitz.open(path);assert len(d)==len(pages)
            assert all('�' not in p.get_text() and len(p.get_text())>120 for p in d)
            summary[name]=dict(pages=len(d),min_footer_gap_px=min(gaps))
        browser.close()
        (O/'validation/printing.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':build()
