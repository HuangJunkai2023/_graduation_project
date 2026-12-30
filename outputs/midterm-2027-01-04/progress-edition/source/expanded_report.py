"""Extend the reviewed SWJTU Annex 2 with editable results and archived Streamlit captures."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import csv
import json

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

G = Path(__file__).resolve().parents[1]
ROOT = G.parents[2]
EXP = ROOT / 'outputs/iteration-20261226/expansion'
ARCHIVE = ROOT / 'outputs/research/closing-experiment'
BASE = G / 'supervisor-review/5.2023115799_黄俊凯_中期检查报告.docx'
OUT = G / 'supervisor-extended' / BASE.name
assert sha256(BASE.read_bytes()).hexdigest() == 'eb348113460aa529d5e317c938b10edf35fbd66aedf9549da6df765aae7f0bba'
def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(name):
    with (EXP/'tables'/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit():
    assert read_json(ARCHIVE/'formal_execution.json')['total_slots'] == 400
    assert read_json(ARCHIVE/'recovery_execution.json')['total_slots'] == 9
    assert read_json(ARCHIVE/'calibration.json')['selected'] == {
        'vector_weight': .5, 'min_coverage': .2, 'min_cosine': .5}
    grade = read_json(G.parent/'validation/grading_audit.json')
    assert (grade['first_attempts'], grade['verified_masked_tasks'], grade['shared_groups']) == (400,296,56)
    assert read_json(EXP/'reproduce/clean-install.json')['tests'] == 252
    results = read_json(EXP/'receipts/all.json')
    assert (results['slots'],results['calls']) == (744,692)
    paired = read_json(G.parent/'validation/item_checks.json')['retrieval_pairs']['B2']
    assert (paired['both'],len(paired['hybrid_only']),len(paired['other_only'])) == (48,13,1)
    repeats = [r for r in records('repeat.csv') if r['arm']=='B3']
    assert len(repeats)==20 and sum(r['correct_5']=='5' for r in repeats)==18
    assert sum(r['correct_5']=='0' for r in repeats)==2
    foils = [r for r in records('fixed_evidence.csv') if r['condition']=='foil']
    assert len(foils)==8 and sum(r['would_pass']=='True' for r in foils)==7
    assert all(r['appropriate_decline']=='True' for r in foils)
    rows = {(r['population'],r['arm']):r for r in records('breakdown.csv') if r['level']=='all'}
    for group,count,direct,system,supported in [('original',64,6,52,48),('transfer',32,3,28,27)]:
        a, b = rows[group,'D0'], rows[group,'B3']
        assert int(a['answerable']) == int(b['answerable']) == count
        assert (int(a['correct']),int(b['correct']),int(b['complete_supported'])) == (direct,system,supported)


audit()
doc = Document(BASE)
form = doc.tables[0]
rows = list(form.rows)
cells = [row.cells[0] for row in rows]
overview, progress, results, remaining, issues = [cell.paragraphs for cell in cells[3:]]
header, heading, body = [deepcopy(p._p) for p in results[:3]]
caption = deepcopy(results[3]._p)
figure = deepcopy(overview[2]._p)
table_template = deepcopy(cells[4].tables[0]._tbl)
spacer = deepcopy(progress[4]._p)


def replace(p, *parts):
    nodes = list(p.iter(qn('w:t')))
    assert len(nodes) == len(parts)
    for t, val in zip(nodes,parts):
        t.text = val


def add(cell, style, *parts, after=None, line=None):
    p = deepcopy(style)
    replace(p,*parts)
    sp = p.find(qn('w:pPr')).find(qn('w:spacing'))
    if after is not None:
        sp.set(qn('w:after'),str(after))
    if line is not None:
        sp.set(qn('w:line'),str(line))
    cell.append(p)
    return p


def section(cell, title):
    add(cell, heading, title, after=70)


def prose(cell, text, line=309, after=100):
    add(cell, body, text, line=line, after=after)


def continued(before, title):
    row = deepcopy(rows[5]._tr)
    cell = row.find(qn('w:tc'))
    for elem in list(cell):
        if elem.tag != qn('w:tcPr'):
            cell.remove(elem)
    before._tr.addprevious(row)
    add(cell,header,title)
    return cell


def photo(cell, data, width, alt):
    p = deepcopy(figure)
    for run in p.findall(qn('w:r')):
        p.remove(run)
    cell.append(p)
    shot = Paragraph(p,doc).add_run()
    shot.font.size = Pt(3.5)
    inline = shot.add_picture(BytesIO(data),width=Pt(width))._inline
    inline.docPr.set('descr',alt)
    blip = inline.find('.//'+qn('a:blip'))
    blip.append(deepcopy(figure.find('.//'+qn('a:grayscl'))))


def legend(cell, num, detail):
    add(cell,caption,'Fig. '+str(num)+'.  ',detail,after=122)


def data_table(cell, title, detail, widths, data):
    add(cell,caption,title+'  ',detail,after=60)
    tab = deepcopy(table_template)
    grid = tab.find(qn('w:tblGrid'))
    gridcell = deepcopy(grid[0])
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = deepcopy(gridcell)
        col.set(qn('w:w'), str(width*20))
        grid.append(col)
    assert sum(widths)==380
    sample = tab.findall(qn('w:tr'))
    for tr in sample:
        tab.remove(tr)
    for i, values in enumerate(data):
        assert len(values)==len(widths)
        tr = deepcopy(sample[min(i,1)])
        tcs = tr.findall(qn('w:tc'))
        for tc in tcs:
            tr.remove(tc)
        for j,(width,value) in enumerate(zip(widths,values)):
            tc = deepcopy(tcs[0 if j==0 else -1])
            tc.find(qn('w:tcPr')).find(qn('w:tcW')).set(qn('w:w'),str(width*20))
            replace(tc,value)
            tr.append(tc)
        tab.append(tr)
    cell.append(tab)
    cell.append(deepcopy(spacer))


with ZipFile(G/'OCS_Midterm_Progress_EN.pptx') as source:
    media = {k:source.read('ppt/media/'+k+'.png') for k in
             ('library','instrument','shift','lift_title','lift')}
capture = G/'source/flash_pair_003.png'
case = G/'source/flash_case_041.png'
assert sha256(case.read_bytes()).hexdigest() == '9e75edd97053056d955b0503931d64d56183ef27c63ff25266843b64bcd7169a'

# The outer table retains the official cover, checkboxes, merged cells and signature line.
c = cells[4]._tc
for par in progress[5:]:
    c.remove(par._p)
section(c,'From source files to a searchable library')
prose(c,'Screening 1,051 files yielded 138 candidates and 27 eligible editions. The index covers 25 standards from 15 files. One volume contains 11 separately numbered parts.')
photo(c,media['library'],368,'The document management tab shows 25 documents, 3,341 passages and 3,341 vectors.')
legend(c,3,'Streamlit library with 25 standards, 3,341 passages and 3,341 vectors.')
prose(c,'SQLite links each passage and BGE-M3 vector to a standard, edition and source location. PDF citations use file pages because printed numbering can restart in a collection. Word citations identify a paragraph or table.')
section(c,'Integration checks')
prose(c,'In a browser test on 23 December, a reader asked for “the minimum length” after discussing two standards. The application asked which standard to use. After selection, no passage passed the relevance check. The system stopped before calling the model.')
prose(c,'All 252 software tests passed in a clean environment on the same computer. Human review of the answers against the original standards remains outstanding.')

# Open the completed research section with the implementation, then present its evaluation.
from pipeline_figure import pipeline
c = continued(rows[5],'三、毕业设计（论文）已完成的研究部分')
section(c,'Implemented question-answering pipeline')
prose(c,'Figure 4 shows the two stages of the working system. The application indexes each standard on import and searches the stored passages at query time. Dashed boxes show when it asks for clarification or stops.',after=60)
pipeline(c)
legend(c,4,'Implemented workflow with edition checking and the Evidence Gate enabled.')
section(c,'Tracing a question through the system')
prose(c,'For the bolt test in Fig. 1, the reader specified TB/T 2074-2020. Hybrid search returned five passages and all five passed the gate. DeepSeek Flash cited the definition in clause 3.4. Opening the citation took the reader to PDF page 6.',after=65)
prose(c,'The Evidence Gate decides which passages can reach the model. The December application also checks the draft before display. A warning at this later stage can therefore appear even when all five passages passed the gate.',after=45)

# An additional row for each continuation keeps the form boundaries and the original order.
c = continued(rows[5],'三、毕业设计（论文）已完成的研究部分（续）')
section(c,'Benchmark design and selection of settings')
prose(c,'The 100 questions cover definitions, clauses, editions and follow-up exchanges. The development set contains 16 answerable and four unanswerable questions. The test set contains 64 and 16 respectively. A check on 29 December found no shared group identifiers between the six development groups and the 50 test groups.')
prose(c,'Only development questions informed parameter selection. Dense weights of 0.25, 0.50 and 0.75 all ranked a reference passage first on the 16 answerable questions. The tie rule selected 0.50. Of 12 threshold pairs, the highest mean passage F1 was 0.325, with term coverage of at least 0.20 or raw cosine similarity of at least 0.50.')
section(c,'What each comparison isolates')
data_table(c,'Table 2.','Five configurations used on the same 80 test questions.',[70,115,109,86],[
    ('Setting','Ranking','Edition filter','Evidence Gate'),
    ('B1','BM25','Family and year','On'),
    ('B2','Dense','Family and year','On'),
    ('B3','Hybrid','Family and year','On'),
    ('A1','Hybrid','Family only','On'),
    ('A2','Hybrid','Family and year','Off')])
prose(c,'B1–B3 change how passages are ranked. A1 removes the year and edition availability checks but still restricts the standard family. A2 bypasses the gate. It retains the prompt, citation checks and error handling. When evidence reaches DeepSeek Flash, it drafts an answer with source references. The application checks the citations and lets the reader open the original page.')
prose(c,'The experiment was frozen on 12 November. The 400 first attempts include nine citation failures. Nine retries were kept separate. For example, the Hybrid retry for Q007 returned an answer, while Q059 failed citation checking again. Replacing either first attempt would change what the experiment measures.')
section(c,'Scoring and traceability')
prose(c,'The proposal specified manual scoring. The same AI assistant drafted the questions and assigned preliminary grades with configuration names hidden. This leaves a risk of shared bias. The grades remain provisional until human review.')
prose(c,'Attempts shared a grade only when the question, answer, claims, ordered evidence and response status matched. Of 296 grading records, 240 covered one attempt each and 56 covered the remaining 160. All 400 attempts retain their original weight.')

replace(results[0]._p,'三、毕业设计（论文）已完成的研究部分（续）')
replace(results[2]._p,'BM25 scores word matches after Jieba segmentation. Dense compares BGE-M3 vectors by cosine similarity. Hybrid averages the two scores after scaling each to the range 0–1 for the query. A hit requires a reference passage in the top five before screening.')
replace(results[3]._p,'Table 3.  ','November results for 64 answerable questions. Answer grades are provisional.')
replace(results[5]._p,'Hybrid ranked between BM25 and Dense.  ','In the pairwise comparison with Dense, both methods succeeded on 48 questions. Hybrid alone found the passage for 13 and Dense alone for one. The net difference in Recall@5 was +18.75 percentage points (95% interval +6.90 to +32.00). Against BM25 it was −1.56 points (−4.35 to 0.00). The paired bootstrap used 2,000 resamples of 50 question groups.')
replace(results[11]._p,'The gate screens up to five retrieved passages before generation. B3 stops when none qualifies. Under A2 the same screening step is disabled.')
replace(results[12]._p,'Screening reduced model calls from 74 to 70.  ','Each setting produced one unsupported answer in 80 attempts and handled 14/16 unanswerable questions correctly. Neither falsely refused an answerable question (0/64). The gate met the planned refusal targets, but the observed unsupported-answer rate did not fall. Q050 explains why a relevant passage can still support the wrong conclusion.')

c = continued(rows[6],'三、毕业设计（论文）已完成的研究部分（续）')
section(c,'Error analysis against the original standards')
prose(c,'Two questions illustrate why a reader needs access to the original page. In one case the right clause was found but the text lost a mathematical symbol. In the other, the answer combined two genuine requirements that apply to different devices.')
section(c,'Q041. A correct answer can trigger a warning')
photo(c,media['instrument'],365,'The original standard prints the plus-or-minus sign before 3%.')
photo(c,case.read_bytes(),365,'A Flash replay withholds the answer and directs the reader to verify the symbol on the page.')
legend(c,5,'TB/T 2074-2020, clause 5.6.2, and the December warning for Q041.')
prose(c,'The original page says “better than ±3%”. The extracted text contained the Chinese character “士” in place of “±”. The November answer preserved the correct sign. A later display check flagged the mismatch when applied to the saved reply, without making another model call.')
prose(c,'This check runs after generation. It can direct readers back to the source, but it can also hide a correct answer. It is separate from the Evidence Gate evaluated in RQ3.')
section(c,'Q050. The same number refers to two different devices')
photo(c,media['shift'],335,'Clause 4.10.5 sets a minimum of 600 mm on each side.')
photo(c,media['lift_title'],105,'Clause 4.10.11 concerns a lifting and shifting device.')
photo(c,media['lift'],375,'Clause 4.10.11.2 uses a strict inequality for the other device.')
legend(c,6,'TB/T 2180-2018. The two limits apply to different devices.')
prose(c,'Q050 asks about the wire shifting device in clause 4.10.5. Its required range is at least 600 mm on each side. The reply also quoted a limit of more than 600 mm for the lifting and shifting device in clause 4.10.11.2. Exactly 600 mm satisfies the first comparison and fails the second. Applying both to one device changes the meaning.')
prose(c,'All five retrieved passages passed the gate. The same unsupported statement appeared with screening on and off. A check for a matching number and unit would miss this error. For each numerical answer, I will record which device the clause names, whether the limit includes the boundary and which operating conditions apply.')

c = continued(rows[6],'三、毕业设计（论文）已完成的研究部分（续）')
section(c,'Supplementary evaluation in December')
prose(c,'The December study recorded 744 attempts and 692 model calls. It compared direct answers from DeepSeek Flash (D0) with the revised Hybrid system (B3). Different prompts, source access and checks make this a comparison of complete workflows.')
photo(c,capture.read_bytes(),373,'Offline replay of the two archived answers to Q003. The left answer adds a holding period. The right answer cites the definition.')
legend(c,7,'Q003 replay. Direct answer on the left and cited system answer on the right.')
prose(c,'The direct answer mentions holding the torque for a specified time. Clause 3.4 in Fig. 1 does not state a holding time. The reader would need another clause to verify that detail. The system answer links the loading instruction and inspection criteria to the definition.')
data_table(c,'Table 4.','Provisional results on answerable questions in the December study.',[103,81,82,114],[
    ('Question set','D0 correct','B3 correct','B3 fully supported'),
    ('Original set','6/64','52/64','48/64'),
    ('New questions','3/32','28/32','27/32')])
prose(c,'The last column counts fully correct answers for which every claim had citation support. The 32 new answerable questions concern different facts in the same library. They test transfer within the collection. The November scores in Table 3 remain separate.')
section(c,'Repeatability and misleading passages')
prose(c,'Across five runs on 20 selected questions, B3 answered 18 correctly every time. The other two never received full credit. Repetition exposed persistent failures without increasing the number of distinct questions.')
prose(c,'In a separate test, eight passages resembled the requested evidence but omitted the required fact. Seven would pass the relevance thresholds. When given only the misleading passage, the model declined appropriately in all eight cases. This small test distinguishes the screening rule from the model’s decision to answer.')

replace(issues[4]._p,'Cost of a display warning.  ','The December check flagged 12 of 64 saved Hybrid replies, including nine provisionally correct answers. I will inspect each flagged reply against the original page and classify errors in extraction, generation and display separately. These 64 replies include two partial answers to unanswerable questions. They differ from the 64 answerable test questions in Table 3. The system is intended for document study, not operational decisions.')
replace(remaining[4]._p,'Week 21.  ','I will reconcile the results tables with the archived attempts and finish the report and demonstration before the planned break in Weeks 22–23. The demonstration will cover a cited answer, a missing edition and the Q041 warning.')
OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
print(OUT)
