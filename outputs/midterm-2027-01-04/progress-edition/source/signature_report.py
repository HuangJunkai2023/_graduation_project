"""Prepare the Annex 2 supervisor copy from the nine-page reviewed Word file.

The local benchmark archive supplies audit checks. No network, automatic signatures
or review decisions. Export the finished DOCX in Microsoft Word.
"""
import csv
import json
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

G = Path(__file__).resolve().parents[1]
ROOT = G.parents[2]
BASE = G / 'supervisor-extended/5.2023115799_黄俊凯_中期检查报告.docx'
OUT = G / 'for-signature' / BASE.name
assert sha256(BASE.read_bytes()).hexdigest() == 'd77a65ebc159f8230a9755bd4622be2ffd67297a74e48fa49e2006940dcbd406'
EXP = ROOT / 'outputs/iteration-20261226/expansion'
AR = ROOT / 'outputs/research/closing-experiment'
RUNS = ROOT / 'project/qa_system/runtime/research/results'


def read(path):
    return path.read_text(encoding='utf-8-sig')


primary = json.loads(read(AR/'measured_results.json'))
metrics = primary['configurations']
performance = [('Method', 'Recall@5', 'MRR@5', 'Fully correct', 'Median time')]
for arm, name, via_cosine in [('B1','BM25',0),('B2','Dense',105),('B3','Hybrid',33)]:
    source = RUNS / (arm+'.jsonl')
    assert sha256(source.read_bytes()).hexdigest() == primary['run_files_sha256'][source.name]
    runs = list(map(json.loads,read(source).splitlines()))
    assert len(runs) == 80 and all(r['attempt_id']==1 for r in runs)
    before = [s for r in runs for s in r['result'].get('retrieved_sources',[])]
    kept = [s for r in runs for s in r['result'].get('sources',[])]
    assert len(before)==370 and all((s.get('vector_score') is None)==(arm=='B1') for s in before)
    assert sum(s['lexical_coverage']<.20 and (s.get('vector_score') or 0)>=.50 for s in kept)==via_cosine
    m = metrics[arm]
    assert m['total_latency']['observations']==80
    assert all(m[k]['denominator']==64 for k in ('recall_at_5','mrr_at_5','answer_correctness'))
    performance.append((arm+'  '+name, f"{m['recall_at_5']['value']:.1%}",
                        f"{m['mrr_at_5']['value']:.3f}", f"{m['answer_correctness']['numerator']}/64 ({m['answer_correctness']['value']:.1%})",
                        f"{m['total_latency']['median_ms']/1000:.2f} s"))

with (EXP/'tables/slots.csv').open(encoding='utf-8-sig',newline='') as fp:
    slots = list(csv.DictReader(fp))
assert len(slots)==len({s['slot'] for s in slots})==744
stops = Counter(s['status'] for s in slots if s['called']=='False')
assert stops=={'clarify_context':22,'missing_edition':18,'insufficient_evidence':12}
blocks = [('Study component','Design','Attempts','Calls')]
for batch,title,design in [
    ('core','Direct vs Hybrid','80 questions × 2 settings'),
    ('controls','Other configurations','80 questions × 4 settings'),
    ('repeat','Additional repeats','20 items × 2 settings × 4'),
    ('transfer','New questions','40 questions × 2 settings'),
    ('stress','Evidence stress test','8 cases × 3 conditions')]:
    part = [s for s in slots if s['batch']==batch]
    blocks.append((title,design,str(len(part)),str(sum(r['called']=='True' for r in part))))
assert [int(r[2]) for r in blocks[1:]]==[160,320,160,80,24]
assert sum(int(r[3]) for r in blocks[1:])==692
blocks.append(('Total','','744','692'))

doc = Document(BASE)
rows = list(doc.tables[0].rows)
cells = [row.cells[0] for row in rows]
paras = [cell.paragraphs for cell in cells]
template = deepcopy(cells[4].tables[0]._tbl)
spacer = deepcopy(paras[4][4]._p)


def text(node,*parts):
    ts = list(node.iter(qn('w:t')))
    assert len(ts)==len(parts), (len(ts),parts)
    for t, value in zip(ts,parts):
        t.text=value


def edit(row,index,*parts):
    text(paras[row][index]._p,*parts)


def setspace(p,line=302,after=85):
    prop=p.find(qn('w:pPr')).find(qn('w:spacing'))
    prop.set(qn('w:line'),str(line))
    prop.set(qn('w:after'),str(after))


def para(ref,*parts,line=None,after=None):
    p=deepcopy(ref._p)
    text(p,*parts)
    if line is not None:
        setspace(p,line,after)
    return p


def table(widths, data, left=(0,), sz=21, lh=270, total=False):
    assert sum(widths)==380
    tab = deepcopy(template)
    grid=tab.find(qn('w:tblGrid'))
    proto=deepcopy(grid[0])
    for x in list(grid):
        grid.remove(x)
    for width in widths:
        x=deepcopy(proto)
        x.set(qn('w:w'),str(width*20))
        grid.append(x)
    sample=tab.findall(qn('w:tr'))
    for tr in sample:
        tab.remove(tr)
    for i,row in enumerate(data):
        assert len(widths)==len(row)
        tr=deepcopy(sample[min(i,1)])
        orig=tr.findall(qn('w:tc'))
        for tc in orig:
            tr.remove(tc)
        for k,(width,value) in enumerate(zip(widths,row)):
            tc=deepcopy(orig[0 if k in left else 2])
            tc.find(qn('w:tcPr')).find(qn('w:tcW')).set(qn('w:w'),str(width*20))
            text(tc,value)
            p=tc.find(qn('w:p'))
            setspace(p,lh,0)
            p.find('.//'+qn('w:sz')).set(qn('w:val'),str(sz))
            if total and i==len(data)-1:
                rp=p.find('.//'+qn('w:rPr'))
                rp.insert(1,deepcopy(sample[0].find('.//'+qn('w:b'))))
            tr.append(tc)
        tab.append(tr)
    return tab


def replace_table(row,new_table):
    old=cells[row].tables[0]._tbl
    old.getparent().replace(old,new_table)


# The form preparation date is distinct from both actual signature dates.
date_runs = list(doc.paragraphs[13]._p.iter(qn('w:t')))
assert len(date_runs)==2 and not date_runs[1].text
date_runs[1].text='2026 年 12 月 30 日'
edit(3,1,'The project aims to help readers verify answers against the requested edition of an overhead contact system (OCS) standard. In Q003, the cited clause specifies how to apply torque and what damage to check for.')
edit(3,5,'Q041 asks about instrument accuracy. Two passages on the same page describe different quantities.')
edit(4,1,'Week 17 progress as of 30 December 2026')
edit(4,2,'The system works and all five configurations have run on the same 80 questions. The Week 17 milestone remains open. I still need to verify 100 questions and 296 grading records by Week 20.')
edit(4,3,'Table 1.  ','Gantt chart of planned work (black bars) and actual progress at Week 17.')
with (ROOT/'开题材料/进度计划.csv').open(encoding='utf-8-sig') as src:
    plan={r['id']:(int(r['start_week']),int(r['end_week'])) for r in csv.DictReader(src)
          if r['id'] in {f'T{i:02}' for i in range(6,16)}}
tasks=[
    ('T06','Corpus and index','25 standards'),
    ('T07','Benchmark','Review pending'),
    ('T08','Edition filter','Implemented'),
    ('T09','Evidence Gate','Implemented'),
    ('T10','Integration','Operational'),
    ('T11','Tuning and freeze','Provisional'),
    ('T12','Evaluation','400 runs complete'),
    ('T13','Final report','Draft in progress'),
    ('T14','Video','Planned'),
    ('T15','Submission','Planned')]
weeks=list(range(9,25))
data=[['Task / week',*map(str,weeks),'Status at W17']]
data.extend([[name,*['']*16,status] for _,name,status in tasks])
chart=table([92]+[12]*16+[96],data,left=(0,17),sz=19,lh=231)
def attr(parent,tag,**atts):
    el=OxmlElement('w:'+tag)
    for k,v in atts.items():
        el.set(qn('w:'+k),v)
    parent.append(el)
for m in chart.find('.//'+qn('w:tblCellMar')):
    m.set(qn('w:w'),'0' if m.tag in (qn('w:left'),qn('w:right')) else '25')
for i,tr in enumerate(chart.findall(qn('w:tr'))):
    for j,tc in enumerate(tr.findall(qn('w:tc'))):
        pr=tc.find(qn('w:tcPr'))
        if j==17:
            attr(tc.find('.//'+qn('w:pPr')),'ind',left='100')
        if not 1<=j<=16:
            continue
        week=weeks[j-1]
        start,end=plan[tasks[i-1][0]] if i else (17,17)
        borders=pr.find(qn('w:tcBorders'))
        if borders is None:
            borders=OxmlElement('w:tcBorders')
            pr.append(borders)
        if i:
            for edge in ('top','bottom'):
                attr(borders,edge,val='single',sz='10',color='FFFFFF')
        if week==17:
            for edge in ('left','right'):
                attr(borders,edge,val='single',sz='5',color='000000')
        if start<=week<=end:
            attr(pr,'shd',val='clear',fill='000000')
        rp=tc.find('.//'+qn('w:rPr'))
        rp.find(qn('w:sz')).set(qn('w:val'),'17')
        if not i and week==17:
            rp.find(qn('w:color')).set(qn('w:val'),'FFFFFF')
replace_table(4,chart)
edit(4,6,'Of 1,051 files screened, 138 were candidates and 27 editions were eligible. The index covers 25 standards in 15 files, including one volume with 11 numbered parts.')
edit(4,9,'SQLite links each passage and vector to its edition and source. Citations identify the PDF file page or the Word paragraph or table.')
edit(4,11,'On 23 December, the system asked which standard “the minimum length” referred to. After clarification, no passage passed the gate, so it stopped before generation.')
edit(4,12,'All 252 software tests passed. Answer quality requires separate review.')
# Under the outer form, continue the same section with a project-specific design page.
newrow=deepcopy(rows[6]._tr)
sec=newrow.find(qn('w:tc'))
for element in list(sec):
    if element.tag!=qn('w:tcPr'):
        sec.remove(element)
rows[6]._tr.addprevious(newrow)
sec.append(deepcopy(paras[6][0]._p))


def sub(title):
    sec.append(para(paras[6][1],title))


def body(value):
    sec.append(para(paras[6][2],value,line=312,after=115))


sub('Engineering contributions')
body('The system uses existing models for text representation and answer generation. The engineering work connects each generated claim to a specific edition, passage and source location. This allows a reader to check a technical requirement even when two clauses contain similar wording.')
sec.append(para(paras[6][5],'Table 2.  ','Existing components and their role in the implementation.'))
sec.append(table([79,97,204],[
    ('Function','Component','Project implementation'),
    ('Document input','PyMuPDF and python-docx','Split text into passages and keep the PDF page or Word paragraph and table location.'),
    ('Indexing','SQLite and BGE-M3','Link each vector to the passage, standard number, edition and original file.'),
    ('Retrieval','Jieba and BM25','Preserve identifiers and units, restrict the search scope and combine lexical and vector scores.'),
    ('Generation','DeepSeek Flash','Build a prompt from eligible passages and check the cited excerpts before display.'),
    ('Verification','Streamlit','Open the cited page, present clarification choices and flag suspect values or symbols.'),
    ('Evaluation','Python and JSONL','Record ranked passages, model usage and failures. Link retries to their first attempts.')
],left=(0,1,2),sz=21,lh=265))
sec.append(deepcopy(spacer))
sub('How the system handles a change of wording')
body('A reader asks how to tighten a bolt (“螺栓怎么拧紧？”). Jieba splits the question into 螺栓 (bolt), 怎么 (how) and 拧紧 (tighten). Clause 3.4 in Fig. 1 uses “apply torque”. BM25 can match the noun directly. Dense retrieval compares the question vector with the stored passage vectors to account for different wording.')
body('The Evidence Gate measures lexical coverage using distinct content words. It excludes “how”, leaving two terms. A passage containing “bolt” but not “tighten” therefore scores 1/2. That is enough to pass the lexical threshold, even if the passage concerns a different test.')
sub('Keeping the demonstration separate from the experiment')
body('On 29 December the local retrieval settings and system prompt matched the November archive. The display checks had since changed. The main comparisons use the original first attempts, so a warning added in December cannot change an earlier score.')

# Benchmark and controls.
edit(6,2,'The development set contains 16 answerable and four unanswerable questions. The test set contains 64 and 16 respectively. It covers terms, clauses, editions and follow-ups. Related questions stayed together. The six development groups and 50 test groups shared no identifiers.')
edit(6,3,'Dense weights of 0.25, 0.50 and 0.75 tied on development Recall@5 and MRR@5. The specified tie rule selected 0.50. Among 12 threshold pairs, the highest mean passage F1 was 0.325. The selected gate accepts term coverage of at least 0.20 or raw cosine similarity of at least 0.50 when available.')
edit(6,4,'Controlled comparisons')
edit(6,5,'Table 3.  ','Settings applied to the same 80 test questions in November.')
replace_table(6, table([50,75,109,146],[
    ('Setting','Ranking','Edition filter','Gate signals'),
    ('B1','BM25','Family and year','Term coverage only'),
    ('B2','Dense','Family and year','Coverage or cosine'),
    ('B3','Hybrid','Family and year','Coverage or cosine'),
    ('A1','Hybrid','Family only','Coverage or cosine'),
    ('A2','Hybrid','Family and year','Gate disabled')
]))
edit(6,7,'B1 has no vector score. In B2 and B3, respectively, 105 and 33 passage selections passed on cosine similarity alone. Retrieval metrics use the rankings before screening. Answer quality reflects the full configuration, including this difference in screening.')
anchor=paras[6][7]._p
anchor.addnext(para(paras[6][2],'A1 removes year restrictions and edition availability checks but retains the standard family. A2 disables only the gate. The prompt, citation checks and error handling remain in place.',line=300,after=80))
edit(6,8,'The 12 November freeze fixed the questions, prompts and settings. All 400 first attempts count, including nine citation failures. Nine retries are separate. The Hybrid retry for Q007 returned an answer, while Q059 failed citation checking again.')
edit(6,10,'The proposal specified manual scoring. The same AI assistant drafted the questions and assigned initial grades with configuration names hidden. Shared bias remains possible. All answer grades in this report are provisional.')
edit(6,11,'Only attempts with identical questions, answers, claims, ordered evidence and response status shared a grade. Of 296 records, 240 represent one attempt each and 56 represent the remaining 160. Each configuration retains its 80 first attempts.')
for i in (2,3,7,8,10,11):
    setspace(paras[6][i]._p,302,86)

# Retrieval and generation use different denominators.
edit(7,2,'Hybrid averages BM25 and cosine scores after scaling each to 0–1 across eligible passages. Recall@5 measures reference evidence found in the first five passages. MRR@5 rewards placing the first match nearer the top.')
edit(7,3,'Table 4.  ','November results. Answer correctness is provisional.')
replace_table(7,table([79,67,66,85,83],performance,sz=21,lh=275))
edit(7,5,'Hybrid ranked between BM25 and Dense on recall.  ','The three quality metrics use 64 answerable questions. BM25, Dense and Hybrid found the reference passage on 62, 49 and 61 questions respectively. Median end-to-end times cover all 80 first attempts per setting, including early stops and failures.')
edit(7,6,'Hybrid gained 18.75 percentage points over Dense in Recall@5 (95% interval +6.90 to +32.00) and trailed BM25 by 1.56 points (−4.35 to 0.00). The paired bootstrap used 2,000 resamples of 50 question groups. Hybrid met the 80% recall and correctness targets. Its citations supported 140 of 141 claims, above the 90% target in the preliminary grading.')
edit(7,8,'Both B3 and A1 recorded 0/68 wrong-edition answers.  ','Of the 68 requests, 64 specified an available edition. For the four missing editions, B3 stopped before search and A1 declined after generation was requested. Each family had just one edition in the main index.')
edit(7,9,'A separate BM25 search used excerpts from the 2010 and 2020 editions of TB/T 2073 and TB/T 2074. Filtering raised first-place matches from 13/16 to 16/16. This supports an effect on retrieval for these excerpts. The effect on generated answers remains unresolved.')
edit(7,11,'The gate reduced generation calls from 74 to 70. With screening on (B3) or off (A2), one answer in 80 lacked support. Both settings handled 14/16 unanswerable questions correctly and falsely refused 0/64 answerable questions.')
edit(7,12,'The gate met the refusal targets.  ','The unsupported-answer rate did not fall. Q050 on the next page shows why matching words and quantities can still lead to a wrong answer.')
for i in (2,5,6,8,9,11,12):
    setspace(paras[7][i]._p,300,85)

# Extension. The two denominators here are attempts and chat calls, not unique items.
edit(9,1,'Supplementary experiments in December')
edit(9,2,'The December study compared Flash alone (D0) with the revised Hybrid system (B3). The workflows differed in prompts, source access and checks.')
a = paras[9][2]._p
for element in [
    para(paras[6][5],'Table 5.  ','December attempts and generation calls by experiment.'),
    table([110,145,69,56],blocks,left=(0,1),sz=20,lh=246,total=True),
    deepcopy(spacer),
    para(paras[9][5],'In 52 attempts the system stopped before generation. It requested clarification 22 times, reported 18 missing editions and found insufficient evidence 12 times.',line=285,after=64)]:
    a.addnext(element)
    a=element
edit(9,4,'Fig. 7.  ','Q003 replay. Direct answer on the left and cited answer on the right.')
edit(9,5,'The direct reply mentions a holding time. Clause 3.4 in Fig. 1 gives no duration. This detail would require separate evidence.')
edit(9,6,'Table 6.  ','Provisional results on answerable questions only.')
edit(9,8,'The last column requires a correct answer with support for every claim. New questions cover different facts in the same library. November results are separate.')
paras[9][9]._p.getparent().remove(paras[9][9]._p)
edit(9,10,'In five runs on 20 questions, B3 consistently earned full credit on 18 and never on two.')
edit(9,11,'Seven of eight misleading passages would pass the gate. Given only the misleading passage, Flash declined appropriately in all eight cases.')
for i in (2,5,8,10,11):
    setspace(paras[9][i]._p,291,65)
for i in (4,6):
    setspace(paras[9][i]._p,253,62)

# A review schedule grounded in the local student queue. No prefilled signatures.
edit(10,2,'Week 18.  ','I will check the 20 development questions and start with a pilot of five test questions and 16 grading records. I will record the time per case and review the rubric against the original clauses before proceeding.')
edit(10,3,'By Week 20.  ','I will review the remaining 75 questions and 280 records in three batches of 94, 89 and 97 records. I will hide configuration names and previous grades, retain disagreements and recalculate the results. This is a retrospective check by one reader who has seen the aggregate results.')
edit(10,4,'Week 21.  ','I will finish the report and record a demonstration covering a cited answer, a missing edition and a symbol warning before the planned break in Weeks 22–23.')
edit(10,5,'Week 24.  ','I will test the documented installation and check the report, software, evaluation records, Portfolio and video before submission.')
edit(11,2,'Question coverage.  ','The 64 answerable questions use five PDFs and specify a standard and year, 52 directly and 12 through previous turns. On 12 selected questions without identifiers, BM25, Dense and Hybrid found 2, 8 and 9 target passages respectively. The standards also differed, so wording alone cannot explain the change.')
edit(11,3,'Edition coverage.  ','Older scans lack searchable text. Until usable, authorised copies are available, I will restrict the two-edition findings to the verified excerpts.')
edit(11,4,'Display warnings.  ','The December check flagged 12 of 64 saved Hybrid replies, including nine provisionally correct answers. Those 64 replies included two partial answers to unanswerable questions. I will check each flag against the PDF and separate extraction, generation and display errors. The tool is intended for study, not railway operations.')
for i in (10,11):
    for p in paras[i][2:]:
        setspace(p._p,301,82)

# Keep the original Annex 2 signature paragraph untouched at the template position.
rows[10].height=Pt(292)
rows[11].height=Pt(298.4)
doc.core_properties.title='西南交通大学-利兹学院毕业设计（论文）中期报告'
doc.core_properties.subject='基于大模型的接触网领域智能问答系统研究'
doc.core_properties.author='黄俊凯'
doc.core_properties.comments=''
OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
print(OUT)
