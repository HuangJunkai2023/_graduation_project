"""A new explanatory sequence on the original SWJTU master. All data marks and labels are shapes."""
from template import (HERE,ROOT,OUT,WORK,BLUE,INK,TEAL,RUST,GRAY,LIGHT,PALE,WHITE,
                      native_slide,section,content,label,rect,line,image,paragraph,section_tag,emit)
import json
import shutil

def read(p):
    return json.loads(p.read_text(encoding="utf8"))

SOFT='#E8F5F2'
AMBER='#FCF1E3'
STEEL='#63839C'


def build(ws):
    talk=read(HERE/'talk.json')
    obs=read(OUT/'research/observations.json')
    scores=read(ROOT/'outputs/research/closing-experiment/measured_results.json')['configurations']
    paired=read(OUT/'research/paired_result.json')
    audit=read(OUT/'research/replay_audit.json')
    sw=read(OUT/'validation/software.json')
    assert obs['exact_summary_match'] and audit['raw_records_verified']==140
    for a in (HERE/'assets').glob("*.png"):
        shutil.copy2(a,ws/"images"/a.name)
    shutil.copy2(ROOT/"outputs/proposal-defense/v2/source/assets/overhead-lines-railway.jpg",ws/"images"/"ocs.jpg")
    draft=[]
    def add(r,src=8):draft.append((src,r))
    def body(title,foot):return content(ws,title,foot,len(draft)+1)
    r=native_slide(ws,1)
    label(r,640,139,'SWJTU–Leeds Joint School    /    Undergraduate midterm defence',24,WHITE,False,center=True)
    label(r,640,204,'A Study on a Large-Model-Based Intelligent',42,WHITE,True,center=True)
    label(r,640,261,'Question-Answering System for the Overhead Contact System Field',33,WHITE,True,center=True)
    label(r,640,357,'Junkai Huang     /     SWJTU ID 2023115799',29,WHITE,True,center=True)
    label(r,640,401,'Supervisor   Prof. Deqing Huang',25,WHITE,False,center=True)
    add(r,1)
    r=native_slide(ws,3)
    label(r,132,102,'CONTENTS',48,WHITE,True)
    for i,t in enumerate(['The wrong quantity','Following the evidence','Controlled comparisons','Changes at midterm']):
        y=265+91*i
        label(r,107,y,f'0{i+1}',32,TEAL,True)
        label(r,188,y,t,35,INK,True,limit=654)
    add(r,3)
    add(section(ws,4,1,'The wrong quantity','Can the right page still lead to the wrong answer?'),4)

    r=body('How precise must the instrument be?','Case 041  /  TB/T 2074-2020.   Photograph by AlexHe34, CC BY-SA 3.0. The image illustrates the overhead equipment.')
    image(r,'ocs.jpg',56,109,399,532)
    section_tag(r,517,158,'OVERHEAD CONTACT SYSTEM  /  COMPONENT TESTING')
    paragraph(r,515,235,'How accurate must the torque instrument be in a tightening test?',666,42,INK,True,53)
    line(r,516,397,682)
    for j,(a,b) in enumerate([('Standard','TB/T 2074-2020'),('Object','Torque instrument'),('Use','Study and document consultation')]):
        y=457+j*67
        label(r,517,y,a,24,GRAY);label(r,707,y,b,26,BLUE,True,limit=495)
    add(r)

    r=body('Two answers point to the same page','Frozen test-041  /  Dense and Hybrid with Flash. File page 10 of TB/T 2074-2020. The instrument requirement is in clause 5.6.2.')
    label(r,638,145,'TB/T 2074-2020     /     PDF page 10',30,BLUE,True,center=True)
    rect(r,637,169,3,26,LIGHT);line(r,338,193,601)
    for x,colour in [(338,RUST),(939,TEAL)]:rect(r,x,193,3,25,colour)
    for x,c,t,what,num,desc in [
        (55,RUST,'DENSE  /  ASSEMBLY','Allowable torque error','±1.0 or ±1.5 N·m','The applicable tolerance depends on the tightening torque.'),
        (653,TEAL,'HYBRID  /  INSTRUMENT','Required accuracy','Better than ±3%','Clause 5.6.2 answers the question about the measuring instrument.')]:
        rect(r,x,219,570,294,AMBER if c==RUST else SOFT)
        section_tag(r,x+24,263,t,c)
        label(r,x+23,318,what,27,INK,True)
        label(r,x+22,389,num,48,c,True,limit=514)
        paragraph(r,x+23,445,desc,520,24,INK,False,31)
    label(r,639,589,'A real quotation can describe the wrong quantity.',34,INK,True,center=True)
    add(r)
    add(section(ws,5,2,'Following the evidence','From a document to a checked quotation'),5)

    r=body('Where the system can stop','Retrieval-augmented generation (RAG)  /  SQLite index and Streamlit interface. Access controls apply to each document.')
    section_tag(r,56,137,'BUILD THE LOCAL INDEX')
    for i,(k,v) in enumerate([('25 PDF / DOCX files','Permitted sources'),('3,341 passages','File page, paragraph or row'),('Two search indices','BM25 and BGE-M3 vectors')]):
        x=56+i*398
        label(r,x,186,k,28,BLUE,True,limit=350);label(r,x,228,v,23,INK,limit=348)
        if i<2: label(r,x+351,200,'→',31,BLUE,True)
    line(r,55,267,1167)
    section_tag(r,56,310,'ANSWER A QUESTION')
    for i,(a,b) in enumerate([('Select edition','Number and year'),('Find evidence','Top five passages'),('Write answer','DeepSeek'),('Check source','Quote and units')]):
        x=55+i*300
        rect(r,x,342,266,115,PALE if i!=3 else SOFT)
        label(r,x+16,388,a,27,BLUE if i!=3 else TEAL,True,limit=237)
        label(r,x+16,428,b,22,INK,limit=237)
        if i<3:label(r,x+267,411,'→',29,TEAL,True)
    for x,a,b in [(55,'Edition unclear','Ask which one.'),(355,'Gate rejects all','Withhold the answer.'),(955,'Mismatch','Open the page.')]:
        rect(r,x+18,457,2,33,RUST)
        label(r,x+15,528,a,24,RUST,True,limit=252)
        label(r,x+15,564,b,22,INK,limit=268)
    label(r,55,634,'Readers can inspect the source even when a quantity check fails.',28,INK,True)
    add(r)

    r=body('When to show an answer and when to pause','Local V4 Pro replay, 12 December 2026. Magnified symbol from TB/T 2074-2020, PDF p. 10, clause 5.6.2. Original Chinese interface.')
    for y,k,h,t,src,c in [(120,'003','Show the definition','The quotation matches the stored text on page 6.','archive003.png',TEAL),
                         (401,'041','Check the symbol','The extracted ± sign is unreliable. Open page 10.','archive041.png',RUST)]:
        section_tag(r,56,y+32,'QUESTION '+k,c)
        paragraph(r,56,y+88,h,326,32,INK,True,38)
        if k=='003':
            paragraph(r,56,y+147,t,325,23,GRAY,False,31)
        else:
            label(r,57,y+140,'Text layer',20,GRAY,True)
            label(r,237,y+140,'Page 10',20,GRAY,True)
            label(r,60,y+196,'士3%',39,RUST,True)
            r[-1][0].set('font-family','Microsoft YaHei')
            label(r,176,y+192,'≠',33,INK,True)
            image(r,'symbol.png',229,y+152,95,52)
        image(r,src,414,y+6,801,210)
    line(r,56,382,1161)
    add(r)
    add(section(ws,6,3,'Controlled comparisons','Three research questions and five configurations'),6)

    r=body('What changed in each comparison?','November freeze  /  Related facts and dialogue turns stayed together. All configurations used Flash. Nine retries are separate.')
    for x,n,h,t in [(57,'20','Development','16 answerable and 4 unanswerable'),(643,'80','Test','64 answerable and 16 unanswerable')]:
        label(r,x,183,n,60,BLUE,True)
        label(r,x+105,148,h,27,INK,True)
        label(r,x+106,188,t,22,GRAY,limit=456)
    line(r,56,227,1162)
    for y,k,h,t in [
        (286,'RQ1','Does Hybrid retrieval improve evidence recall compared with\nBM25-only and Dense-only retrieval?','B1  BM25     /     B2  Dense     /     B3  Hybrid'),
        (416,'RQ2','Does edition filtering reduce answers using a non-requested edition?','B3  Hybrid     vs     A1  Hybrid with year checks off, family retained'),
        (520,'RQ3','Does an Evidence Gate reduce unsupported answers without excessive refusal?','B3  Hybrid     vs     A2  Hybrid with the gate off, citation checks retained')]:
        label(r,55,y,k,28,TEAL,True)
        yy=paragraph(r,163,y,h,1043,24,INK,True,29)
        label(r,164,yy+4,t,22,GRAY)
    rect(r,56,594,1165,56,PALE)
    label(r,639,632,'80 test questions  ×  5 configurations  =  400 first attempts',28,BLUE,True,center=True)
    add(r)

    r=body('Hybrid found 12 more targets than Dense and one fewer than BM25','RQ1  /  First attempts, 64 answerable test questions. Recall uses the ranking before the gate. Correctness requires every requested fact.')
    section_tag(r,58,148,'RETRIEVER')
    section_tag(r,277,148,'EVIDENCE IN THE TOP FIVE')
    section_tag(r,882,148,'FULLY CORRECT')
    for i,(name,arm,col) in enumerate([('BM25','B1',BLUE),('Dense','B2',STEEL),('Hybrid','B3',TEAL)]):
        n=int(scores[arm]['recall_at_5']['numerator'])
        m=int(scores[arm]['answer_correctness']['numerator'])
        y=205+i*87
        label(r,57,y+32,name,30,INK,True)
        rect(r,278,y,404,36,PALE);rect(r,278,y,404*n/64,36,col)
        label(r,705,y+31,f'{n} / 64',30,col,True)
        label(r,908,y+31,f'{m} / 64',30,INK,True)
    line(r,57,469,1155)
    label(r,56,527,'+12',44,TEAL,True)
    paragraph(r,188,512,'Hybrid hits over Dense on the same 64 questions.',363,25,INK,False,33)
    label(r,627,527,'9 / 12',42,BLUE,True)
    paragraph(r,788,512,'BM25 hits on four additional documents in a separate check.',399,25,INK,False,33)
    label(r,57,630,'Exact technical wording may favour keyword search in this collection.',26,GRAY)
    add(r)
    r=body('What did the two safeguards change?','RQ2 and RQ3  /  The eight-card check measures first-ranked bibliographic matches only. The frozen corpus admitted one year per family.')
    rect(r,629,139,2,481,LIGHT)
    for x,q,a,k,t in [(56,'RQ2   /   YEAR CHECK     ·     B3 vs A1','0 / 68','wrong-edition answers in each arm','The frozen families offered no choice between competing editions.'),
                      (677,'RQ3   /   EVIDENCE GATE     ·     B3 vs A2','1 / 80','unsupported answer in each arm','Both settings refused appropriately on 14 of 16 unanswerable questions.')]:
        section_tag(r,x,151,q)
        label(r,x,235,a,62,BLUE,True)
        label(r,x,284,k,26,INK,True,limit=533)
        paragraph(r,x,344,t,521,24,GRAY,False,32)
        line(r,x,429,520)
    section_tag(r,56,479,'SEPARATE EDITION CHECK')
    label(r,55,539,'2/8 off   →   8/8 on',36,TEAL,True)
    paragraph(r,57,588,'Two families, two years each. Eight questions about document identity.',515,23,INK,False,30)
    section_tag(r,677,479,'CANDIDATE PASSAGES')
    label(r,676,539,'370 → 348',36,TEAL,True)
    paragraph(r,677,588,'Five questions lost passages. Four lost every candidate.',500,23,INK,False,30)
    add(r)
    add(section(ws,7,4,'Changes at midterm','What if we give two models exactly the same passages?'),7)
    r=body('Pro matched the target text on six more questions','December replay  /  70 matched inputs per model, including six unanswerable items. Latency is the median generation request time.')
    section_tag(r,57,144,'64 ANSWERABLE QUESTIONS')
    counts=paired["paired_flash_pro"]
    assert counts=={'11':50,'01':6,'00':8}
    colors=[BLUE]*counts['11']+[TEAL]*counts['01']+['#CBD6DF']*counts['00']
    for i,c in enumerate(colors):rect(r,60+(i%8)*50,185+(i//8)*48,39,37,c)
    label(r,58,609,'One square per question',23,GRAY)
    section_tag(r,516,144,'DID A DISPLAYED QUOTE OVERLAP THE TARGET PASSAGE?')
    for i,(n,t,c) in enumerate([('50','Both models',BLUE),('6','Pro only',TEAL),('8','Neither model',GRAY)]):
        y=221+65*i;rect(r,518,y-22,20,20,c if i!=2 else '#CBD6DF')
        label(r,563,y,n,34,c,True);label(r,648,y,t,28,INK,True)
    line(r,516,391,675)
    for i,(key,name,c) in enumerate([('deepseek-flash','Flash',BLUE),('deepseek-v4-pro','V4 Pro',TEAL)]):
        d=paired['summary'][key];y=450+56*i
        label(r,519,y,name,28,c,True)
        label(r,745,y,f"{d['hits']} / 64",28,INK,True)
        label(r,950,y,f"{d['median_ms']/1000:.2f} s",28,INK,True)
    paragraph(r,519,578,'A text match alone cannot establish that the answer is correct.',658,26,GRAY,False,34)
    add(r)

    r=body('A vague follow-up now triggers a question','Archived test-079  /  Revised Streamlit interface, 12 December. Milestones follow the proposal. Independent review is pending.')
    section_tag(r,56,142,'AFTER TWO STANDARDS HAVE BEEN MENTIONED')
    label(r,55,202,'“What is the minimum length in that standard?”',36,INK,True,limit=1148)
    image(r,'choice.png',53,222,735,183)
    paragraph(r,826,258,'Ask which standard.',375,29,TEAL,True)
    paragraph(r,826,309,'Resume the question. Stop if the evidence is still weak.',369,24,INK,False,32)
    line(r,56,444,1160)
    for x,t,b in [(55,'Verified now',f"{sw['full_regression']['passed']} software tests and a working offline replay."),(447,'Before final review','Check changed clauses and seek independent scoring.'),(842,'Week 24 target','Complete the report, demonstration and evidence files.')]:
        label(r,x,508,t,26,BLUE,True);paragraph(r,x,560,b,353,24,INK,False,31)
    add(r)
    r=native_slide(ws,9)
    label(r,640,197,'Questions',60,WHITE,True,center=True)
    label(r,640,262,'The right page is only the starting point.',34,WHITE,True,center=True)
    label(r,640,350,'Thank you',32,WHITE,True,center=True)
    label(r,640,399,'Junkai Huang    /    SWJTU–Leeds Joint School',25,WHITE,False,center=True)
    add(r,9)
    r=body('How did Hybrid compare with the proposal targets?','Backup  /  B3 first attempts with Flash. Claim support and question correctness use different denominators.')
    for x,a in [(58,'MEASURE'),(593,'TARGET'),(832,'B3 RESULT')]:section_tag(r,x,144,a)
    for i,(name,key,target) in enumerate([('Evidence recall at five','recall_at_5','≥ 80%'),('Complete answer correctness','answer_correctness','≥ 80%'),('Citation support per claim','citation_support','≥ 90%'),('Appropriate refusal','refusal_recall','≥ 80%'),('False refusal','false_refusal','≤ 10%')]):
        m=scores['B3'][key]
        y=213+i*74
        label(r,58,y,name,26,INK,True)
        label(r,595,y,target,26,GRAY)
        label(r,832,y,f"{int(m['numerator'])} / {int(m['denominator'])}",27,BLUE,True)
        label(r,1057,y,f"{m['value']:.1%}",27,TEAL,True);line(r,58,y+22,1140)
    paragraph(r,57,588,'All five point estimates met their targets. The ablation comparisons still showed no gain in wrong-edition or unsupported-answer rates.',1145,25,INK,False,33)
    add(r)

    r=body('What stayed fixed across the five runs?','Backup  /  Proposal method, calibration log and frozen configuration. The nine primary citation failures remain in the analysis.')
    label(r,56,157,'Hybrid score = (1 − w) B + w D',38,BLUE,True)
    paragraph(r,57,216,'B and D are min–max scores over eligible passages. Constant positive scores map to one, other constant scores to zero.',1151,25,INK,False,33)
    line(r,56,286,1164)
    for y,a,b in [(348,'Development','Try 0.25, 0.50 and 0.75. Rank by Recall@5, then MRR@5. Prefer 0.50 for ties. The selected weight was 0.50.'),
                  (451,'Evidence Gate','Pass if term coverage ≥ 0.20 or raw cosine ≥ 0.50. A passing passage can still concern the wrong object.'),
                  (554,'A1 and A2','A1 retains the standard family. A2 retains the prompt, citation checks and error handling. Both use Hybrid.')]:
        label(r,57,y,a,27,TEAL,True);paragraph(r,350,y,b,841,24,INK,False,33)
    add(r)
    r=body('What happened on the 14 items Flash missed?','Backup  /  Same location and ≥8 consecutive non-space characters in common. The spacing repair was evaluated after the paired run.')
    assert len(audit['discordant'])==6 and len(audit['both_miss'])==8
    for x,n,t,c,a,b in [(57,'6','Pro only',TEAL,'4   Flash quantity mismatches','2   Flash citation failures'),(644,'8','Neither model',RUST,'3   Missing target passages','5   Quantity checks stopped both')]:
        label(r,x,203,n,66,c,True);label(r,x+90,195,t,32,INK,True)
        line(r,x,243,549);label(r,x,305,a,27,INK,limit=550);label(r,x,368,b,27,INK,limit=550)
    rect(r,56,418,1164,195,PALE)
    label(r,80,468,'Post hoc check on the saved responses',28,BLUE,True)
    paragraph(r,80,520,'Repairing spaces in decimals and units restored three displays per model. Each model gained two target matches. The original 50 and 56 remain the paired results.',1100,25,INK,False,34)
    add(r)
    r=body('How can the evidence be checked?','Backup  /  Full links, input hashes, analysis code, limitations and original photo licence are listed in the accompanying material.')
    for y,k,t in [(152,'Study record','November 2026. The archived code reproduced the metrics for all 400 first attempts from the stored results and scores. Nine retries were separate.'),
                  (289,'Scoring','296 distinct outputs were graded blind to configuration. Question preparation and grading shared an assistant workflow. Independent review is pending.'),
                  (427,'Methods','Lewis et al. (2020) on RAG, Robertson and Zaragoza (2009) on BM25, Karpukhin et al. (2020) on dense retrieval.'),
                  (549,'Credits','Original SWJTU template. Photograph by AlexHe34, CC BY-SA 3.0. Interface images from the local system.')]:
        label(r,56,y,k,26,BLUE,True);paragraph(r,306,y,t,884,23,INK,False,31)
        if y<540:line(r,56,y+85,1155)
    add(r)
    emit(ws,draft,talk)


if __name__=="__main__":
    build(WORK/'template')
