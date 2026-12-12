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
    check=read(OUT/'research/item_checks.json')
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
    add(section(ws,4,1,'The wrong quantity','A real example and three questions from the literature'),4)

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
    r=body('How does this study build on prior work?',
           'Gao S. et al. [10], journal abstract. Russo et al. [11], arXiv v2. Numbers refer to the accompanying reading guide.')
    label(r,57,146,'Railway engineers already use retrieval to consult specifications.',31,BLUE,True,limit=1160)
    label(r,57,191,'A traction power review highlights version checks [10]. A railway study uses UNISIG specifications [11].',24,INK,limit=1162)
    line(r,57,228,1163)
    section_tag(r,57,276,'WHAT PREVIOUS WORK EXAMINES')
    section_tag(r,721,276,'WHAT I TEST ON OCS STANDARDS')
    for y,topic,cite,code,test in [
        (333,'Lexical and semantic retrieval','BEIR [7] and score fusion [9]','RQ1','Which method finds the right clause?'),
        (447,'Conflicting versions of one document','VersionRAG [14]','RQ2','Does the answer use the requested year?'),
        (561,'Evidence sufficiency and citation quality','Joren et al. [16] and ALCE [17]','RQ3','When should the system stop?')]:
        label(r,57,y,topic,25,INK,True,limit=528)
        label(r,57,y+37,cite,22,GRAY)
        label(r,607,y+12,'→',32,STEEL,True)
        label(r,720,y,code,24,TEAL,True)
        label(r,720,y+37,test,24,INK,limit=500)
        if y<550:line(r,57,y+70,1163)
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
    for x,k,col in [(57,'B2',TEAL),(651,'B1',BLUE)]:
        pair=check['retrieval_pairs'][k]
        n=len(pair['hybrid_only']);m=len(pair['other_only'])
        label(r,x,518,'Hybrid vs '+('Dense' if k=='B2' else 'BM25'),25,col,True)
        label(r,x,565,f'{n} gains and {m} loss on the same 64 questions',23,INK,limit=558)
        lo,hi=pair['frozen_ci95_pp']
        label(r,x,612,f"Difference {pair['difference_pp']:+.2f} pp  (95% CI {lo:.2f} to {hi:.2f})",22,GRAY,limit=558)
    add(r)
    r=body('What did the two safeguards change?','RQ2 and RQ3  /  Separate BM25 check on selected clauses with IDs and years in the text. First-ranked passage only. No generation.')
    rect(r,629,139,2,481,LIGHT)
    for x,q,a,k,t in [(56,'RQ2   /   YEAR CHECK     ·     B3 vs A1','0 / 68','wrong-edition answers in each arm','The frozen families offered no choice between competing editions.'),
                      (677,'RQ3   /   EVIDENCE GATE     ·     B3 vs A2','1 / 80','unsupported answer in each arm','Both settings refused appropriately on 14 of 16 unanswerable questions.')]:
        section_tag(r,x,151,q)
        label(r,x,235,a,62,BLUE,True)
        label(r,x,284,k,26,INK,True,limit=533)
        paragraph(r,x,344,t,521,24,GRAY,False,32)
        line(r,x,429,520)
    trial=read(OUT/'research/clause_result.json')['identifier_prefix']['total']
    section_tag(r,56,479,'SEPARATE CHECK   /   TWO EDITIONS PER FAMILY')
    label(r,55,539,f"{trial['off']['target']}/16 off   →   {trial['on']['target']}/16 on",36,TEAL,True)
    paragraph(r,57,588,'Eight topics, each asked for 2010 and 2020. The first passage must match clause and year.',515,23,INK,False,30)
    section_tag(r,677,479,'CANDIDATE PASSAGES')
    label(r,676,539,'370 → 348',36,TEAL,True)
    paragraph(r,677,588,'Four questions stopped before generation. With the gate off, all four still ended in refusal.',500,23,INK,False,30)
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

    r=body('What is complete and what still needs checking?','Case 079  /  Week numbers are proposal targets. Formal runs used Flash in November. December checks are separate.')
    section_tag(r,56,142,'AFTER TWO STANDARDS HAVE BEEN MENTIONED')
    label(r,55,202,'“What is the minimum length in that standard?”',36,INK,True,limit=1148)
    image(r,'choice.png',53,222,735,183)
    paragraph(r,826,258,'Ask which standard.',375,29,TEAL,True)
    paragraph(r,826,309,'Resume the question. Stop if the evidence is still weak.',369,24,INK,False,32)
    line(r,56,444,1160)
    for x,t,b,detail,c in [(55,'W11–16   /   System','25 files indexed',f"{sw['full_regression']['passed']} regression tests passed.",BLUE),
            (444,'W17–20   /   Study','400 first attempts','Frozen and run on 12 Nov. Review 20 selected cases next.',TEAL),
            (839,'W24   /   Delivery','Report and demo','Check full answers across editions and record disputes.',RUST)]:
        section_tag(r,x,486,t,c)
        label(r,x,534,b,26,INK,True,limit=362)
        paragraph(r,x,579,detail,359,23,GRAY,False,28)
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
                  (427,'Methods','RAG [1], BM25 [2], DPR [3] and BGE-M3 [8]. The reading guide connects 17 sources to each experiment and identifies passages inspected.'),
                  (549,'Credits','Original SWJTU template. Photograph by AlexHe34, CC BY-SA 3.0. Interface images from the local system.')]:
        label(r,56,y,k,26,BLUE,True);paragraph(r,306,y,t,884,23,INK,False,31)
        if y<540:line(r,56,y+85,1155)
    add(r)
    r=body('When does a retrieval hit lead to a correct answer?',
           'Backup  /  B3 first attempts. Each target is one annotated passage. File pages 6, 8 and 14 refer to TB/T 2074-2020.')
    section_tag(r,56,143,'64 ANSWERABLE QUESTIONS')
    cross=check['B3_hit_then_correct']
    for x,k in [(337,'Correct'),(504,'Incorrect')]:label(r,x,221,k,23,INK,True,center=True)
    for y,k,bit in [(246,'Top-five hit','1'),(365,'Miss','0')]:
        label(r,56,y+72,k,26,BLUE,True)
        for x,v in [(260,'1'),(427,'0')]:
            n=len(cross[bit+v]); special=bit!=v
            rect(r,x,y,155,107,AMBER if special else PALE)
            label(r,x+77,y+71,str(n),44,RUST if special else BLUE,True,center=True)
    paragraph(r,56,536,'61 hits and 57 correct answers overlap on 56 questions.',527,28,BLUE,True,36)
    rect(r,627,141,2,462,LIGHT)
    for y,title,desc in [(167,'5 hits still fell short','Two incomplete answers, two failed citations and one claim about the wrong device (050).'),
                        (408,'1 miss was answered correctly','The reference was on page 6. For case 008, pages 8 and 14 together gave the installation condition and the type of efficiency.')]:
        label(r,682,y,title,28,RUST,True,limit=529)
        paragraph(r,682,y+55,desc,529,24,INK,False,33)
    add(r)
    emit(ws,draft,talk)


if __name__=="__main__":
    build(WORK/'template')
