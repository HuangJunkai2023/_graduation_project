"""Compose the English viva with editable PowerPoint elements and live test screenshots."""
import csv
from zipfile import ZipFile
from pathlib import Path
from deck import (BASE, ROOT, SHOTS, TEAL, NAVY, BLUE, PALE, SILVER, WHITE, RULE, ICE,
                  DARK, GOLD, NOTE, MAIN, HERE, NAME, build, read)
from talk import CARDS

STAT=read(ROOT/"outputs/research/closing-experiment/measured_results.json")["configurations"]
EXTRA=read(BASE/"checks/supplement-results.json")["metrics"]
ANALYSIS=read(BASE/"checks/analysis.json")
COLS=["B1","B2","B3","A1","A2"]


def frac(c,k):
    row=STAT[c][k]
    return str(int(row["numerator"]))+"/"+str(int(row["denominator"]))


def arrow(s,x,y):
    s.box(x,y,38,20,TEAL,"rightArrow")


def row(s,y,label,text,color=BLUE,w=220):
    s.text(42,y,w,53,label,21,color,True)
    s.text(58+w,y,860-w,53,text,19)
    s.box(42,y+56,876,1,RULE)


def draw(i,s):
    t=s.text
    if i==4:
        path=ROOT/"outputs/closing/viva/source/images/image8.jpg"
        s.image(path,42,79,272,354,"Overhead line alongside a railway bridge. Photo by AlexHe34.")
        t(42,437,278,42,"Photo by AlexHe34, Wikimedia Commons\nCC BY-SA 3.0   ·   Context only",11.5,NOTE,role="foot")
        t(347,78,565,70,"Which limit applies to the wire\nshifting device on each side?",26,NAVY,True)
        for y,name,value,clause,color in [(177,"Wire shifting","≥ 600 mm","4.10.5",TEAL),
                (278,"Lifting and shifting","> 600 mm","4.10.11.2",GOLD)]:
            t(348,y,317,40,name,23,color,True)
            t(348,y+42,300,24,"Clause "+clause,16,NOTE)
            t(665,y,244,63,value,34,color,True,"r")
            s.box(348,y+80,562,1,RULE)
        t(348,378,566,92,"In case 050 the answer included both limits.\nAt exactly 600 mm, the distinction matters.",20,NAVY,True)
    if i==5:
        s.lead("“What is the minimum length in that standard?”")
        s.image(SHOTS/"079.png",45,119,870,225,"The live app asks which of two standards the reader means.")
        for j,(lab,desc) in enumerate([("1   Clarify","Two standards in context"),("2   Select","TB/T 2073–2020"),("3   Stop","No passage passed")]):
            x=[44,365,671][j]
            t(x,357,245,29,lab,20,TEAL if j<2 else GOLD,True)
            t(x,388,245,32,desc,17,DARK)
        arrow(s,299,375)
        arrow(s,600,375)
        s.take("The user resolved the ambiguity. The evidence was still insufficient.")
    if i==7:
        s.lead("25 standards in 15 files     /     3,341 passages and vectors")
        for j,(rq,kw,what,why) in enumerate([
            ("RQ2","Edition","Check the family and year","Ask for clarification or stop if the requested edition is missing."),
            ("RQ1","Retrieval","Rank the eligible passages","Compare BM25, Dense and Hybrid on the same top five positions."),
            ("RQ3","Evidence","Screen the five candidates","Keep a passage if term coverage or raw cosine reaches its threshold.")]):
            y=134+89*j
            t(44,y,74,66,rq,22,BLUE,True)
            s.box(121,y+9,4,51,TEAL)
            t(146,y,305,28,kw,20,TEAL,True)
            t(146,y+30,338,34,what,18)
            t(504,y,407,68,why,18,DARK)
            s.box(42,y+76,875,1,RULE)
        s.take("DeepSeek drafts claims. Streamlit checks quotations and links each claim to its source.")
    if i==8:
        for x,num,head,detail,colour in [(43,"20","Development","16 answerable + 4 unanswerable",BLUE),
                (508,"80","Test","64 answerable + 16 unanswerable",TEAL)]:
            t(x,91,97,81,num,49,colour,True)
            t(x+100,85,303,43,head,23,NAVY,True)
            t(x+100,132,306,38,detail,17,DARK)
        s.box(42,192,875,1,RULE)
        t(42,208,871,44,"80 questions × 5 configurations = 400 first attempts",26,NAVY,True)
        for j,(code,name,low) in enumerate([("B1","BM25","Term matching"),("B2","Dense","Vector similarity"),
                ("B3","Hybrid","Weighted sum"),("A1","Hybrid","Edition check off"),("A2","Hybrid","Evidence Gate off")]):
            x=42+177*j
            ink=TEAL if j==2 else BLUE
            s.box(x,271,164,4,ink)
            t(x,286,162,34,code,22,ink,True)
            t(x,329,164,32,name,20,NAVY,True)
            t(x,367,164,40,low,16,NOTE)
        s.take("All nine first-attempt citation failures stay in the analysis. Retries are separate.")
    if i==9:
        s.lead("Share a grade only when the complete evidence record matches.")
        for x,num,desc in [(42,"240","single attempts"),(337,"56","shared records"),(645,"296","distinct records")]:
            t(x,140,250,67,num,48,BLUE if x<645 else TEAL,True,"ctr")
            t(x,208,250,36,desc,21,DARK,True,"ctr")
            txt={42:"240 attempts",337:"160 attempts",645:"534 claims"}[x]
            t(x,245,250,34,txt,18,NOTE,False,"ctr")
        for x,op in [(293,"+"),(595,"=")]:
            t(x,149,41,53,op,37,NAVY,True,"ctr")
        s.box(45,303,868,2,RULE)
        t(45,319,868,76,"Match the question snapshot, status, answer, claims and ordered sources.\nKeep the mapping back to every configuration and test question.",19)
        s.take("The same assistant wrote the questions and graded masked outputs. Grades remain provisional.",GOLD)
    if i==11:
        s.lead("Top-five hits before the gate")
        for j,(c,name) in enumerate([("B1","BM25"),("B2","Dense"),("B3","Hybrid")]):
            val=STAT[c]["recall_at_5"]
            y=140+j*58
            ink=TEAL if c=="B3" else BLUE if c=="B1" else "627C94"
            t(43,y,133,40,name,21,ink,True)
            s.box(180,y+8,571,25,PALE)
            s.box(180,y+8,571*val["numerator"]/val["denominator"],25,ink)
            t(770,y,140,41,frac(c,"recall_at_5"),23,ink,True,"r")
        s.box(42,321,875,1,RULE)
        t(44,335,425,30,"Hybrid minus Dense",18,NOTE)
        t(44,368,425,43,"+18.75 pp    [6.90, 32.00]",24,TEAL,True)
        t(500,335,414,30,"Hybrid minus BM25",18,NOTE)
        t(500,368,414,43,"−1.56 pp    [−4.35, 0.00]",24,BLUE,True)
        s.take("All 64 requests already had a standard and year. Brackets show paired 95% intervals.")
    if i==12:
        s.lead("How often did a target reach the first five positions?")
        labels=[("named-technical","ID + technical language"),("named-plain","ID + everyday language"),
                ("open-technical","No ID + technical language"),("open-plain","No ID + everyday language")]
        for x,name in zip([424,602,778],["BM25","Dense","Hybrid"]):
            t(x,117,139,33,name,20,NAVY,True,"ctr")
        palette={12:"103956",11:"1C4E69",10:"285F76",9:"286877",8:"347079",6:"AACBD4",2:"E4EEF0"}
        for j,(key,label) in enumerate(labels):
            y=154+j*53
            t(43,y,373,50,label,20,TEAL if j==3 else NAVY,j==3)
            for x,mode in zip([424,602,778],["bm25","dense","hybrid"]):
                val=EXTRA[key][mode]["hits"]
                s.box(x,y,139,50,palette[val])
                t(x+3,y,133,49,f"{val}/12",20,WHITE if val>=8 else NAVY,True,"ctr")
        t(44,377,872,35,"All 48 queries       BM25  29       Dense  36       Hybrid  41",20,NAVY,True)
        s.take("Hybrid found more targets. Dense had slightly higher MRR@5, 0.597 versus 0.590.")
    if i==13:
        s.lead("The main corpus had no competing editions of the same standard.")
        s.table(42,137,[389,242,245],[
            ["Main experiment","B3   Check on","A1   Check off"],
            ["Wrong-edition answers","0/68","0/68"],
            ["Early stops for absent editions","4/4","0/4"],
            ["Generation calls on those items","0","4"]],48,1,17.8)
        t(44,346,867,64,"In a separate clause lookup with identifiers, BM25 found the right clause and year first in 13/16 searches without a year filter and 16/16 with it.",18.5)
        s.take("The test shows an earlier stop. It cannot establish fewer wrong-edition answers.")
    if i==14:
        s.lead("Unanswerable items contributed 50 candidate passages.")
        for x,value,desc in [(99,"50","entered"),(398,"22","removed"),(697,"28","survived")]:
            t(x,130,164,70,value,44,TEAL if x==697 else BLUE,True,"ctr")
            t(x-16,201,196,34,desc,20,NAVY,True,"ctr")
        t(298,137,64,55,"−",37,NOTE,True,"ctr")
        t(598,137,64,55,"=",37,NOTE,True,"ctr")
        s.table(42,266,[388,244,244],[["Provisional outcomes","B3   Gate on","A2   Gate off"],["Unsupported answers","1/80","1/80"],
                ["Justified refusals or clarifications","14/16","14/16"],["False refusals","0/64","0/64"]],37,1,17.5)
        s.take("Four questions lost all candidates. Unsupported answers and refusal counts stayed the same.")
    if i==15:
        t(42,72,421,38,"A   How long is the specimen?",21,TEAL,True)
        t(494,72,423,38,"B   How heavy is it?",21,GOLD,True)
        s.image(SHOTS/"G4-outcomes.png",45,117,870,298,"Same passage. The measured length answers the first question. The reader holds the mass response.")
        s.take("Both passed the gate. The revised display check caught the second draft on replay.")
    if i==17:
        s.lead("A new display check was replayed on 64 archived B3 answers.")
        t(44,132,310,104,"12 of 64",52,GOLD,True)
        t(45,237,305,65,"would be withheld\nby the new check",22,NAVY,True)
        t(45,322,307,85,"Nine had previously received full credit in the provisional grading.",17.8,DARK)
        s.image(SHOTS/"041.png",364,122,551,202,"A recorded warning about a measurement and a reference to the original page.")
        t(367,334,544,74,"Separate Pro replay of 041   An uncertain sign sends the reader to file page 10 to check the instrument precision.",17.8,NAVY)
        s.take("A hold can catch a mismatch or hide a useful response. The source must stay accessible.")
    if i==18:
        s.lead("The contribution is a traceable answer and a reason to stop.")
        row(s,130,"Retrieval","Start locally with BM25 when the scope is known. Test Hybrid further on informal questions.")
        row(s,207,"Edition","Stop early when the year is missing from the collection. Competing full editions still need testing.")
        row(s,284,"Evidence","Keep the original passage visible. A score alone cannot verify a condition, object or unit.")
        t(43,364,872,46,"Next study     Fresh questions, verified editions and source-by-source review",19.5,TEAL,True)
        s.take("Use the system for document study and lookup only.",BLUE)
    if i>MAIN:
        extra(i,s)


def extra(i,s):
    t=s.text
    if i==20:
        rows=[["Measure"]+COLS]
        for name,key in [("Recall@5","recall_at_5"),("Complete answer","answer_correctness"),("Claim support","citation_support"),
                ("Wrong edition","wrong_edition_rate"),("Justified stop","refusal_recall"),("False refusal","false_refusal"),
                ("Unsupported answer","unsupported_answer_incidence")]:
            rows.append([name]+[frac(c,key) for c in COLS])
        s.table(42,85,[252,124,125,125,125,125],rows,41,3,17.5)
        s.take("Only Recall@5 here uses the stored ranks alone. Judgements of answer quality remain provisional.")
    if i==21:
        s.lead("Hybrid score     (1 − w)B + wD")
        row(s,129,"Normalisation","Scale BM25 and cosine separately within each query. Positive constants map to one. Other constants map to zero.")
        row(s,204,"Weight","0.25, 0.50 and 0.75 tied on development Recall@5 and MRR@5. The planned tie rule selected 0.50.")
        row(s,279,"Evidence Gate","Keep a candidate with distinct token coverage ≥ 0.20 or raw cosine ≥ 0.50. Empty-set coverage is zero.")
        row(s,354,"Selection","12 pairs ranked by mean passage F1, then by fewer false refusals and higher precision.")
        s.take("Selected mean passage F1 was 0.325. Many unrelated passages were still admitted.")
    if i==22:
        s.lead("B3 on the 64 answerable items")
        v=ANALYSIS["retrieval_vs_correctness"]["B3"]
        assert v==dict(hit_correct=56,hit_other=5,miss_correct=1,miss_other=2)
        s.table(42,135,[325,207,222,122],[["Designated passage","Full credit","No full credit","Total"],
                 ["Hit in top five","56","5","61"],["Miss","1","2","3"],["Total","57","7","64"]],46,1,18)
        t(43,338,864,70,"Case 008   The target was on file page 6. Evidence on pages 8 and 14 jointly covered the installation and the efficiency to measure.",19,NAVY)
        s.take("The original score remains a retrieval miss and a provisionally correct answer.")
    if i==23:
        s.lead("An ambiguous rubric and an unrecoverable first draft")
        for x,head,detail,outcome in [(43,"051   What counts as complete?",
            "The question asks for a speed range (0–10 km/h). The frozen rubric also requires smooth running without vibration or creeping.",
            "Range only     +1 correct in every arm\nB3 would change from 57/64 to 58/64."),
            (503,"059   Why did the citation fail?",
            "All five first attempts failed citation validation. The exact rejected quotations were not retained in November.",
            "A later Flash quote had 5 characters.\nThe validation rule requires at least 8.")]:
            t(x,139,414,44,head,21,BLUE,True)
            t(x,196,410,110,detail,19,NAVY)
            s.box(x,316,406,1,RULE)
            t(x,328,406,81,outcome,17.5,DARK,True)
        s.take("Preserve the frozen rule. Keep later explanations separate from the original failure.")
    if i==24:
        s.lead("The gate admitted all four sufficient and all four insufficient inputs.")
        s.table(42,139,[252,296,328],[["What changed","Model on insufficient input","Current display decision"],
            ["G1   Device","Gave the other device’s limit","Hold for device mismatch"],
            ["G2   Adjacent clause","Declined","Show the refusal"],
            ["G3   Test condition","Declined","Show the refusal"],
            ["G4   Physical quantity","Returned a length for mass","Hold for quantity mismatch"]],48,2,16.8)
        s.take("The model declined twice. The display checks held two drafts. The gate rejected none.")
    if i==25:
        with (BASE/"tables/latency.csv").open(encoding="utf-8-sig") as f:
            stats={(r["arm"],r["stage"]):r for r in csv.DictReader(f)}
        lines=[["Arm","Retrieval","Generation","Total","Total p95"]]
        for label,arm in zip(["BM25","Dense","Hybrid","Edition off","Gate off"],COLS):
            lines.append([label]+[f"{float(stats[arm,stage]['median_ms']):,.0f}" for stage in ("retrieval","generation","total")]
                         +[f"{float(stats[arm,'total']['p95_ms']):,.0f}"])
        s.table(42,94,[186,165,190,150,185],lines,44,3,18.5)
        t(42,371,875,46,"The first three timing columns show medians. All times are in milliseconds.",17.7,NOTE)
        s.take("Local BM25 reduces external processing. Reproducing archived statistics uses no API calls.")
    if i==26:
        for y,section,body in [
            (83,"Retrieval","[1] Lewis et al., RAG, NeurIPS 2020.     [3] Robertson and Zaragoza, BM25, 2009.\n[4] Karpukhin et al., DPR, EMNLP 2020.     [5] Chen et al., M3, ACL Findings 2024.\n[6] Bruch, Gai and Ingber, hybrid fusion, ACM TOIS 2024."),
            (217,"Limits","[2] Russo et al., railway engineering RAG, arXiv:2607.01244v2, 2026.\n[7] Stuhlmann et al., VersionRAG, arXiv:2510.08109v2, 2026.\n[8] Joren et al., Sufficient Context, ICLR 2025.     [9] Gao et al., ALCE, EMNLP 2023."),
            (350,"Sources","[10] TB/T 2074–2020, fittings test methods, PDF file pp. 6, 8, 10 and 14.\n[11] TB/T 2180–2018, inspection and maintenance vehicle, PDF file pp. 8–9.\n[12] TB/T 2809–2017, contact wires, DOCX paragraph 198.")]:
            t(43,y,121,38,section,19,BLUE,True)
            t(170,y,748,104,body,16.6,DARK)
            if y<350:
                s.box(43,y+115,873,1,RULE)


if __name__=="__main__":
    assert len(CARDS)==26 and len([c for c in CARDS if c["seconds"]])==MAIN
    assert ANALYSIS["generated_slots"]=={"B1":72,"B2":73,"B3":70,"A1":74,"A2":74}
    result=build(CARDS,draw)
