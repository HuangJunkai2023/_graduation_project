"""Rebuild the five-page school progress report from the preserved December Flash copy."""
from copy import deepcopy as copy
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

G=Path(__file__).resolve().parents[1]
INPUT=G.parents[1]/'iteration-20261226/expansion/school/5.2023115799_黄俊凯_中期检查报告.docx'
OUTPUT=G/'school'/INPUT.name
assert sha256(INPUT.read_bytes()).hexdigest()=='32012dc7ff6d2d74427dce68ceabc18daae572c9964a1147ccff8e3a21f606af'
doc=Document(INPUT)
ps=list(doc._element.iter(qn('w:p')))
def set_text(p,s):
    nodes=p.findall('.//'+qn('w:t'))
    assert len(nodes)==1
    nodes[0].text=s
def change(i,s):
    set_text(ps[i],s)
def space(p,line=None,after=90,before=0):
    fmt=p.find('./'+qn('w:pPr')+'/'+qn('w:spacing'))
    for k,v in [('after',after),('before',before),('line',line)]:
        if v is not None: fmt.set(qn('w:'+k),str(v))
def legend(p,number,words):
    a,b=p.findall('.//'+qn('w:t'))
    a.text=number+'.  '
    b.text=words
def remove(p):
    p.getparent().remove(p)
def lead(p,tag,words):
    run=p.find(qn('w:r'))
    set_text(p,words)
    first=copy(run)
    set_text(first,tag+'  ')
    bold=OxmlElement('w:b')
    first.find(qn('w:rPr')).insert(1,bold)
    run.addprevious(first)
def shot(before,image,width,alt):
    p=copy(ps[28])
    for run in p.findall(qn('w:r')):p.remove(run)
    space(p,after=20,before=35)
    before.addprevious(p)
    with ZipFile(G/'OCS_Midterm_Progress_EN.pptx') as z:
        pic=Paragraph(p,doc).add_run().add_picture(BytesIO(z.read('ppt/media/'+image+'.png')),width=Pt(width))
    pic._inline.docPr.set('descr',alt)
    pic._inline.find('.//'+qn('a:blip')).append(OxmlElement('a:grayscl'))
    p.find(qn('w:r')).insert(0,copy(ps[28].find(qn('w:r')).find(qn('w:rPr'))))
def new_table(before,rows):
    tab=copy(doc.tables[0].rows[5].cells[0].tables[0]._tbl)
    before.addprevious(tab)
    widths=[87,209,84]
    for col,width in zip(tab.find(qn('w:tblGrid')),widths): col.set(qn('w:w'),str(width*20))
    tab.find(qn('w:tblPr')).find(qn('w:tblW')).set(qn('w:w'),str(sum(widths)*20))
    templates=tab.findall(qn('w:tr'))
    for row in templates:tab.remove(row)
    for i,fields in enumerate(rows):
        tr=copy(templates[min(i,1)])
        tab.append(tr)
        for j,(tc,width,val) in enumerate(zip(tr.findall(qn('w:tc')),widths,fields)):
            tc.find(qn('w:tcPr')).find(qn('w:tcW')).set(qn('w:w'),str(width*20))
            p=tc.find(qn('w:p'))
            set_text(p,val)
            if j==1: p.find(qn('w:pPr')).find(qn('w:jc')).set(qn('w:val'),'left')
            space(p,283,after=0)
    before.addprevious(copy(ps[60]))

# Preserve Annex 2's cover, official headings, merged cells and signature lines.
remove(ps[25])
change(26,'I built a system for consulting Chinese overhead contact system (OCS) standards. In Q003, the reader can verify both instructions in the cited clause.')
space(ps[26],302,65)
shot(ps[27],'003',366,'December Flash replay of Q003 with the cited answer and source link.')
shot(ps[27],'procedure',366,'Original wording of clause 3.4, TB/T 2074-2020, PDF page 6.')
caption=copy(ps[29])
legend(caption,'Fig. 1','Q003. Flash replay and source text, TB/T 2074-2020, clause 3.4, PDF page 6.')
space(caption,262,85)
ps[27].addprevious(caption)
change(27,'Q041 asks about tester accuracy. Dense and Hybrid found the same page, but ranked different clauses first.')
space(ps[27],300,30)
space(ps[28],after=15,before=30)
legend(ps[29],'Fig. 2','Q041. Top results from two searches of TB/T 2074-2020, PDF page 10.')
space(ps[29],260,75)
change(30,'The program read “±” as “士”. I added a check that flags symbol mismatches and directs readers to the PDF.')
space(ps[30],300,55)
remove(ps[31])
lead(ps[32],'Research questions.','Can hybrid search improve recall? Can edition filters reduce wrong-edition answers? Can screening reduce unsupported answers without excessive refusals?')
space(ps[32],300,0)

change(34,'Progress against the proposal')
change(35,'The proposal set Week 11 for indexing, Week 16 for integration and Week 17 for the experimental freeze. I built the index, integrated the application and froze the main experiment on 12 November 2026. Manual review is still pending.')
cap=copy(ps[47])
legend(cap,'Table 1','Progress as of 26 December 2026.')
ps[36].addprevious(cap)
new_table(ps[36],[
    ['Task','Evidence of progress','Status'],
    ['Indexing','25 standards, 3,341 passages and vectors','Complete'],
    ['Application','Search, cited answers and page viewer','Working'],
    ['Benchmark','20 development and 80 test questions','Drafted'],
    ['Main test','400 first attempts across five settings','Runs complete'],
    ['Further tests','744 runs in a separate December study','Runs complete'],
    ['Manual review','100 questions and 296 grading records','Pending']])
change(36,'I indexed 15 files, including a collection of 11 separately numbered parts. SQLite stores each passage with its edition and location. BGE-M3 supplies the search vectors. Readers can add files through Streamlit.')
change(37,'My retrieval-augmented generation (RAG) system checks the edition and screens the top five passages. If none passes the Evidence Gate, it stops. Otherwise, DeepSeek Flash answers from the selected text. Readers can verify citations in the original file. The tool is for document study and cannot authorise railway operations.')
change(38,'How I tested the system')
change(39,'The development set contained 16 answerable and four unanswerable questions. The test set contained 64 and 16 respectively. Related questions stayed together.')
change(40,'After selecting settings on the development set, I ran all 80 test questions with three search methods and two Hybrid variants, each disabling one check. I retained nine citation failures in the 400 first attempts and logged nine retries separately.')
change(41,'Verification and review status')
change(42,'All 252 software tests passed in both the original project and a clean environment on the same computer.')
change(43,'The same AI assistant drafted questions and graded answers with configuration names hidden. Only identical questions, answers, claims, ordered evidence and response states shared a grade. Of 296 grades, 240 covered one attempt each and 56 covered the other 160. Masking cannot remove shared bias, so grades remain provisional.')
for i in [35,36,37,39,40,42,43]:space(ps[i],311,90)

change(45,'RQ1. Which method retrieved the right passage?')
change(46,'BM25 scores matching words. Dense compares question and passage vectors by cosine similarity. Hybrid weights the two normalised scores equally because all three weights tied on the development set. Table 2 counts a hit when the reference passage ranked in the top five before screening in November.')
legend(ps[47],'Table 2','First attempts on 64 answerable questions. Answer grades are provisional.')
change(50,'Fully correct answer')
lead(ps[61],'Hybrid found 12 more target passages than Dense and one fewer than BM25.','The paired difference was +18.75 percentage points against Dense (95% interval +6.90 to +32.00) and −1.56 against BM25 (−4.35 to 0.00). I resampled 50 question groups 2,000 times, keeping each group’s results paired across methods.')
change(62,'Of the 61 Hybrid hits, 56 led to a fully correct answer. Five answers omitted facts, failed citation checks or confused devices. In Q008, a different passage supported a correct answer despite a missed reference. This accounts for the 57 correct answers.')
change(63,'RQ2. Did filtering by year reduce wrong-edition answers?')
lead(ps[64],'Neither setting produced a wrong-edition answer (0/68).','Of 68 requests, 64 specified an available edition and four requested a missing one. The filter stopped those four before search. With only the standard family filter (A1), the model declined all four. Each family had only one edition in the main collection.')
change(65,'In a separate BM25 test, I compared excerpts from the 2010 and 2020 editions of TB/T 2073 and TB/T 2074. Filtering raised first-place matches from 13/16 to 16/16. This tests clause retrieval only. The main test cannot establish whether filtering reduces wrong-edition answers.')
change(66,'RQ3. Did evidence screening reduce unsupported answers?')
change(67,'The gate kept a passage if term coverage reached 0.20 or raw cosine similarity reached 0.50. Disabling it (A2) left the prompt, citation checks and error handling unchanged.')
lead(ps[68],'The gate saved four model calls but did not reduce unsupported answers.','Both settings produced one unsupported answer in 80 attempts, handled 14/16 unanswerable questions appropriately and falsely refused 0/64. In Q050, all five passages passed, but the answer applied a requirement to the wrong device. Relevance alone cannot establish that a clause supports a claim.')
for i in [46,61,62,64,65,67,68]:space(ps[i],300,92)

change(70,'Review and submission milestones')
lead(ps[71],'Week 20.','I will check all 100 questions against the sources and rescore 296 records using the original rubric. I will hide configuration names and previous grades, retain disagreements and report how they change the results. I have seen the results, so this is a retrospective review by one reader.')
lead(ps[72],'Week 21.','I will revise the report and record the demonstration narration. I will show how to verify a citation and when a reader should check the original PDF.')
lead(ps[73],'Weeks 22–23.','I will review the December comparisons separately. The new checks flagged 12 of 64 saved Hybrid replies, including nine initially judged correct. Starting with Q041, I will check the PDF to see whether the error arose during extraction or generation.')
extra=copy(ps[71])
ps[73].addnext(extra)
set_text(extra.findall(qn('w:r'))[0],'Week 24.  ')
set_text(extra.findall(qn('w:r'))[1],'I will rerun the system checks, verify the figures against the records and check the final report, software and video before submission.')
for p in [ps[71],ps[72],ps[73],extra]:space(p,301,90)
change(75,'Limits of the current evidence')
lead(ps[76],'Question coverage.','The 64 answerable questions draw on five PDFs. All specify the standard and year, 52 directly and 12 through prior turns. On 12 selected queries without identifiers, BM25, Dense and Hybrid found 2, 8 and 9 target passages respectively. These selected examples test retrieval only. I cannot assume that the ranking on questions with identifiers will hold for everyday queries.')
lead(ps[77],'Edition coverage.','Older scans lack searchable text. Until I obtain usable copies with permission, I will limit the two-edition comparison to verified excerpts.')
lead(ps[78],'Interpreting the December results.','On the same 64 answerable questions, Flash alone gave six complete answers. The revised Hybrid system gave 52, of which 48 had support for every claim. The prompts and checks also differed, so the comparison measures the whole workflow. These preliminary scores are separate from the November results in Table 2.')
for i in [76,77,78]:space(ps[i],305,94)
OUTPUT.parent.mkdir(exist_ok=True)
doc.save(OUTPUT)
print(OUTPUT)
