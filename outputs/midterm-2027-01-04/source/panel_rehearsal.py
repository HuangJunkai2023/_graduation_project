"""A private practice supplement. The numerical ratings come from the two simulated examiners."""
from html import escape


def panel_handout(questions, frame, write, words, pdfs, plan):
    assert len(questions)==10 and all(len(q)==6 for q in questions)
    assert all(1<=int(slide)<=13 for q in questions for slide in q[0].split("、"))
    at=lambda n: f"{sum(plan[:n-1])//60}:{sum(plan[:n-1])%60:02}"
    panels=[
        ('甲','方法与证据',[
            ('研究目标和进展',20,17,18,19),('方法和对照',25,19,23,24),('证据和可追溯性',25,21,23,24),
            ('研究边界和诚信',20,17,18,19),('现场答辩',10,8,9,9)]),
        ('乙','投影与表达',[
            ('五分钟结构',20,17,18,19),('视觉和投影',25,19,22,23),('非专业评委可理解性',20,15,18,19),
            ('工程成果',20,17,18,19),('英文讲述和问答',15,12,13,14)])]
    title='模拟评委审查与答辩'
    intro=('两位模拟评委分三轮看投影片、提问、复查。本表保留之前的评审记录。后续重写讲稿，补充第 4、5、10 页的对照和检索示例。'
           '评分仅对应当时的材料和模拟回答，不代表新版材料得分、本人实讲或校方成绩。')
    md=['# '+title, intro, '## 本次结论',
        f'上轮评审同意进入排练。新版英文主讲 {words} 词，目标 4:35。主讲结束后停在第 8 页。现场 3–5 分钟问答可用中文。']
    html='<aside>'+intro+'</aside><div class="scorepair">'
    for tag,role,rubric in panels:
        sums=[sum(r[i] for r in rubric) for i in range(1,5)]
        assert sums==([100,82,91,95] if tag=='甲' else [100,80,89,94])
        md+=['### 评委'+tag+'　'+role]
        html+=f'<div><h2>评委{tag}　{role}</h2><table><tr><th>维度</th><th>首轮</th><th>改稿</th><th>复审</th></tr>'
        rows=['| 维度 | 首轮 | 改稿 | 复审 |','|---|---:|---:|---:|']
        for name,den,a,b,c in rubric+[('合计',*sums)]:
            rows.append(f'| {name}（{den}） | {a} | {b} | {c} |')
            html+=f'<tr><td>{name} ({den})</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>'
        md.append('\n'.join(rows))
        html+='</table></div>'
    html+='</div>'
    changes=[
        ('首轮　先让评委看到系统做成了什么',
         '第 2、3 页连讲同一个力矩试验。003 的回答能回到第 6 页。041 找对了条款，正负号却变成汉字“士”。读者为什么还要回到原页，一眼就能看懂。'),
        ('改稿　把三项研究问题讲成三个能验证的判断',
         '第 4 页列明五个配置。第 5 页的 64 题和另选 12 个事实分开看。第 6 页把生成和节选检索分开。第 7 页追到原文标题，解释为什么同为 600 mm，两个设备却不能混用。'),
        ('复审　主动说清哪里仍有不确定性',
         '11 月存档复检和 12 月模型回放分别说明。暂缓的 12 份里有 7 份涉及符号。评分为同一助手出题和初评，隐藏组名不能消除偏差。人工复核仍待完成。'),
        ('最后验收　守住四个时间点',
         f'{at(3)} 讲符号，{at(4)} 讲实验，{at(5)} 讲检索，{at(8)} 进入总结。第 21 周准备报告初稿和视频，第 24 周终检提交。本人需要另做一次完整计时。')]
    for heading,body in changes:
        md+=['### '+heading,body]
        html+=f'<h2>{heading}</h2><p>{body}</p>'
    tail='训练时先遮住回答。一题先讲约 20 秒，再听追问。需要展开时，按标注的页码打开投影 PDF，指着一个数字或一条原文说。'
    md+=['## 两轮现场追问',tail,'以下十题按评审中的真实追问与意见整理，口述稿采用第一人称，已纠正模拟作答时的疏漏。']
    html+=f'<aside>{tail}</aside>'
    pages=[frame('两位模拟评委的追问与修改记录',f'{words} WORDS　 /　 4:35',html,1)]
    def example(i):
        pg,q,short,long,follow,reply=questions[i]
        tag='甲乙'[i//5]+str(i%5+1)
        head=tag+'　'+q
        md.extend(['### '+head+f'（PPT {pg}）','**我先回答**　'+short,'**我再举证**　'+long,'**评委追问**　'+follow,reply])
        return (f'<article class="drill"><h2>{escape(head)}　<small>第 {pg} 页</small></h2>'
                f'<p><b>我先回答　</b>{escape(short)}</p><p><b>我再举证　</b>{escape(long)}</p>'
                f'<p><strong>评委追问　{escape(follow)}</strong></p><p>{escape(reply)}</p></article>')
    for i,(tag,role,_) in enumerate(panels):
        md.append('## 评委'+tag+'　'+role)
        for part,start,size in [(1,5*i,3),(2,5*i+3,2)]:
            content=''.join(example(k) for k in range(start,start+size))
            if part==2:
                cue=('先报分母和看过的材料。遇到争议，保留原记录，说明怎样另建修订版。'
                    if not i else '请对方看 600 mm 前的比较符号，再指向对应的设备标题。下一步改动用计划语气。')
                content+=f'<aside><b>这一轮练到什么程度</b>　{cue}</aside>'
            pages.append(frame('评委'+tag+'　'+role,'中文模拟问答　 /　 '+str(part)+' of 2',content,len(pages)+1))
    write(title+'.md','\n\n'.join(md))
    pdfs[title]=pages
