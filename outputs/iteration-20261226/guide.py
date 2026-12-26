"""Build the offline study guide and extract exercises from the current bilingual sources."""
from collections import Counter
import csv
from html import escape
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
VIVA = BASE / 'viva'
GUIDE = BASE / '打开项目手册.html'
QA = VIVA / 'OCS_Viva_QA_CN_EN.md'
BASIC = BASE / '大白话讲清项目.md'
WEEK = VIVA / 'Week18_Symposium_Rehearsal.md'
MID = BASE.parent / 'midterm-2027-01-04'
ROOT = BASE.parents[1]


def read(path):
    return path.read_text(encoding='utf-8-sig')


def receipt(name, root=BASE / 'checks'):
    return json.loads(read(root / (name+'.json')))


def table(name):
    return list(csv.DictReader(read(BASE / ('tables/' + name + '.csv')).splitlines()))


def qa_data():
    manual = read(QA)
    sets, questions = [], []
    for section in manual.split('\n## ')[1:-1]:
        title, *blocks = section.strip().split('\n### ')
        for block in blocks:
            heading, en, english, chinese = block.strip().split('\n\n')
            no, cn = heading.split('　', 1)
            assert int(no) == len(questions) + 1 and en.startswith('**') and en.endswith('**')
            parts = cn.split(' · ')
            questions.append(dict(no=no, group=title.strip(), title=parts[0],
                                  ref=parts[1] if len(parts)>1 else '口头回答',
                                  en=en[2:-2], english=english, chinese=chinese))
    for row in manual.split('\n## 三轮模拟答辩')[1].splitlines():
        if re.match(r'\| [A-C] ', row):
            label, numbers, prompt, end = [p.strip() for p in row.split('|')[1:-1]]
            sets.append(dict(label=label, ids=[int(i) for i in numbers.split('、')], prompt=prompt, end=end))
    assert len(questions)==25 and len(sets)==3
    assert all(len(s['ids'])==5 and len(set(s['ids']))==5 and all(1<=i<=25 for i in s['ids']) for s in sets)
    assert len({q['title'] for q in questions})==25
    return questions, sets


def case_data():
    cases = []
    for line in read(BASIC).splitlines():
        if not re.match(r'^\| (?:\d{3}|G4) ',line):
            continue
        no, source, observation, limit = (s.strip() for s in line.split('|')[1:-1])
        source = re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',source)
        if no=='041':
            source = source.replace('同一标准','TB/T 2074–2020')
        if no=='051':
            source = source.replace('同一标准','TB/T 2180–2018')
        title, check = {
            '008': ('漏了指定段落，还可能答对吗？','对比第 6 页和第 8、14 页，分别说出两处替代材料提供了什么。'),
            '041': ('同一页上的百分比和牛米，选哪个？','找仪器精度与装配要求。对照 PDF 上的符号和抽取文本。'),
            '050': ('两个条款都写 600 mm，能合成一个答案吗？','先读装置名称。再把数值恰好等于 600 mm 代入，两条是否都成立？'),
            '051': ('只问速度范围，需要回答运行状态吗？','并排阅读题面、必答项和回答，决定缺掉的那句话是否属于题目所问。'),
            '059': ('后来重试成功，第一次失败还算吗？','在失败清单里找出同一题的五条首次记录，区分失败状态和失败原因。'),
            'G4': ('引文里的长度能用来回答质量吗？','本机打开“对照案例”，读取“长度与质量”，比较两边门控、模型和展示的动作。')
        }[no]
        cases.append(dict(no=no, title=title, source=source, check=check, observation=observation, limit=limit))
    assert len(cases)==6
    return cases


def data():
    analysis=receipt('analysis')
    assert (analysis['original_reviews'],analysis['references'],analysis['claim_decisions'])==(296,100,534)
    assert analysis['n_groups']==50 and analysis['gate']['unanswerable']=={'before':50,'after':28,'removed':22}
    assert analysis['retrieval_vs_correctness']['B3']==dict(hit_correct=56,hit_other=5,miss_correct=1,miss_other=2)
    b3=receipt('replay-population')['counts']['B3']
    assert [b3[k] for k in ('answerable','displayed','displayed_answerable','displayed_unanswerable',
                           'withheld_answerable','withheld_unanswerable','withheld_previously_correct')]==[64,64,62,2,11,1,9]
    assert b3['answerable_without_output']==['test-007','test-059']
    assert b3['unanswerable_with_partial_output']==['test-079','test-080']
    assert receipt('software')['current']['passed']==249 and len(receipt('browser')['checks'])==21
    talk=read(MID/'source/talk.txt').strip().splitlines()
    delivered=receipt('delivery',MID/'validation')
    assert len(talk)==13 and sum(int(v.split('|')[1]) for v in talk[:8])==275
    assert delivered['words']==sum(len(v.split('|')[2].split()) for v in talk[:8])
    assert delivered['words']==receipt('current-deck',MID/'validation')['english_words']
    assert receipt('video')['frames']==8010 and receipt('player')['current']==267
    assert receipt('viva')['notes_match']==26 and receipt('paper')['documents']['report']['pages']==5
    assert [q['questions'] for q in analysis['review_design'].values()]==[5,24,25,26,20]
    arms=['B1','B2','B3','A1','A2']
    metrics=['recall_at_5','answer_correctness','citation_support','wrong_edition_rate',
             'refusal_recall','false_refusal','unsupported_answer_incidence']
    rows=table('pooled-and-category')
    measured=json.loads(read(BASE.parent/'research/closing-experiment/measured_results.json'))['configurations']
    series={}
    for arm in arms:
        values=[]
        for metric in metrics:
            matches=[row for row in rows if (row['arm'],row['metric'],row['category'])==(arm,metric,'all')]
            assert len(matches)==1
            row=matches[0]
            counts=[int(float(row['numerator'])),int(row['denominator'])]
            assert counts==[measured[arm][metric][k] for k in ['numerator','denominator']]
            assert (row['scope']=='programmatic')==(metric=='recall_at_5')
            values.append(counts)
        values.append([analysis['generated_slots'][arm],80])
        series[arm]=values
    assert series['B3']==[[61,64],[57,64],[140,141],[0,68],[14,16],[0,64],[1,80],[70,80]]
    supplemental=analysis['supplemental']['initial_metrics']
    extra={}
    rr=table('rankings')
    assert len(rr)==48 and len(set(v['fact_id'] for v in rr))==12
    for cell in ['named-technical','named-plain','open-technical','open-plain']:
        block=[item for item in rr if item['scope']+'-'+item['style']==cell]
        assert len(block)==len(set(item['fact_id'] for item in block))==12
        results=[]
        for arm in ['bm25','dense','hybrid']:
            hits=sum(v[arm] in ('1','2','3','4','5') for v in block)
            assert hits==supplemental[cell][arm]['hits']
            results.append(hits)
        extra[cell]=results
    assert extra['open-plain']==[2,8,9]
    assert [sum(v[i] for v in extra.values()) for i in range(3)]==[29,36,41]
    questions,sets=qa_data()
    return dict(arms=series,extra=extra,questions=questions,sets=sets,cases=case_data())


def build():
    contents=json.dumps(data(),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    source=read(BASE/'guide.html.in').replace('__MIDTERM_WORDS__',str(receipt('delivery',MID/'validation')['words']))
    assert source.count('/*__DATA__*/')==1
    GUIDE.write_text(source.replace('/*__DATA__*/',contents),encoding='utf8',newline='\n')
    print(GUIDE.name,GUIDE.stat().st_size)


if __name__ == '__main__':
    build()
