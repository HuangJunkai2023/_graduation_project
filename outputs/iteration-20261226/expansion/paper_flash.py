"""Targeted native Word edits for the existing Leeds report and the unsigned assembly.

The source report holds the institutional styles, template drawings and equation.
Only word/document.xml may change. Run with the bundled document Python + lxml.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import csv
import json
import re
from lxml import etree as E

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
ROOT=PARENT.parents[1]
WORK=ROOT/"project/qa_system/runtime/iteration-20261226/flash-submission"
OUT=HERE/"completion"
REFERENCES=[PARENT/"report"/(n+".docx") for n in ("OCS_Final_Report_EN","OCS_Submission_Review_Draft")]
STEMS=["OCS_Final_Report_Flash_EN","OCS_Submission_Flash_Review_Draft"]
HASHES=["52d7c3cf72e0233a656d147f145ec393daf80a89042342e6b0d8c65f30f73ab8",
        "c4df5a8e3bdcd839475447ee396b9583c1bf5653a03ed14f7a9a9e40c136f0c7"]
FORM=next((ROOT/"@26-27新版资料").glob("3.Final*docx"))
FORM_SHA="5bf90d04ec795552b0855c6ed43a12395de5e2deacfebb56cb77c103af210a45"
W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
W14="{http://schemas.microsoft.com/office/word/2010/wordml}"
DOC="word/document.xml"

def sha(p):
    return sha256(Path(p).read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def package(file):
    with ZipFile(file) as z:
        return {n:z.read(n) for n in z.namelist()}

def body(doc):
    return E.fromstring(doc[DOC]).find(W+"body")

def tx(el):
    return "".join(x.text or "" for x in el.findall(".//"+W+"t"))

def put(p,text):
    runs=p.findall(".//"+W+"t")
    assert len(runs)==1,(tx(p)[:40],len(runs))
    runs[0].text=text

def check_numbers():
    base=load(ROOT/"outputs/research/closing-experiment/measured_results.json")["configurations"]
    assert [(x,base[x]["answer_correctness"]["numerator"]) for x in ("B1","B2","B3","A1","A2")]==[
        ("B1",59),("B2",45),("B3",57),("A1",58),("A2",58)]
    assert all(v["citation_coverage"]["value"]==1 for v in base.values())
    m=load(HERE/"tables/summary.json")
    assert m["seal"]==sha(HERE/"receipts/provisional.json")
    c=m["cost"]
    assert (c["chats"],c["requests"],c["tokens"],c["vector_tokens"])==(692,812,1097230,3955)
    assert (c["cache_hit"],c["cache_miss"],c["out_tokens"])==(525678,476876,94676)
    assert c["failures"]==0 and round(c["est_cny"],3)==0.866
    t={ (r["population"],r["arm"]):r for r in m["overview"] }
    a,b=[t["original",x] for x in ("B3","D0")]
    assert (a["supported"],a["claims"],a["held_a"],a["correct"],b["correct"],b["displayed_a"])==(101,105,9,52,6,53)
    assert (a["refusal_ok"],a["clarify_ok"],b["refusal_ok"],b["clarify_ok"])==(12,4,8,4)
    assert [t["original",k]["correct"] for k in ("B1","B2","B3","A1","A2")]==[53,41,52,52,51]
    assert [t["original",k]["calls"] for k in ("A1","B3","A2")]==[72,68,72]
    assert m["mechanisms"]["A2_same_generation_input"]["answerable"]==64
    assert t["original","A1"]["missing_wrong_sent"]==4
    assert m["stability"][1]["rounds"]==[18]*5 and m["stability"][1]["all_five"]==18
    assert m["stability"][0]["rounds"]==[2,3,3,3,2]
    assert [m["stress"][i]["correct"] for i in ("mixed","gold")]==[7,7]
    assert m["stress"]["foil"]["gate_pass"]==7 and m["stress"]["foil"]["decline"]==8
    p=[r for r in m["paired"] if r["reference"]=="D0" and r["endpoint"]=="strict_complete"]
    assert [[q["n"],q["groups"],q["wins"],q["losses"]] for q in p]==[[64,36,46,0],[32,26,25,0]]
    assert [round(p[0][k],1) for k in ["diff_pp","lo_pp","hi_pp"]]==[71.9,59.7,83.9]
    r=load(HERE/"tables/robustness.json")["analysis"]
    assert len(r["transfer"]["by_document"])==8 and len(r["core"]["by_document"])==5
    assert [round(r["core"][k],1) for k in ("min_remaining_pp","max_remaining_pp")]==[69.8,78.3]
    assert b["generous"]==27 and a["complete_supported"]==48
    assert t["transfer","B3"]["complete_supported"]==27
    return t


# Existing paragraph indices are locked by hash. An assembly has 11 preceding paragraphs.
EDITS={
3:"Abstract—A railway standards search can find the right page but return a limit for the wrong device. This project links answers about overhead contact systems (OCS) to specific passages. In 400 first attempts across five configurations, BM25 retrieved the target for 62 of 64 answerable questions, Dense for 49 and Hybrid for 61. Edition filtering stopped four requests for unavailable editions. An evidence screen saved four calls without reducing observed unsupported answers. In a separate comparison using DeepSeek Flash, the full system gave 52 complete answers and the model alone gave six. Only 48 of the 52 had support for every claim. One AI assistant prepared the questions and assessed the outputs. These judgements remain provisional.",
6:"Retrieval-augmented generation (RAG) supplies passages to a model [1]. A railway case study describes consultation of technical regulations [2]. A Chinese OCS query adds a practical test. Can a reader identify the requested edition and check the exact condition behind each answer? This system supports document study. It cannot determine regulatory applicability or authorise engineering work.",
7:"BM25 rewards shared terms [3]. Dense retrieval can recover paraphrases [4], [5]. Their combination [6] might help when readers omit identifiers, yet it can displace an exact keyword match. VersionRAG tracks document history [7]. The smaller collection here supports a narrower intervention, restricting the search by standard and year. Work on context sufficiency [8] and citations [9] motivates two separate checks. Does a passage answer this question, and does the quoted text support the claim?",
8:"The aim is to trace answers to permitted standards. RQ1 asks whether Hybrid improves recall over BM25 and Dense. RQ2 asks whether edition filtering reduces answers that use another edition. RQ3 asks whether an Evidence Gate reduces unsupported answers without excessive refusal. Section V evaluates the five objectives.",
11:"The index contains 25 standards in 15 files and 3,341 text chunks, each with a vector. A digest links each chunk to its file. The importer preserves standard, year and location, using file pages for PDF and paragraphs or table rows for DOCX. It segments within these locations using a 600-character window with up to 80 characters of overlap. SQLite stores the index. The interface checks the file digest before opening a PDF at the cited page.",
24:"The proposal specified manual checking. The same AI assistant prepared the questions, reviewed candidate passages and provisionally graded the answers against the sources. Configuration labels were hidden. A later masked check of 48 outputs from 24 questions also used software assistance. Neither check provides independent validation. A shared misunderstanding of a clause can make both the question and the grade wrong.",
31:"Recall@5 credits a designated evidence match in the five pre-gate results. MRR@5 uses the reciprocal of its first rank and zero for a miss. Both use 64 answerable questions. A complete answer must include every required fact with the right device, edition, quantity and conditions. Errors and refusals score zero. Citation coverage counts claims with citations. Support assesses whether the cited spans jointly back each claim.",
44:"All displayed claims had a citation. Table II shows how many had semantic support. B3 and A1 both recorded 0/68 wrong-edition answers. Of 64 available requests B3 answered 62 and A1 answered 63. B3 stopped four requests for missing editions before generation. A1 made four additional calls but returned no answers to them. There was no competition between two full editions of one standard. A zero paired interval reflects the absence of observed errors.",
57:"Two earlier diagnostics used different endpoints. An archived-prompt replay compared Flash and V4 Pro on 70 inputs. On 64 answerable items, 50 and 56 outputs passed validation and matched an eight-character reference span at the designated location. That proxy cannot determine correctness. The wording and fixed-passage studies in Section IV-C required 56 embedding and eight generation calls. Neither exercise replaces the November first attempts.",
60:"O1 was partly met. The 25 indexed standards fall within the target of 20–30. Neither of the two intended edition pairs was searchable in full. Excluding scan-only copies avoided silent extraction errors but left no test with two full editions competing. A catalogue entry can verify an identifier without supplying searchable text.",
61:"O2 delivered an integrated local system. A reader can clarify a follow-up, check the year and return to a cited PDF page or DOCX paragraph. O3 met the planned allocation and freeze requirements. Manual verification is outstanding. The review tool separates answers from citations, masks prior grades and preserves disagreements. It prevents an incomplete review from replacing preliminary grades.",
62:"O4 completed five comparisons. November B3 reached 95.3% for Recall@5, 89.1% for complete answers and 87.5% for justified non-answers against the 80% targets. Claim support reached 99.3% against 90% and false refusal was 0% against a 10% maximum. Only recall follows directly from the designated targets and stored rankings. The other rates depend on provisional judgements.",
63:"RQ1 has a mixed answer. Hybrid gained over Dense, but BM25 found one more target in the main test. The informal wording comparison favours retaining Hybrid as an option. Its twelve facts cannot establish a default for all queries. For RQ2, earlier detection of missing editions prevented mismatched passages from reaching Flash. Neither setting produced a wrong-edition answer. For RQ3, the gate saved calls but left unsupported answers at 1/80 in both November settings. It cannot establish that the evidence answers the question.",
64:"The December comparison favours consulting the library. B3 supplied 46 more complete answers than D0. Yet only 48 of 64 met both the content and citation tests. The reader still needs the source page. O5 remains open. The software, analysis and demonstration footage are available. Personal review, approved Portfolio evidence, narration and scheduled course activities still need confirmation. Repeated measurements cannot replace a second reader or complete edition pairs.",
66:"The main contribution is a trace from each question through the search results to a visible claim or a documented reason to stop. For 008 it reveals useful evidence outside the scoring key. For 050 it separates the wrong device from the right numerical limit. For 059 it identifies a failed citation check and the limits of the surviving logs. Each calls for a different repair.",
68:"First, check the 100 questions and 296 primary records against the originals. Retain every disputed judgement and report changed scores alongside their predecessors. Next, collect independently worded queries. A new edition experiment should pair changed and unchanged clauses from two permitted full editions, reverse document order and measure both wrong-year answers and lost coverage. A new test of display checks needs unseen examples with neighbouring devices and valid boundary values.",
70:"Question 051 changed how I would write a benchmark. It asks for a speed range, but the scoring key also requires smooth running without vibration or creeping. All five answers lost credit. Counting the range alone would raise November B3 from 57 to 58 and every comparator by one. The ordering survives even though the score changes. I would ask a reader to answer from the question alone before agreeing the required facts.",
71:"The extracted text on file page 10 of [10] damaged a plus-or-minus sign. A warning and a link to the page let the reader inspect it. The same caution has a cost. On replay, the display rule held 11 of 62 archived Hybrid answers to answerable questions and one of two partial answers to ambiguous questions. Nine held outputs had previously earned full credit. I would measure useful answers lost alongside incorrect answers blocked.",
72:"November logs omitted rejected drafts for 059. December requests have receipts. This changed what could be investigated after a failure. I would plan the evidence needed for diagnosis before the first run and set a retention period for sensitive material. Reserving time for a second reader matters more than adding another round of generation.",
73:"A local BM25 search limits disclosure and delay. Vector search offers an alternative for informal wording. Fewer external calls can reduce processing, but this study did not measure emissions. The controls paired colour with text and worked by keyboard at widths of 768 and 1,024 pixels in Chrome. User testing with assistive technology remains necessary.",
76:"Prof. Deqing Huang supervised the project. Codex assisted with software development, benchmark preparation, preliminary assessment, analysis and report drafting. The source collection follows the project permission record. Independent expert validation remains outstanding."
}

DESIGN=[
(35,"D. Separate comparison with direct answers"),
(31,"On 26 December 2026 a separate protocol fixed two ways to use DeepSeek Flash. D0 received the question and prior user turns. It could decline or clarify without documents or a citation requirement. B3 used Hybrid retrieval, an evidence prompt and revised display checks. Both used deepseek-flash in non-thinking mode at temperature zero. The comparison includes prompt and validation differences."),
(31,"The primary December comparison used all 64 answerable questions again. Each arm received the same content rubric. A partial answer, withheld draft or refusal scored zero. The assessment first compared visible facts and then checked each claim against its cited text. Masking hid the configuration labels, although wording could reveal a condition. The 744 attempts mapped to 416 distinct content records and 284 claim checks. The same assistant applied the rules. The manual review requirement remains open."),
(31,"For this contrast the 64 paired items span 36 groups. The bootstrap follows Section III-C but draws only those 36 groups. A second set covers 32 answerable questions on eight indexed documents with no answerable targets in either original split. It also includes eight new refusal or clarification cases. Prior access to the library limits generalisation.")
]
EXTENSION=[
(35,"E. How much did the full system add?"),
(31,"On the original questions, B3 produced 46 complete answers that D0 missed. Both succeeded on six, neither succeeded on twelve and D0 had no exclusive successes. The paired improvement was 71.9 percentage points (95% interval 59.7 to 83.9). Table III keeps the evaluation of answer content separate from the support for its citations."),
("table",None),
(31,"Shown includes partial answers. Full requires every requested fact. Backed means a full answer with support for every claim. Citation support does not apply to D0."),
(31,"Of 55 B3 answers shown, 52 met the content rubric. Four of those 52 lacked support for at least one claim. A strict reader could therefore accept 48/64 answers on both criteria. Nine withheld drafts and three incomplete answers account for the other twelve failures on content. As a separate outcome, B3 handled 12/12 refusal cases and 4/4 clarification cases appropriately, against 8/12 and 4/4 for D0."),
(31,"For example, question 003 asks what the tightening torque test checks. D0 added a holding period that the cited definition in [10, file p. 6] does not specify. B3 linked the loading method and inspection criteria to separate quotations from the definition. The scoring rule penalises unsupported extra detail even when some facts are correct."),
(31,"On the new questions the difference was 25 of 32 answers. B3 missed four targets and declined those four questions. The new set challenges reliance on the five original test documents, but the same author and library still shape what counts as a good answer."),
(31,"Two checks explored sensitivity after scoring. Excluding the questions for each original document in turn left differences of 69.8 to 78.3 percentage points. The index did not change. A deliberately asymmetric rule credited D0 for incomplete, partial or overextended responses while requiring full citation support from B3. The comparison narrowed to 48/64 versus 27/64. Neither exercise estimates how often a human reviewer would disagree."),
(35,"F. Where the checks helped and failed"),
(31,"The December controls kept the ranking settings fixed. B1, B2 and B3 answered 53, 41 and 52 of 64 questions completely. With no edition check, A1 sent passages from another year in all four missing-edition cases. Flash declined each one. B3 and A2 made 68 and 72 calls respectively. On all 64 answerable items their generation inputs matched, yet they scored 52 and 51. The gate cannot explain that difference."),
(31,"For a stratified sample of 20 questions, four more runs followed the first. With identical inputs across the five runs, B3 consistently answered the same 18 completely and withheld the other two. D0 gave between two and three complete answers per run. Repeats measure output variation. They do not enlarge the sample."),
(31,"Eight further questions each received a target passage alone, both a target and a distractor, or a distractor alone. The experiment bypassed the gate and computed its decisions separately. Seven of eight distractors would pass. Flash declined all eight when given only a distractor. With a target present, seven answers in each condition earned full credit. The same device question triggered both holds. The drafts retained the requested boundary, but neither reached the reader."),
(31,"The December study scheduled 480 attempts on the original 80 questions, 160 additional repeats, 80 attempts on new questions and 24 evidence probes. Local decisions avoided 52 calls. All 692 Flash and 120 embedding requests completed. Flash used 525,678 cached input tokens, 476,876 uncached and 94,676 output. Off-peak rates [13] imply CNY 0.866 for this batch of chat requests. This estimate excludes embeddings and earlier runs. The original GBP 50 budget had a GBP 40 review point."),
(31,"These December results use stricter display checks than the November study. The provider also serves a model alias that can change over time [13]. Comparing 52/64 with November’s 57/64 cannot isolate the effect of a software revision.")
]

EXTRA_REFLECTION=[
(31,"Explaining the device error also exposed a communication problem. Saying that the citation matched made a weak answer sound reliable. Placing the two device names and their boundary conditions side by side lets a reader test the distinction immediately. For future reviews I would bring one traceable failure as well as the aggregate scores and ask the reviewer to identify the first point at which the evidence stopped supporting the answer.")
]
LO_EVIDENCE=[
"II-B defines cosine similarity and term coverage.",
"IV-A contrasts a location miss with a device error.",
"III-C and Fig. 2 use paired group resampling.",
"I connects version and support studies to separate checks.",
"II-A excludes scans and retains page identity.",
"Fig. 1 links retrieval and generation to a source.",
"V-D weighs disclosure and computation in remote lookup.",
"III-A discloses the shared writer and assessor.",
"IV-B and V-A limit claims about competing editions.",
"II-C checks permissions and isolates the frozen data.",
"V-D reports keyboard and viewport checks.",
"IV-D traces citation failures through recovery.",
"II-A and II-C combine SQLite, PDF, DOCX and Streamlit.",
"III-B fixes the experiment. IV-F reconciles calls and cost.",
"V-D explains one failure using two device limits.",
"V-D uses 051 to revise how scoring keys should be written."
]


def duplicate(seed,tag):
    n=deepcopy(seed)
    for j,node in enumerate(n.iter(W+"p")):
        node.set(W14+"paraId",sha256(f"flash-report-{tag}-{j}".encode()).hexdigest()[:8].upper())
    for node in list(n.iter()):
        if E.QName(node).localname in ("bookmarkStart","bookmarkEnd"):
            node.getparent().remove(node)
    return n


def appendix_table(source,caption,t):
    caption=duplicate(caption,"caption3")
    positions=caption.findall(".//"+W+"t")
    assert len(positions)==2
    positions[0].text="TABLE III"
    positions[1].text="December Flash results on answerable questions"
    table=duplicate(source,"Table3")
    matrix=[["Set","Arm","Shown","Full","Backed"]]
    for key,title in [("original","Original"),("transfer","New")]:
        for arm in ("D0","B3"):
            row=t[key,arm]
            matrix.append([title,arm]+[
                "N/A" if row[k] is None else f"{row[k]}/{row['answerable']}"
                for k in ("displayed_a","correct","complete_supported")])
    assert matrix[2]==["Original","B3","55/64","52/64","48/64"]
    widths=[1180,760,1020,980,1040]
    for w,el in zip(widths,table.find(W+"tblGrid")):
        el.set(W+"w",str(w))
    for j,tr in enumerate(table.findall(W+"tr")):
        if j>=len(matrix):
            table.remove(tr)
            continue
        for k,cell in enumerate(tr.findall(W+"tc")):
            cell.find("./"+W+"tcPr/"+W+"tcW").set(W+"w",str(widths[k]))
            put(cell,matrix[j][k])
            pp=cell.find(".//"+W+"pPr")
            jc=pp.find(W+"jc")
            if jc is None:
                jc=E.SubElement(pp,W+"jc")
            jc.set(W+"val","right" if k>1 else "left")
    return caption,table


def edit(which,t):
    src=REFERENCES[which]
    assert sha(src)==HASHES[which] and sha(FORM)==FORM_SHA
    original=package(src)
    root=E.fromstring(original[DOC])
    block=root.find(W+"body")
    offset=11 if which else 0
    ps=block.findall(W+"p")[offset:offset+90]
    assert len(ps)==90 and tx(ps[58])=="V. Conclusion" and tx(ps[89]).startswith("[12]")
    tbls=block.findall(W+"tbl")[-3:]
    assert len(tbls[1].findall(W+"tr"))==6 and len(tbls[-1].findall(W+"tr"))==17
    form=body(package(FORM))
    terms=duplicate(form.findall(W+"p")[17],"terms")
    assert tx(terms).startswith("Index Terms")
    terms.findall(".//"+W+"t")[1].text="— Citation support, hybrid retrieval, overhead contact systems, question answering, railway standards."
    ps[3].addnext(terms)
    for i,s in EDITS.items():
        if s is not None:
            put(ps[i],s)
    # Keep a heading with at least two lines of the new subsection. The original
    # template disables widow control on most body paragraphs.
    for i in (72,):
        ps[i].find(W+"pPr/"+W+"widowControl").set(W+"val","1")
    def insert(before,content):
        for idx,(base,detail) in enumerate(content):
            if base=="table":
                for el in appendix_table(tbls[1],ps[43],t):
                    ps[before].addprevious(el)
                continue
            p=duplicate(ps[base],f"{before}-{idx}")
            if base==31:
                p.find(W+"pPr/"+W+"widowControl").set(W+"val","1")
            put(p,detail)
            ps[before].addprevious(p)
    insert(34,DESIGN)
    insert(58,EXTENSION)
    insert(74,EXTRA_REFLECTION)
    lo=next(k for k in form.findall(".//"+W+"tbl") if len(k.findall(W+"tr"))==17 and "LO16" in tx(k))
    for row,official,evidence in zip(tbls[2].findall(W+"tr")[1:],lo.findall(W+"tr")[1:],LO_EVIDENCE):
        cells=row.findall(W+"tc")
        put(cells[1],tx(official.findall(W+"tc")[1]).strip().replace("Environmental/Societal", "Environmental/ Societal").replace("Materials/Technologies","Materials/ Technologies"))
        put(cells[2],evidence)
    ps[74].findall(".//"+W+"t")[0].text="TABLE IV"
    for idx,ref in [(79,"2607.01244"),(84,"2510.08109"),(85,"2411.06037")]:
        current=tx(ps[idx])
        assert ref in current
        put(ps[idx],current.rstrip(".")+", doi: 10.48550/arXiv."+ref+".")
    web=duplicate(ps[89],"price")
    put(web,"[13] DeepSeek, “Models and pricing,” DeepSeek API Docs, accessed Dec. 26, 2026. [Online]. Available: https://api-docs.deepseek.com/zh-cn/quick_start/pricing/")
    ps[89].addnext(web)
    path=WORK/(STEMS[which]+".docx")
    changed=E.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
    with ZipFile(src) as zin, ZipFile(path,"w") as zout:
        for entry in zin.infolist():
            zout.writestr(entry,changed if entry.filename==DOC else original[entry.filename])
    rebuilt=package(path)
    assert set(rebuilt)==set(original)
    assert [k for k,v in original.items() if rebuilt[k]!=v]==[DOC]
    assert sha(src)==HASHES[which]
    b=body(rebuilt)
    assert len(b.findall(".//{*}oMath"))>=1
    assert len(b.findall(".//{*}drawing"))==(9 if which else 3)
    assert len(b.findall(".//{*}sectPr"))==(5 if which else 2)
    assert len(b.findall(".//{*}tbl"))==(9 if which else 4)
    for word in ("Index Terms","TABLE IV","V. Conclusion","D. Reflection","[13] DeepSeek","LO16"):
        assert word in tx(b),word
    return path


if __name__=="__main__":
    WORK.mkdir(parents=True,exist_ok=True)
    t=check_numbers()
    for n in [0,1]:
        f=edit(n,t)
        print(f.name,sha(f))
