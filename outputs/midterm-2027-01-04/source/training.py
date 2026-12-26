from current_deck import O, plan, tm, parse, json
rows=parse()
(O/'source/talk.txt').write_text(''.join('|'.join(map(str,r))+'\n' for r in rows),encoding='utf8',newline='\n')
words=sum(len(row[2].split()) for row in rows[:8])
from html import escape
from panel_rehearsal import panel_handout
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
pdfs={}
panel_handout(panel,frame,write,words,pdfs)
md=[f'# 5 分钟英文汇报 · 中文对照\n\n主讲 {words} 词。排练目标 4:35，累计时间包括翻页和指图。第 8 页停，9–13 页仅备问。']
eng=['# Midterm defence · English script']
for i,(title,_,en,cn,cue,src) in enumerate(rows,1):
    head=f'## {i:02}　{clock(i) if i<=8 else "Backup"}　{title}'
    md.extend([head,en,cn,'**现场提示**　'+cue,'**证据**　'+src])
    if i<=8:eng.extend([head,en])
write('逐页双语讲稿.md','\n\n'.join(md))
write('English.md','\n\n'.join(eng))
for name,groups in [('逐页双语讲稿',[(1,3),(4,5),(6,7),(8,8)]),('English',[(1,4),(5,8)])]:
    pages=[]
    for ix,(first,last) in enumerate(groups,1):
        items=''
        for i in range(first,last+1):
            h,_,en,cn,cue,src=rows[i-1]
            items+=f'<article><h2><b>{i:02}　{clock(i)}</b>　{h}</h2>'
            if name=='English':items+=f'<div class="mem">{en}</div>'
            else:items+=f'<div class="en">{en}</div><p>{cn}</p><small>{cue}</small>'
            items+='</article>'
        if first==8 and name!='English':
            items+='<aside>第 8 页结束。以下是问答时的备用页索引。</aside>'
            for n,desc in [(9,'如何从文件找到原始证据'),(10,'选参和同一事实的四种问法'),(11,'门控放行和拦截的范围'),(12,'296 条评分如何覆盖 400 条首次记录'),(13,'配对模型回放的适用范围')]:
                items+=f'<p><b>{n:02}　{rows[n-1][0]}</b>　{desc}</p>'
        pages.append(frame('English rehearsal' if name=='English' else '英文汇报与中文对照',f'{clock(first).split("–")[0]} – {clock(last).split("–")[1]}　 /　 4:35',f'<div class="speak">{items}</div>',ix))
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
    'Introduce two questions about the same torque test.',
    '003. Point to the answer, then clause 3.4 on PDF page six.',
    '041. Compare the two signs. Separate the Flash check and the Pro replay.',
    '20 to choose settings, 80 to test, 400 attempts. Explain provisional grading.',
    'BM25 led 62 to 61. The 12 extra examples came from other standards.',
    '0/68 in both groups. Four missing editions. The excerpts test search only.',
    'Four other calls avoided. At 600 mm only the first condition holds.',
    'Verify 100 questions and rescore 296 records. Thank the panel.'],1):
    card+=f'<p><b>{i:02}　{clock(i)}　</b>{word}</p>'
card+="""
<h2>追问时用 PDF 页码直达</h2>
<p><b>09　系统</b>　核对标准与年份，查找证据，检查引用并定位到原文。</p>
<p><b>10　权重</b>　同样 12 个事实，不给编号年份，换口语后 BM25 从 10 降到 2。</p>
<p><b>11　门控</b>　覆盖率 ≥ 0.20 或余弦 ≥ 0.50。不可答题 50 段留 28 段。</p>
<p><b>12　评分</b>　240 条各覆盖一次，56 条覆盖 160 次。初评存在同源偏差。</p>
<p><b>13　模型</b>　Flash 50/64，Pro 56/64。引文匹配无法证明答案正确。</p>
<aside><strong>留足结尾时间</strong>　4:00 进入总结，保留第 4 页评分限制。讲完第 8 页停留，问答时再打开备用页或演示视频。</aside>"""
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
