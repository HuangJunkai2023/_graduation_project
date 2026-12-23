from deck import *
from html import escape
from playwright.sync_api import sync_playwright
import pymupdf as fitz
T=O/'training'
def get(f):return (O/'source'/f).read_text(encoding='utf8').strip()
qa=[v.split('|') for v in get('qa.txt').splitlines()]
assert len(qa)==30 and all(len(item)==6 for item in qa)
learn=get('learn.txt').split('\n---\n')
def write(name,text):(T/name).write_text(text.strip()+'\n',encoding='utf8')
def clock(n):return tm(sum(plan[:n-1]))+'–'+tm(sum(plan[:n]))
def frame(title,subtitle,content,idx):
    return f'<section><header><b>SWJTU–LEEDS　 /　 OCS</b><span>{subtitle}</span></header><h1>{title}</h1>{content}<footer>黄俊凯　 /　 MIDTERM DEFENCE　　2027<span>{idx:02}</span></footer></section>'
style="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#19364b;font:16px/1.65 Arial,'Microsoft YaHei',sans-serif}section{break-after:page;width:210mm;height:296.6mm;padding:14mm 15mm 17mm;position:relative}section:last-child{break-after:auto}header,footer{display:flex;justify-content:space-between;align-items:center;font-size:13px;letter-spacing:.5px;color:#436078}footer{position:absolute;bottom:8mm;left:15mm;right:15mm;border-top:1px solid #a1b7c8;padding-top:5px}h1{font-size:28px;line-height:1.24;color:#134c91;margin:9px 0 21px}h2{font-size:18px;line-height:1.38;color:#134c91;margin:12px 0 7px}b{color:#08776f}strong{color:#91430d}p{margin:7px 0}article{border-top:1px solid #b6ccd9;padding:6px 0 12px}small{font-size:13px;color:#436078}div.en{font-size:18px;line-height:1.47;margin:5px 0}article.qa{font-size:15.5px;line-height:1.62;min-height:280px}article.qa h2{font-size:18px}aside{padding:12px 16px;background:#eef5fa;border-left:4px solid #134c91;margin:12px 0}div.learn{font-size:17px;line-height:1.82}div.learn h2{margin:24px 0 9px;font-size:20px}div.learn p{margin:0 0 16px}div.speak{line-height:1.5;font-size:15px}div.mem{font-size:17px;line-height:1.38}article:has(.mem){padding:1px 0 6px}article:has(.mem) h2{font-size:16px;margin:7px 0 4px}div.mem h2{font-size:16px;color:#08776f}div.mem p{margin-bottom:18px}"""
pdfs={}
md=['# 5 分钟英文汇报 · 中文对照\n\n主讲 451 词。排练目标 4:35，累计时间包括翻页和指图。第 14 页停，15–19 页仅备问。']
eng=['# Midterm defence · English script']
for i,(title,_,en,cn,cue,src) in enumerate(rows,1):
    head=f'## {i:02}　{clock(i) if i<=14 else "Backup"}　{title}'
    md.extend([head,en,cn,'**现场提示**　'+cue,'**证据**　'+src])
    if i<=14:eng.extend([head,en])
write('逐页双语讲稿.md','\n\n'.join(md))
write('English.md','\n\n'.join(eng))
for name,groups in [('逐页双语讲稿',[(1,4),(5,7),(8,10),(11,14)]),('English',[(1,7),(8,14)])]:
    pages=[]
    for ix,(first,last) in enumerate(groups,1):
        items=''
        for i in range(first,last+1):
            h,_,en,cn,cue,src=rows[i-1]
            items+=f'<article><h2><b>{i:02}　{clock(i)}</b>　{h}</h2>'
            if name=='English':items+=f'<div class="mem">{en}</div>'
            else:items+=f'<div class="en">{en}</div><p>{cn}</p><small>{cue}</small>'
            items+='</article>'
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
<h2>主讲看表，别停在章节页</h2>"""
for i,word in [(4,'003　Green answer, five passages, page six.'),(5,'25 documents, 3,341 passages. Screen before generation, verify afterwards.'),(7,'041　Assembly vs instrument. A second problem was the missing ± sign.'),(9,'20 development, 80 test, 5 configurations. Nine failures stay in 400.'),(10,'BM25 62, Dense 49, Hybrid 61. Hybrid answered 57 correctly.'),(11,'No wrong editions. Four fewer calls, same unsupported answer.'),(13,'079　Ask which standard. Next, check 20 cases and full answers.'),(14,'Readers can now check the evidence behind each answer. Thank you.')]:
    card+=f'<p><b>{i:02}　{clock(i)}　</b>{word}</p>'
card+="""
<h2>追问时用 PDF 页码直达</h2>
<p><b>15　权重</b>　0.25、0.50、0.75 开发集并列，按规则取 0.50。</p>
<p><b>16　门控</b>　覆盖率 ≥ 0.20 或原始余弦 ≥ 0.50。50 段留 28 段。两组均 1/80 无依据、14/16 合理拒答或澄清、0/64 误拒。050 混用设备。</p>
<p><b>17　版本</b>　主实验两组均 0/68，单一版次。双版另测首位定位 13/16 到 16/16。</p>
<p><b>18　模型</b>　Flash 50/64，Pro 56/64，只看引文重合。70 个输入各重放一次。</p>
<p><b>19　核查</b>　56 两项都对，5 只命中，1 只答对，2 都失败。296 个不同评分对应 400 条首次记录。同一助手制评，独立复核待做。</p>
<aside><strong>超时先保结论</strong>　省略第 4 页施力细节和第 13 页测试数。保留评分限制与下一步。第 14 页停。备用录屏只在追问时播放。</aside>"""
pdfs['考前一页卡']=[frame('中期答辩随身卡','5 MINUTES　 /　 451 WORDS',card,1)]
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
