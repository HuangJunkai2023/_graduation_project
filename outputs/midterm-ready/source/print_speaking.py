"""Produce an illustrated rehearsal script and a one-page-per-round question set."""
from base64 import b64encode
from pathlib import Path
from html import escape as esc
import re,json
from playwright.sync_api import sync_playwright
import pymupdf
from rounds import guide,rounds
from build_training import stamp
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
T=OUT/'training'
WORK=OUT.parents[1]/'project/qa_system/runtime/midterm-ready'
rows=json.loads((HERE/'talk.json').read_text('utf8'))
routes=json.loads((OUT/'validation/rehearsal.json').read_text('utf8'))['routes']
style="""
@page{size:A4;margin:0}
*{box-sizing:border-box}html,body{margin:0;color:#192f46;font-family:"Microsoft YaHei","Arial",sans-serif}
section{width:210mm;height:296.7mm;break-after:page;padding:13mm 13mm 10mm;display:flex;flex-direction:column}
section:last-child{break-after:auto}
header,footer,.row{display:flex;justify-content:space-between;align-items:center}
header{font-size:13px;color:#08645e;letter-spacing:.7px;font-weight:bold}
h1{font-size:27px;margin:6px 0 5px;color:#0b427f}
aside,footer{font-size:13px;color:#4d6377}
aside{line-height:1.6;margin-bottom:14px}
article{border-top:1.5px solid #a9c2d7;padding:14px 0 11px;flex:1}
.row{align-items:flex-start;gap:19px}
figure{margin:0;width:247px;flex-shrink:0}img{width:100%;display:block;margin:5px 0 10px;border:1px solid #d9e2ec}
figcaption{font-size:13px;color:#456078;line-height:1.65}
em{color:#087266;font-size:13px;font-style:normal;font-weight:bold}
h2{font-size:18px;color:#104880;line-height:1.5;margin:0 0 7px}
p{font-size:15.5px;line-height:1.75;margin:0 0 7px;text-align:justify}
b{color:#08675f}strong{color:#924615}
small{font-size:13px;color:#445c72;line-height:1.6}
footer{border-top:2px solid #104880;padding-top:10px;flex:none}
.q h2{margin-bottom:5px;font-size:16px}.q p{font-size:14px;line-height:1.65;margin-bottom:3px}
.q article{padding:11px 0 8px}.q small{font-size:12.5px}
"""
def page(title,sub,body,n,total,kind=''):
    return f'''<section class="{kind}"><header><span>西南交通大学利兹学院　/　黄俊凯</span><span>接触网标准问答　　中期答辩</span></header>
    <h1>{title}</h1><aside>{sub}</aside>{body}
    <footer><span>个人排练用　　2026.12.17</span><span>{n:02d}　/　{total:02d}</span></footer></section>'''
def article(r,t,mode):
    n=r['page']
    content=esc(r['short_zh'] if mode=='short' else r['zh'])
    pic=b64encode((OUT/'previews'/f'slide-{n:02d}.png').read_bytes()).decode()
    label=stamp(t['start'])+' – '+stamp(t['end']) if t else '备问'
    return f'''<article class="row"><figure><em>第 {n:02d} 页　　　{label}</em>
    <img src="data:image/png;base64,{pic}"><figcaption>{esc(r['cue'])}</figcaption></figure>
    <div><h2>{esc(r['key'])}</h2><p>{content}</p><small><strong>追问 {r['qa']:02d}　</strong>{esc(r['question'])}</small></div></article>'''
def script(mode):
    groups=([[1,2,3],[4,5,6],[7,8,9],[10,11,12],[13,14,15],[16,17],[18,19,20],[21,22]] if mode=='full'
        else [[1,2,3],[4,5,7],[9,10,11],[12,13,14],[15,16,17]])
    titles=(['开场与问题','同一页上的两种量','证据怎样进入回答','五组对照与检索结果','两个开关和换模型的影响','阶段进度与收尾','目标、计算与漏项','评分来源与替代证据'] if mode=='full'
        else ['开场与问题','仪器精度案例','运行实例与实验设计','三组比较','模型复查与下一步'])
    spec=routes['zh_'+mode]
    lookup={r['page']:r for r in spec['pages']}
    doc=''
    for i,g in enumerate(groups):
        lead='8 分钟' if mode=='full' else '5 分钟'
        sub=f'中文主讲，英文幻灯片。累计时间含指图停顿，合成语音参考用时 {stamp(spec["seconds"])}，请以本人实讲校正。'
        if i==0:
            sub+='先沿着蓝色标题复述，再对照正文补细节。'
        if g[0]>17:
            lead='备问';sub='主讲止于第 17 页。出现相应追问时再调出本页，用一句结论和一条证据回答。'
        elif 17 in g:sub='第 17 页停下。出现追问再跳到备份页。需要演示时，优先使用本地回放或随包短片。'
        doc+=page(lead+'　'+titles[i],sub,''.join(article(rows[k-1],lookup.get(k),mode) for k in g),i+1,len(groups))
    return doc
def ask():
    bank={}
    for chunk in re.split(r'^### (\d{2})　',(T/'OCS_Midterm_QA_CN_EN.md').read_text('utf8'),flags=re.M)[2::2]:
        q,cn,en,follow,ans=[s.strip() for s in chunk.splitlines() if s.strip()][:5]
        bank[len(bank)+1]=(q.split(' / ')[0],follow.split('**')[-1].strip().split(' / ')[0],ans.split(' / ')[0])
    doc=''
    for n,(name,ids) in enumerate(rounds,1):
        body=''
        for idx in ids:
            q,probe,answer=map(esc,bank[idx]);brief,check,src=map(esc,guide[idx])
            body+=f'''<article><h2>{idx:02d}　{q}</h2><p>{brief}</p>
            <p><b>追问　{probe}</b>　{answer}</p><small><strong>自查　</strong>{check}　{src}</small></article>'''
        doc+=page(name,'每题先用 20 秒讲结论，再用 30 秒回应追问。遮住答案试讲，圈出需要再练的题号。',body,n,3,'q')
    return doc
def main():
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="chrome",headless=True)
        page=b.new_page()
        page.context.set_offline(True)
        for name,doc,n in [('中文主讲图解',script('full'),8),('五分钟中文讲稿',script('short'),5),('十五道必会题与三轮模拟',ask(),3)]:
            page.set_content('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>'+name+'</title><style>'+style+'</style><body>'+doc+'</body></html>')
            page.evaluate('document.fonts.ready')
            page.evaluate('Promise.all([...document.images].map(im=>im.decode()))')
            sizes=page.evaluate('[...document.querySelectorAll("section")].map(s=>s.querySelector("footer").getBoundingClientRect().bottom-s.getBoundingClientRect().bottom)')
            assert max(sizes)<-8,(name,sizes)
            path=T/(name+'.pdf')
            page.pdf(path=str(path),print_background=True,prefer_css_page_size=True)
            with pymupdf.open(path) as pdf:
                print(name,len(pdf),sizes)
                assert len(pdf)==n
                for i,pg in enumerate(pdf):
                    assert '黄俊凯' in pg.get_text()
                    if i in (0,3,4):pg.get_pixmap().save(WORK/(name+str(i)+'.png'))
        b.close()
if __name__=='__main__':main()
