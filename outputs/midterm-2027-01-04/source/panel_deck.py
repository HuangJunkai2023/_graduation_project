"""Rebuild the panel revision from the last reviewed Git object, using the native PowerPoint package."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
import subprocess
from collections import Counter
import csv
import json
import re
import sys
import os
import shutil
from hashlib import sha256
import pymupdf as fitz
from lxml import etree as E

from panel_copy import ROWS, PLAN, script
from panel_objects import Page, edit_chart, revise_notes, xml, el, A, P, NS, BLUE, NAVY, GREY, RULE, WHITE, TEAL, MINT, RUST, SKY, SAND, LIGHT, EMPH

S=Path(__file__).resolve().parent
O=S.parent
ROOT=O.parents[1]
QA=ROOT/'project/qa_system'
D=ROOT/'outputs/iteration-20261226'
PRIVATE=QA/'runtime/iteration-20261226/panel'
R=QA/'runtime/research'
M=O.parent/'midterm-v2/research'
BASE=ROOT/'docs/OCS_Midterm_Defense_EN'
ORIGINAL='c92c960:docs/OCS_Midterm_Defense_EN.pptx'
HASH='1550eb53f954d44b48b253076114382135769367301705c0dafe27768c796794'
MODES=('B1','B2','B3','A1','A2')
METRICS=('recall_at_5','answer_correctness','citation_support','wrong_edition_rate','refusal_recall','false_refusal','unsupported_answer_incidence')
DESCRIPTIONS=('Recall@5','Correct answers','Citation support','Wrong edition','Refusal recall','False refusals','Unsupported answers')


# The year column is a worked example of a request, not a restriction on all 80 questions.
CONFIG_TABLE=[
    ["Test group","How I rank passages","If asked for the 2020 edition","What goes to Flash?"],
    ["B1   BM25","Keyword matches","2020 edition only","Likely matches only"],
    ["B2   Dense","Similarity in meaning","2020 edition only","Likely matches only"],
    ["B3   Hybrid","Both scores","2020 edition only","Likely matches only"],
    ["A1   Hybrid","Both scores","Same standard, any year","Likely matches only"],
    ["A2   Hybrid","Both scores","2020 edition only","All retrieved passages"],
]
METHOD_TABLE=[
    ["Method","How I score each passage","First result for Q041"],
    ["BM25","Jieba splits text into words. Rarer matches add more to the score.","Tester accuracy (%)"],
    ["Dense","I compare BGE-M3 question and passage vectors by cosine similarity.","Torque tolerance (N·m)"],
    ["Hybrid","I scale both scores to 0–1, then average them for each passage.","Tester accuracy (%)"],
]
SCORE_TABLE=[
    ["Passage","BM25 (B)","Dense (D)","Hybrid"],
    ["Accuracy","1.000","0.746","0.873"],
    ["Tolerance","0.717","1.000","0.859"],
]


def check_method_example(manifest,rows):
    """Tie the on-screen switches and worked example to the actual first attempts."""
    assert manifest["config"]["embedding_model"]=="BAAI/bge-m3" and manifest["config"]["top_k"]==5
    expected=[("bm25",True,True),("dense",True,True),("hybrid",True,True),
              ("hybrid",False,True),("hybrid",True,False)]
    keys=("mode","edition_filter","evidence_check")
    for arm,settings,row in zip(MODES,expected,CONFIG_TABLE[1:]):
        assert tuple(manifest["configurations"][arm][k] for k in keys)==settings
        assert row[0].lower().split()==[arm.lower(),settings[0]]
        assert (row[2]=="2020 edition only",row[3]=="Likely matches only")==settings[1:]
        assert all(tuple(rec["result"][k] for k in keys)==settings for rec in rows[arm])
    sample=[rows[k][40] for k in MODES[:3]]
    assert all(x["question_id"]=="test-041" and "2074-2020" in x["result"]["question"] for x in sample)
    keywords,dense,hybrid=[x["result"]["retrieved_sources"] for x in sample]
    assert [int(x["metrics"]["recall_at_5"]) for x in sample]==[1,0,1]
    assert keywords[0]["id"]==hybrid[0]["id"] and dense[0]["id"]==hybrid[1]["id"]
    assert "精度" in hybrid[0]["text"] and "士3%" in hybrid[0]["text"]
    assert "扭矩允许误差" in hybrid[1]["text"] and "N·m" in hybrid[1]["text"]
    for passage,shown in zip(hybrid[:2],SCORE_TABLE[1:]):
        values=[passage[key] for key in ["bm25_normalized","dense_normalized","score"]]
        assert abs(sum(values[:2])/2-values[2])<1e-10
        assert [f"{v:.3f}" for v in values]==shown[1:]
    for name in ("ocs_qa/preprocessing.py","ocs_qa/retrieval.py","ocs_qa/resources/domain_words.txt"):
        assert manifest["code_sha256"][name]==sha256((QA/name).read_bytes()).hexdigest(),name


def read(f):
    return Path(f).read_text(encoding='utf-8-sig')


def load(f):
    return json.loads(read(f))


def jsonl(f):
    return [json.loads(line) for line in read(f).splitlines() if line.strip()]


def save(f,word):
    Path(f).write_text(word,encoding='utf8',newline='\n')


def check_sources():
    primary=load(O.parent/'research/closing-experiment/measured_results.json')
    grade=load(O/'validation/grading_audit.json')
    assert grade["freeze"]==primary["freeze_sha256"] and grade['grade_hash']==primary['grades_sha256']
    assert grade['groups_by_number_of_attempts']=={'1':240,'2':16,'3':34,'4':4,'5':2}
    assert grade['verified_masked_tasks']==296 and grade['first_attempts']==400
    assert primary['review_methods']=={'assistant_source_review':296}
    config=primary['configurations']
    m=load(R/'freezes/closing-v1/manifest.json')
    assert m["config"]["chat_model"]=="deepseek-flash"
    sel=load(R/'freezes/closing-v1/calibration.json')
    assert sel["selected"]=={'vector_weight':.50,'min_coverage':.20,'min_cosine':.50}
    assert sel["review_methods"]=={"assistant_source_review":152}
    split=Counter((q['split'],q['answerable']) for q in jsonl(R/'freezes/closing-v1/questions.jsonl'))
    assert split=={('dev',True):16,('dev',False):4,('test',True):64,('test',False):16}
    rows={k:jsonl(R/f'results/{k}.jsonl') for k in MODES}
    assert all(len(v)==80 and all(r['freeze_sha256']==grade['freeze'] for r in v) for v in rows.values())
    check_method_example(m,rows)
    b3=rows['B3']
    assert all(r['requested_standard'] and r['requested_edition'] for r in b3 if r['answerable'])
    addressed=[r for r in b3 if r['answerable']]
    assert len({r['requested_standard'] for r in addressed})==5
    assert sum(bool(r['question_snapshot']['history']) for r in addressed)==12
    trial=load(D/'checks/replay-population.json')['counts']['B3']
    assert (trial['displayed'],trial['displayed_answerable'],trial['withheld'],trial['withheld_previously_correct'])==(64,62,12,9)
    flags=list(csv.DictReader(read(D/'tables/display-population.csv').splitlines()))
    assert [(r['diagnostic'],r['display_hold'],r['provisional_correct_before_hold']) for r in flags
            if r['arm']=='B3' and r['test_item']=='test-041']==[('uncertain_symbol','1','1')]
    assert Counter(r['diagnostic'] for r in flags if r['arm']=='B3' and r['display_hold']=='1')=={
        'uncertain_symbol':7,'measure_mismatch':3,'range_mismatch':1,'device_context':1}
    calls={k:{r['question_id'] for r in rows[k] if r['result']['usage']} for k in ('A1','A2','B3')}
    for k,nums in [('A1',range(65,69)),('A2',range(72,76))]:
        assert calls[k] > calls['B3']
        assert calls[k]-calls['B3']=={f'test-{n:03}' for n in nums}
    assert all(r['edition_stratum']=='not_applicable' and not r['requested_edition']
               and len(r['result']['retrieved_sources'])==5 for r in b3[71:75])
    assert all(not r['result']['retrieved_sources'] for r in b3[64:68])
    assert all(r['result']['status']=='insufficient_evidence' for r in rows['A1'][64:68])
    assert sum(r['result']['status']=='invalid_citation' for k in MODES for r in rows[k])==9
    missing=[[r for r in rows[k] if r['edition_stratum']=='missing'] for k in ('B3','A1')]
    assert len(missing[0])==len(missing[1])==4
    assert all(r['result']['status']=='missing_edition' for r in missing[0])
    assert all(r['result']['status'] not in ('answered','partial','missing_edition') for r in missing[1])
    assert all((config[k]['wrong_edition_rate']['numerator'],config[k]['wrong_edition_rate']['denominator'])==(0,68)
               for k in ('B3','A1'))
    b1=[s for r in rows['B1'] for s in r['result'].get('retrieved_sources',[])]
    assert len(b1)==370 and all(s.get('vector_score') is None for s in b1)
    f=load(O/'validation/item_checks.json')
    for k in ('B3','A2'):
        gate=f['fixed_rank_gate_replay']['arms'][k]
        assert (gate['answerable']['on'],gate['unanswerable']['on'],gate['unanswerable']['off'])==(320,28,50)
        assert f['scope'][k]['unsupported']==['test-050']
    assert b3[49]['result']['answer']==rows['A2'][49]['result']['answer']
    assert len(b3[49]['result']['sources'])==5
    assert all(t in b3[49]['result']['answer'] for t in ['不应小于左右各600 mm','应大于600 mm'])
    assert '优于±3%' in b3[40]['result']['answer']
    assert '士3%' in ''.join(s['text'] for s in b3[40]['result']['retrieved_sources'])
    assert b3[40]['metrics']['recall_at_5'] and not rows['B2'][40]['metrics']['recall_at_5']
    extra=load(D/'checks/analysis.json')
    assert [extra['generated_slots'][k] for k in ('B3','A1','A2')]==[70,74,74]
    assert extra['paired_inputs']['A2']['equal_reconstructed_inputs']==67 and extra['paired_inputs']['A2']['unequal_display']==27
    details=load(M/'clause_result.json')
    comp=details['identifier_prefix']
    assert [comp['total'][k]['target'] for k in ('off','on')]==[13,16]
    assert {r["year_filter"]:r["first"] for r in comp['rows'] if r['question']=='E2020'}=={False:'E2010',True:'E2020'}
    assert [details['body_only']['total'][k]['target'] for k in ('off','on')]==[8,16]
    assert details['body_only']['total']['off']['tied']==8
    ranked=list(csv.DictReader(read(D/'tables/rankings.csv').splitlines()))
    assert len({v['standard'] for v in ranked})==4
    assert not {v['standard'] for v in ranked} & {r['requested_standard'] for r in addressed}
    diag=[]
    for s,wording in [('named','technical'),('named','plain'),('open','technical'),('open','plain')]:
        subset=[r for r in ranked if r['scope']==s and r['style']==wording]
        assert len(subset)==len({r['fact_id'] for r in subset})==12
        diag.append([sum(row[key]!='miss' and 1<=int(row[key])<=5 for row in subset) for key in ('bm25','dense','hybrid')])
    assert diag==[[11,11,12],[6,8,10],[10,9,10],[2,8,9]]
    models=load(M/'paired_result.json')['summary']
    paired=[models[k] for k in ('deepseek-flash','deepseek-v4-pro')]
    assert all(sum(v['status'].values())==70 and v['n']==64 for v in paired)
    lat=[round(v['median_ms']/1000,2) for v in paired]
    match=[v["hits"] for v in paired]
    assert lat==[1.24,2.01] and match==[50,56]
    assert [int(config[k]['recall_at_5']['numerator']) for k in MODES[:3]]==[62,49,61]
    assert load(D/'checks/software.json')['current']['passed']==249
    assert len(load(D/'checks/browser.json')['checks'])==21
    return config,diag,lat,match,b3


def clips(pack,b3):
    for num,page,rect,file in [
            (3,6,(77,201,547,263),'procedure'),
            (41,10,(79,403,403,420),'instrument'),
            (50,8,(123,164,746,232),'shift'),
            (50,8,(128,1373,351,1403),'lift_title'),
            (50,8,(128,1464,924,1502),'lift')]:
        src=b3[num-1]['result']['sources'][0]
        path=Path(src['document']['path'])
        assert sha256(path.read_bytes()).hexdigest()==src['document_id']
        with fitz.open(path) as pdf:
            p=pdf[page-1]
            pix=p.get_pixmap(clip=fitz.Rect(rect),matrix=fitz.Matrix(3,3),alpha=False)
            pack['ppt/media/'+file+'.png']=pix.tobytes('png')


def figures(pack,config,diag,lat,match):
    cats=['BM25','Dense','Hybrid']
    hits=[int(config[k]['recall_at_5']['numerator']) for k in MODES[:3]]
    edit_chart(pack,1,'Reference hits in top five',cats,hits,64,'0"/64"',
               "November 2026 first attempts, measured_results.json, Recall@5. One hit at most per answerable question.")
    edit_chart(pack,5,'Reference hits in top five',cats,diag[3],12,'0"/12"',
               "December retrieval diagnostic, rankings.csv, open and plain. Twelve selected facts. No generation.",
               color=TEAL)
    edit_chart(pack,2,'First result matches request',['Filter off','Filter on'],[13,16],16,'0"/16"',
               "TB/T 2073 and 2074, 2010 and 2020. clause_result.json, identifier_prefix, target and n.",sz=18)
    edit_chart(pack,3,'Quotation matches',['Flash','V4 Pro'],match,64,'0"/64"',
               "Paired December replay, paired_result.json, hits out of 64 answerable questions.")
    edit_chart(pack,4,'Median time (seconds)',['Flash','V4 Pro'],lat,2.5,'0.00',
               "December paired replay, paired_result.json. Median generation time in ms divided by 1,000, rounded to two decimals.")


def front(pack,config,diag):
    slides=[]
    def page(i):
        slide=Page(pack,i,ROWS[i-1][0])
        slides.append(slide)
        return slide

    # The two interface images come directly from the original deck. The adjacent
    # evidence is rendered from the matching original PDF file pages, not retyped.
    p=page(2)
    p.text(35,68,888,43,"Q003    How should I apply torque to the bolt?",26,NAVY,True,role="Subtitle")
    p.picture("003.png",34,127,558,231,"Question 003. The saved interface links to source 1 on PDF page 6.")
    p.rule(611,126,1,222)
    p.heading(636,122,295,"English summary")
    p.text(636,158,296,62,"Apply torque slowly to the bolt.",22,TEAL,True)
    p.text(636,224,294,84,"Inspect the parts for damage\nor permanent deformation.",20)
    p.text(636,313,294,40,"December V4 Pro replay",16,GREY)
    p.rule(34,361,892)
    p.picture("procedure.png",34,369,626,91,"Original clause 3.4 describes slow application of torque and the inspection.")
    p.text(684,368,240,44,"TB/T 2074-2020",21,BLUE,True)
    p.text(684,413,245,41,"Clause 3.4, PDF page 6",18)
    p.ribbon("The index covers 15 source files and 3,341 passages, each with a search vector.",18)

    p=page(3)
    p.text(35,68,888,43,"Q041    How accurate must the torque tester be?",26,NAVY,True,role="Subtitle")
    p.text(35,118,268,54,"TB/T 2074-2020\nClause 5.6.2, PDF page 10",17,BLUE,True)
    p.picture("instrument.png",311,116,609,58,"The source page specifies an accuracy better than plus or minus three percent.")
    p.rule(36,183,888)
    p.text(36,191,425,34,"The PDF requires accuracy better than ±3%.",19,NAVY,True)
    p.text(36,231,200,35,"Original PDF",18,BLUE,True)
    p.text(36,266,200,73,"±3%",49,TEAL,True)
    p.text(36,342,190,42,"Plus or minus",19,TEAL,True)
    p.text(239,231,220,35,"Extracted text",18,BLUE,True)
    p.text(239,266,220,73,"士3%",46,RUST,True)
    p.text(239,342,220,42,"Chinese character",19,RUST,True)
    p.rule(474,200,1,177)
    p.heading(501,193,421,"December V4 Pro replay")
    p.picture("041.png",498,236,430,78,"The current display check withholds the answer and refers the reader to the PDF.",crop=(0,.326,.274,.347))
    p.text(501,320,422,63,"The warning directs the reader to the PDF.",18)
    p.text(36,394,891,61,"I also checked the saved November Flash answer. It was correct, but the new rule flagged the sign.",18.5,NAVY,True)
    p.ribbon("Later display checks flagged 12 of 64 saved Hybrid replies, including 9 initially judged correct.",17.5)

    p=page(4)
    p.text(34,69,434,37,"20 questions to choose settings",22,BLUE,True,role="Panel heading")
    p.text(34,106,431,31,"16 answerable and 4 unanswerable",18)
    p.text(492,69,433,37,"80 questions for the main test",22,BLUE,True,role="Panel heading")
    p.text(492,106,432,31,"64 answerable and 16 unanswerable",18)
    p.rule(469,75,1,58)
    p.table(34,149,[153,217,266,256],CONFIG_TABLE,rh=[40,36,36,36,36,36],sz=18,
            high=(3,),changes=((4,2),(5,3)),name="Five test groups and the two changes relative to B3")
    p.text(32,377,896,40,"The Evidence Gate screens the top five for relevance. If none pass, the system skips DeepSeek Flash.",17,GREY,False,'ctr')
    p.text(34,419,892,39,"80 questions × 5 configurations = 400 first attempts, including 9 citation failures.",19,BLUE,True,'ctr')
    p.text(32,469,896,57,"The same AI assistant drafted the questions and gave provisional scores.\nI hid the configuration names. Human review is pending.",17.5,RUST,True,'ctr',bg=SAND)

    p=page(5)
    p.text(34,67,893,37,"Q041    How accurate must the torque tester be?",21,NAVY,True,role="Subtitle")
    p.table(34,109,[106,555,231],METHOD_TABLE,rh=[35,36,36,36],sz=17.5,
            changes=((2,2),),name="How the three methods rank the passages for the torque tester",left=(1,))
    p.heading(35,265,433,"Main test with a standard number and year",20)
    p.heading(494,265,437,"Extra test without a standard number or year",20)
    p.text(35,300,429,28,"64 questions across 5 standards",17.5)
    p.text(494,300,434,28,"12 everyday questions from 4 other standards",17.5)
    p.rule(478,267,1,189)
    p.chart(1,28,332,430,130,"Main test. Top-five hits out of 64")
    p.chart(5,486,332,435,130,"Additional retrieval test. Top-five hits out of 12")
    p.ribbon("A hit means the reference passage ranked in the top five before the Evidence Gate ran.",18)

    p=page(6)
    p.heading(35,77,407,"Main test with B3 and A1",21)
    p.heading(480,77,446,"Separate search across two editions",21)
    p.rule(455,82,1,368)
    p.text(35,124,393,58,"64 requests had a matching edition.\n4 requested an unavailable edition.",18.5)
    p.text(35,191,384,77,"0/68",46,BLUE,True)
    p.text(35,270,392,61,"wrong-edition answers with filtering on or off (provisional)",19,NAVY,True)
    p.text(35,336,399,115,"The filter stopped Q065–068 before search.\nWith it off, the model declined all four.",18)
    p.text(480,124,447,60,"BM25 ranked excerpts tagged by year and ID.\n8 topics, 2 editions each, retrieval only.",18.5)
    p.text(480,192,447,36,"Correct clause and edition at rank 1",18,BLUE,True)
    p.chart(2,473,231,448,102,"BM25 on paired excerpts. Correct first matches out of 16")
    p.text(480,342,445,36,"TB/T 2074-2020, clause 3.8",18,BLUE,True)
    p.text(480,382,445,31,"Off     2010 transmission efficiency test",17.5,RUST,True)
    p.text(480,416,445,31,"On     2020 dropper fatigue test",17.5,TEAL,True)
    p.ribbon("Only one edition per family was searchable in the main test. We cannot show a drop in errors.",17.5)

    p=page(7)
    p.text(35,69,891,49,"The Evidence Gate stops generation if no passage passes its relevance check",20,NAVY,True,role="Subtitle")
    p.heading(35,135,390,"80 questions per setting",20)
    p.rule(444,135,1,305)
    p.table(35,183,[205,95,95],[
        ["First attempts","B3 on","A2 off"],["Model calls","70","74"],
        ["Unsupported answers","1/80","1/80"],["Justified stops","14/16","14/16"],
        ["False refusals","0/64","0/64"]],rh=42,sz=17.5,name="B3 and A2. First attempts and provisional assessments",right=True,pad=8)
    p.text(35,400,387,60,"Provisional scores. A justified stop can be a refusal or a clarification.",16,GREY)
    p.heading(466,126,464,"The answer to Q050 mixed up two devices",20)
    p.text(467,163,458,29,"TB/T 2180-2018, PDF page 8",16,GREY)
    p.text(467,195,457,32,"Requested wire-shifting device",18,TEAL,True)
    p.text(467,229,458,39,"≥ 600 mm on each side",25,TEAL,True)
    p.picture("shift.png",466,269,459,47,"TB/T 2180-2018 clause 4.10.5. The requested device has a minimum range on each side.")
    p.text(467,324,306,33,"Lifting and shifting device",18,RUST,True)
    p.picture("lift_title.png",776,324,145,33,"The heading of clause 4.10.11 identifies the second device.")
    p.text(467,358,458,43,"> 600 mm from the centreline",23,RUST,True)
    p.picture("lift.png",467,405,458,38,"Clause 4.10.11.2 refers to the lifting and shifting device, not the device in the question.")
    p.ribbon("The gate saved four calls on out-of-scope questions (072–075). It missed the device error.",18.5)

    p=page(8)
    p.heading(35,81,408,"Main findings",22)
    p.heading(490,81,440,"My next steps",22)
    p.rule(36,126,402)
    p.rule(492,126,432)
    for i,(k,v) in enumerate([
            ("Retrieval","BM25 found one more reference passage than Hybrid in the main test."),
            ("Edition check","The system stopped four requests for missing editions."),
            ("Evidence Gate","The gate saved four calls. Both settings mixed up the two devices.")]):
        y=141+i*97
        p.text(36,y,401,30,k,19,BLUE,True)
        p.text(36,y+31,401,60,v,18)
    for i,(k,v) in enumerate([
            ("Week 20    Check 100 questions","Check the answers, units and conditions\nagainst the original pages."),
            ("Week 20    Rescore 296 records","Compare my decisions with the initial scores and document each change."),
            ("Week 21 draft and Week 24 submission","Prepare the report and video, then check\nthe final files before submission.")]):
        y=141+i*97
        p.text(491,y,432,30,k,19,BLUE,True)
        p.text(491,y+31,432,60,v,18)
    p.text(34,445,892,40,"Thank you. I welcome your questions.",23,BLUE,True,'ctr')
    p.text(34,490,892,31,"The system supports document study. Operational decisions remain outside its scope.",16,GREY,False,'ctr')
    return slides


def backups(pack,config,diag):
    pages=[]
    for i in range(9,14):
        p=Page(pack,i,ROWS[i-1][0],keep=i in (9,11,13))
        pages.append(p)
        if i==9:
            p.replace(404,"From a reader’s question to its source",19,role='Panel heading')
            p.replace(429,"9.  Later quantity check",16)
            p.replace(434,"Ask if the request is unclear.\nReport a missing edition.",16)
            p.replace(435,"Decline if evidence is missing.\nFlag uncertain values for review.",16)
        if i==10:
            p.heading(35,80,380,"How the two passages scored on Q041",20)
            p.text(35,124,378,50,"S = (1 − w)B + wD",24,BLUE,True,'ctr',bg=SKY)
            p.text(35,179,380,68,"I scale the BM25 scores (B) and cosine similarities (D) separately to 0–1, then average them at w = 0.50.",17)
            p.table(35,258,[106,90,94,88],SCORE_TABLE,rh=34,sz=16.5,high=(1,),pad=7,
                    name="Q041 scores after scaling, rounded to three decimals",right=True)
            p.text(35,371,381,85,"On 20 development questions, the weights 0.25, 0.50 and 0.75 tied.\nThe tie-break rule selected 0.50.",17.5,TEAL,True)
            p.rule(432,86,1,366)
            p.heading(455,80,478,"Later check on 12 selected facts",20)
            p.text(455,131,468,66,"Each row uses the same 12 facts. The counts show hits in the top five.",18)
            p.table(455,213,[215,83,85,88],[
                ['Question wording','BM25','Dense','Hybrid'],
                *[[label,*[str(v) for v in data]] for label,data in zip(
                    ['ID, technical','ID, everyday','No ID, technical','No ID, everyday'],diag)]],
                    rh=37,sz=16,high=(4,),name="Four ways to ask each diagnostic question",right=True,pad=7)
            p.text(455,410,471,48,"ID means standard number and year.\nWithout an ID, the search covers a wider set.",16.5,GREY)
            p.ribbon("I chose the weight using Recall@5, then MRR@5, before testing any of the 80 questions.",17.5)
        if i==11:
            p.replace(403,"Term coverage ≥ 0.20",20)
            p.replace(405,"Raw cosine ≥ 0.50 if available",19)
            p.replace(410,"Does either available score pass?",19)
            p.replace(416,"No. Remove the passage.",18)
            p.replace(415,"Yes. Keep the passage.",18)
            p.replace(419,"Development set",19,role='Panel heading')
            p.replace(420,"12 threshold pairs tested",18)
            p.replace(421,"Replay on each saved ranking",19,role='Panel heading')
            p.replace(422,"320/320 candidates passed on answerable questions.\n28/50 passed on unanswerable questions.",16)
            p.replace(423,"BM25 uses term coverage alone. Passing the gate cannot establish correctness.",18)
        if i==12:
            table=[["Measure",*MODES]]
            for name,key in zip(DESCRIPTIONS,METRICS):
                series=[config[k][key] for k in MODES]
                table.append([name]+[f"{int(v['numerator'])}/{v['denominator']}" for v in series])
            p.table(32,77,[247,130,130,130,130,129],table,rh=36,sz=17.5,high=(-3,),name="Seven metrics and all five configurations",right=True,pad=12)
            p.text(35,373,890,41,"296 grades cover 400 attempts. 240 apply once each. The other 56 cover 160 attempts.",19,BLUE,True)
            p.text(35,416,890,50,"Sharing a grade requires the same question, answer, claims, ordered evidence and status.",17.5,NAVY)
            p.ribbon("The 400 attempts include 9 citation failures. The 9 retries do not count.",18.5)
        if i==13:
            p.replace(403,"Separate December replay with DeepSeek Flash and V4 Pro",22,role="Panel heading")
            p.replace(404,"Each model received the same 70 inputs. The quotation test covered the 64 answerable questions.",18)
            p.replace(407,"Matches on 64 answerable questions",16)
            p.replace(411,"Quotation matching cannot establish answer correctness.\nThe 140 replays are separate from the main test.",16)
    return pages


def build(dest):
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)
    config,diag,lat,match,b3=check_sources()
    orig=PRIVATE/'midterm-c92c960.pptx'
    content=orig.read_bytes() if orig.exists() else subprocess.check_output(['git','show',ORIGINAL],cwd=ROOT)
    assert sha256(content).hexdigest()==HASH
    with ZipFile(BytesIO(content)) as z:
        pack={name:z.read(name) for name in z.namelist()}
    keep={n:sha256(v).hexdigest() for n,v in pack.items()
          if n.startswith(('ppt/slideMasters/','ppt/slideLayouts/','ppt/theme/')) or n=='ppt/slides/slide1.xml'}
    clips(pack,b3)
    figures(pack,config,diag,lat,match)
    pages=front(pack,config,diag)+backups(pack,config,diag)
    layout={p.i:p.save() for p in pages}
    for i,row in enumerate(ROWS,1): revise_notes(pack,i,row)
    # The projector should stop after the eighth slide. Keep all 13 in the PDF.
    props=E.fromstring(pack["ppt/presProps.xml"])
    for old in props.findall('{*}showPr'): props.remove(old)
    show=E.Element('{'+P+'}showPr',loop='0',useTimings='0')
    el(show,P,"present")
    el(show,P,'sldRg',st=1,end=8)
    props.insert(0,show)
    pack["ppt/presProps.xml"]=xml(props)
    assert all(sha256(pack[n]).hexdigest()==h for n,h in keep.items())
    ppt=dest/(BASE.name+'.pptx')
    with ZipFile(ppt,'w',compression=ZIP_DEFLATED) as z:
        for n,data in pack.items():z.writestr(n,data)
    save(ppt.with_suffix('.md'),script())
    save(dest/'geometry.json',json.dumps(layout,indent=2))
    print(ppt.name,len(pack),"parts,",len(keep),"protected template parts,",sum(len(row[2].split()) for row in ROWS[:8]),"spoken words")
    return ppt


def render(path):
    from win32com.client import Dispatch
    app=Dispatch('PowerPoint.Application')
    pres=app.Presentations.Open(str(path.resolve()),ReadOnly=True,Untitled=True,WithWindow=False)
    pdf=path.with_suffix('.pdf')
    warnings=[]
    native=[]
    def bounds(t,box,i,name):
        observed=(t.BoundLeft,t.BoundTop,t.BoundWidth,t.BoundHeight)
        left,top,w,h=box
        l,u,tw,th=observed
        bad=max(left-l,top-u,l+tw-left-w,u+th-top-h)
        if bad>2.4:warnings.append([i,name,round(bad,1),t.Text[:85],list(map(round,box)),list(map(round,observed))])
    try:
        assert pres.Slides.Count==13
        timings=pres.SlideShowSettings
        assert (timings.StartingSlide,timings.EndingSlide)==(1,8)
        for sl in pres.Slides:
            i=sl.SlideIndex
            assert bool(sl.SlideShowTransition.Hidden)==(i>8)
            for item in sl.Shapes:
                if item.HasTextFrame and item.TextFrame.HasText:
                    bounds(item.TextFrame.TextRange,(item.Left,item.Top,item.Width,item.Height),i,item.Name)
                if item.HasTable:
                    tab=item.Table
                    native.append([i,'Table',tab.Rows.Count,tab.Columns.Count])
                    for rr in range(1,tab.Rows.Count+1):
                        for cc in range(1,tab.Columns.Count+1):
                            cell=tab.Cell(rr,cc).Shape
                            tr=cell.TextFrame.TextRange
                            if i in (4,5,10) and tr.Lines().Count>1:
                                warnings.append([i,f"wrapped table cell {rr}/{cc}",tr.Text])
                            if tr.BoundWidth>cell.Width+1 or tr.BoundHeight>cell.Height+1:
                                warnings.append([i,f"table {rr}/{cc}",tr.Text,round(tr.BoundWidth),round(cell.Width),round(tr.BoundHeight),round(cell.Height)])
                if item.HasChart:native.append([i,"Chart",item.Name])
            sl.SlideShowTransition.Hidden=0
        timings.RangeType=1
        pres.ExportAsFixedFormat(str(pdf),2,2,0,1,1,-1,None)
    finally:
        pres.Saved=True
        pres.Close()
    with fitz.open(pdf) as doc:
        assert len(doc)==13
        board=fitz.open()
        p=board.new_page(width=1302,height=1230)
        for i,slide in enumerate(doc):
            assert "�" not in slide.get_text()
            for sub,scale in [("review",.90),("previews",1.50)]:
                folder=path.parent/sub
                folder.mkdir(exist_ok=True)
                slide.get_pixmap(matrix=fitz.Matrix(scale,scale)).save(folder/f'{i+1:02}.png')
            x,y=(i%3)*434,(i//3)*246
            p.show_pdf_page(fitz.Rect(x,y,x+426,y+240),doc,i)
        p.get_pixmap().save(path.parent/'previews/overview.png')
        board.close()
    save(path.parent/'powerpoint.json',json.dumps(dict(warnings=warnings,native=native),indent=2,ensure_ascii=False))
    print("PowerPoint exhibits",len(native),"layout warnings",warnings[:12])


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('draft',nargs='?',default='preview')
    arg=ap.parse_args()
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',arg.draft)
    ppt=build(PRIVATE/arg.draft)
    render(ppt)
