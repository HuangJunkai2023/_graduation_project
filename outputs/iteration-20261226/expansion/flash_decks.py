"""Extend the current SWJTU midterm and viva packages without touching either source.

Uses the project's native editable XML writer. Each new page inherits an existing
body layout. Refresh only registered demo captures, labels and related speaker notes.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
import argparse
import json
import sys
import uuid
import re

HERE=Path(__file__).resolve().parent
D=HERE.parent
ROOT=D.parents[1]
OUT=HERE/"defense"
MID=ROOT/"docs/OCS_Midterm_Defense_EN.pptx"
VIVA=D/"viva/OCS_Viva_EN.pptx"
TEMP=ROOT/"project/qa_system/runtime/iteration-20261226/flash-slides"
sys.path.insert(0,str(ROOT/"outputs/midterm-2027-01-04/source"))
sys.path.insert(0,str(D/"viva"))
from panel_objects import (E,el,xml,rel,Page,A,P,C,R,PK,CT,NS,BLUE,NAVY,GREY,WHITE,TEAL,
                          SKY,SAND,MINT,RUST,LIGHT,lines,edit_chart,openpyxl)
from talk import CARDS
from panel_copy import ROWS as MID_NOTES
DIGESTS={MID:"4c530d8909e17d8484f13169605205818b4bf73740ad3140e169e64388543882",
         VIVA:"3d00bffc86713ce789fbae531086e41f8d79bc4a2f8384a76d8e2dcc53859fd8"}
NAMES=["OCS_Midterm_Flash_EN","OCS_Viva_Flash_EN"]
PAGES={"midterm":[14,15,16,17],"viva":[16,28,29,30]}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def blob(path):
    assert digest(path)==DIGESTS[path],f"Changed source. Review {path.name} before updating the hash."
    with ZipFile(path) as z:
        return {k:z.read(k) for k in z.namelist()}


def read(p):
    return json.loads((HERE/p).read_text(encoding="utf8"))


def facts():
    base=read("tables/summary.json")
    assert base["seal"]==digest(HERE/"receipts/provisional.json")
    records=read("receipts/all.json")
    assert (records["slots"],records["calls"])==(744,692)
    assert base["cost"]["models"]=={"deepseek-flash":692,"BAAI/bge-m3":120}
    r={row["arm"]:row for row in base["overview"] if row["population"]=="original"}
    t={row["arm"]:row for row in base["overview"] if row["population"]=="transfer"}
    assert [(r[k]["correct"],r[k]["answerable"]) for k in ("D0","B1","B2","B3","A1","A2")]==[
        (6,64),(53,64),(41,64),(52,64),(52,64),(51,64)]
    assert [r[k]["exact_hits"] for k in ("B1","B2","B3")]==[62,49,61]
    assert (r["B3"]["displayed_a"],r["B3"]["complete_supported"],r["B3"]["held_a"])==(55,48,9)
    assert [r[k]["missing_wrong_sent"] for k in ("A1","B3")]==[4,0]
    assert [(r[k]["wrong_edition"],r[k]["scoped_n"]) for k in ("A1","B3")]==[(0,68),(0,68)]
    assert [r[k]["calls"] for k in ("B3","A2")]==[68,72]
    assert base["mechanisms"]["A2_same_generation_input"]["answerable"]==64
    assert [(t[k]["correct"],t[k]["answerable"]) for k in ("D0","B3")]==[(3,32),(28,32)]
    pair=next(x for x in base["paired"] if x["population"]=="original"
              and x["reference"]=="D0" and x["endpoint"]=="strict_complete")
    assert [pair[k] for k in ("wins","losses","both","neither","groups")]==[46,0,6,12,36]
    assert [round(pair[k],1) for k in ("diff_pp","lo_pp","hi_pp")]==[71.9,59.7,83.9]
    g=read("tables/robustness.json")["analysis"]["core"]
    assert (round(g["min_remaining_pp"],1),round(g["max_remaining_pp"],1))==(69.8,78.3)
    assert g["full"]["D0_generous"]==27
    assert [(z["arm"],z["all_five"],z["rounds"]) for z in base["stability"]]==[
        ("D0",2,[2,3,3,3,2]),("B3",18,[18,18,18,18,18])]
    assert [(s["gate_pass"],s["decline"],s["correct"],s["held"]) for s in base["stress"].values()]==[
        (8,0,7,1),(8,0,7,1),(7,8,None,0)]
    return r


EXTRA=[
dict(title="Flash alone and the full system",seconds=40,
en="In December, I tested both systems on the same sixty-four answerable questions. Without documents or a citation requirement, Flash gave six complete answers. The full system gave fifty-two. In forty-eight of those, the citations supported every claim. The prompts and checks also differed, so we can only compare the whole systems. The same assistant wrote the questions and scored the answers. Human review is pending.",
cn="十二月，六十四道可答题都用同一个 Flash 模型来答。不给文档、也不要求引用时，有六道答全。用完整系统有五十二道。其中四十八道的每条主张还都能在引文里找到支持。两边的提示词和检查流程也有差别，所以只能比较两套完整做法。同一助手参与制题和初评，待本人逐条复核。",
cue="和十一月的 57/64 分开讲。十二月采用更新后的展示检查，不能把五题之差全归因于代码改动。这里的 64 不含另外 16 道拒答或澄清题。",
source="December Flash supplement, pp. 1–2. E1 and E4–5, tables/breakdown.csv, all rows. B3 minus D0, tables/paired.csv, strict_complete. Scores remain provisional."),
dict(title="Which checks changed the outcome?",seconds=0,
en="The search results did not make Hybrid the best method on these questions. BM25 found one more target. Removing the edition check sent material from a different year on four requests, but Flash still declined them. Removing the gate added four calls. Complete answers fell from fifty-two to fifty-one. Flash received identical inputs on all sixty-four answerable questions, so that difference cannot establish a gate effect.",
cn="先把三件事分开。指定标准和年份以后，BM25 比 Hybrid 多找中一道。关掉年版检查后，有四次把其他年份的材料发给模型，但模型都拒答了。关掉门控则多调用四次，答全数从五十二变成五十一。六十四道可答题在门控开关两侧的生成输入完全相同，差的一道题不能归功于门控。",
cue="A1 仍限制标准系列。A2 保留提示词、引文和异常检查。四次指的是两组各自相对 B3 的变化，不能相加当成一个配置的收益。",
source="December Flash supplement, p. 2. E1–2, tables/breakdown.csv and tables/mechanisms.csv. The 68 specified requests include four absent editions."),
dict(title="Can related text answer the question?",seconds=0,
en="I gave Flash three versions of the evidence for each of eight questions. With only a related passage, the gate would admit seven of the eight distractors, yet Flash declined all eight. The same question triggered a hold twice, once in each condition with the target passage. Both drafts preserved the requested limit, but neither reached the reader. Both scored zero.",
cn="每题分别只给正确段落、同时给正确段落和干扰段、只给干扰段。只给干扰段时，八段里有七段达到门控阈值，但 Flash 八次都拒答。两个装置都写到六百毫米。对同一道题，只给正确段落和同时给两段时，各有一次暂缓展示。两份草稿都保留了目标边界，但用户没看到，所以这两次都计零分。",
cue="实验直接指定送给模型的证据，旁路门控。七条是离线判断会放行，不能把模型自己拒答说成门控拦住。",
source="December Flash supplement, p. 3. E6, tables/fixed_evidence.csv. Diagnostic d01 and TB/T 2180–2018, PDF file p. 8, clauses 4.10.5 and 4.10.11.2."),
dict(title="How stable is the comparison?",seconds=0,
en="We repeated twenty questions with unchanged inputs. The system met the complete-answer rule on the same eighteen questions every round, and held the other two every time. The wording still varied. Dropping one document’s questions at a time left a substantial difference, but this does not remove the risk of shared grading bias.",
cn="二十道题各问五轮，完整系统每次都是同样十八道答全，另外两道每次都被暂缓展示。分数相同不代表措辞不变。再按文档轮流排除对应题目，差距仍然存在。这个分析可以看少数文档的影响，不能排除同一助手出题和评分带来的偏差。",
cue="五轮包含第一次。逐份排除只重算已评分的题目，检索库保持不变。区间只衡量这批题的变化，没有考虑评分误差。",
source="December Flash supplement, pp. 1 and 3. E3, tables/repeat.csv. Post-hoc question exclusions, tables/robustness.json. The paired bootstrap uses 36 groups and 2,000 draws with seed 3801.")
]

def draw(pg,k,viva):
    """Canvas measured in native 72 dpi points. Use the same template title and logo."""
    text=pg.text
    i=pg.i
    if viva:
        for child in list(pg.tree)[2:]:
            pg.tree.remove(child)
        pg.content.clear()
        pg.roles.clear()
        text(64,4,728,48,EXTRA[k]["title"],26,WHITE,True,role="Title")
    tag=["E1 and E4–5","E1–2","E6","E3 and sensitivity checks"][k]
    if k==0:
        text(40,68,880,41,"Both systems used Flash on the same 64 answerable questions in December 2026",20.5,BLUE,True,role="Subtitle")
        pg.heading(40,131,478,"Complete answers",21)
        pg.chart(6,34,168,474,169,"Complete answers out of 64")
        pg.rule(517,130,1,209)
        pg.heading(539,131,387,"Full system with Hybrid retrieval",20)
        for n,(number,metric) in enumerate([("55","answers reached the reader"),("52","met all content requirements"),("48","also had support for every claim")]):
            text(539,173+54*n,52,44,number,26,TEAL,True)
            text(598,174+54*n,330,44,metric,18.5)
        pg.rule(40,353,880)
        text(40,368,880,37,"On 32 new questions from the same library, Flash alone scored 3/32 and the system 28/32.",18,NAVY,True)
        text(40,407,880,38,"Flash alone had no documents or citation requirement. Prompts and checks also differed.",18)
        verdict="The same AI assistant wrote the questions and scored the answers. Human review is pending."
    if k==1:
        text(40,67,880,44,"December Flash comparison on the original 80 test questions",22,BLUE,True,role="Subtitle")
        pg.heading(40,127,392,"Search on 64 answerable items",20)
        pg.table(40,175,[160,115,120],[["Method","Top 5 hits","Complete"],
                 ["BM25","62","53"],["Dense","49","41"],["Hybrid","61","52"]],48,18,high=(3,),right=True)
        text(40,379,394,72,"BM25 found one more target than Hybrid when the standard and year were clear.",18)
        pg.rule(459,133,1,310)
        pg.heading(481,127,440,"What changed with each check?",20)
        text(481,172,438,34,"Edition filter",20,TEAL,True,role="Panel heading")
        text(481,208,438,82,"Without the filter, Flash saw another year\nin all 4 cases with a missing edition. Both\nsettings had 0/68 wrong-edition answers.",18)
        pg.rule(481,311,439)
        text(481,321,438,36,"Evidence Gate in the December rerun",19.5,TEAL,True,role="Panel heading")
        text(481,362,438,82,"The gate cut calls from 72 to 68.\nOn identical inputs, B3 scored 52/64 with\nthe gate and A2 scored 51/64 without it.",18)
        verdict="Both checks saved calls. These cases do not establish a reduction in answer errors."
    if k==2:
        text(40,68,880,40,"Eight questions, each with three sets of passages sent directly to Flash",21.5,BLUE,True,role="Subtitle")
        pg.table(40,132,[270,222,195,193],[["Evidence supplied","Complete answers","Model refusals","Display holds"],
              ["Target only","7/8","0/8","1/8"],["Target and distractor","7/8","0/8","1/8"],
              ["Distractor only","N/A","8/8","0/8"]],46,18.5,high=(3,),right=True)
        pg.heading(40,334,420,"The gate would admit 7 of 8",20)
        text(40,374,416,76,"The distractors looked relevant. Flash still declined every question when it saw only the distractor.",18)
        pg.rule(478,340,1,104)
        pg.heading(502,334,420,"One question triggered both holds",20)
        text(502,374,418,76,"Both drafts kept the requested 600 mm boundary. Neither reached the reader, so both scored zero.",18)
        verdict="The gate ran separately. Flash made the decision to decline in this test."
    if k==3:
        text(40,68,880,40,"December Flash comparison with unchanged inputs across five rounds",21.5,BLUE,True,role="Subtitle")
        pg.table(40,130,[202,88,88,88,88,88,238],
                 [["Complete answers","Run 1","Run 2","Run 3","Run 4","Run 5","Complete in every run"],
                  ["Flash alone","2","3","3","3","2","2/20"],["Full system","18","18","18","18","18","18/20"]],48,18.5,high=(2,),right=True)
        text(40,285,880,42,"Each round used the same 20 questions. The display checks held the same two answers each time.",18)
        pg.rule(40,337,880)
        pg.heading(40,346,397,"December E1 comparison",19.5)
        text(40,382,395,71,"On 64 questions, the gap was 71.9 percentage points. The paired 95% interval was 59.7 to 83.9 points.",17.5)
        pg.rule(478,350,1,98)
        pg.heading(515,346,406,"Sensitivity to document choice",19.5)
        text(515,382,405,71,"Excluding each document’s questions in turn left a gap of 69.8 to 78.3 points across five analyses.",17.5)
        verdict="The interval reflects variation across question groups. Grading uncertainty remains."
    if viva:
        text(40,457,880,32,verdict,16.5,TEAL,True)
        pg.rule(40,493,880)
        text(40,498,790,27,"December 2026 Flash supplement, "+tag+". Provisional assessment.",11,GREY,False,ital=True,role="Source")
        text(841,498,79,27,"16 / 20" if i==16 else "APP. "+str(i-20),12,BLUE,True,"r",role="Page")
    else:
        pg.ribbon(verdict,17.5 if k==0 else 18.5)


def notes(parts,idx,k,viva):
    card=EXTRA[k]
    name=f"ppt/notesSlides/notesSlide{idx}.xml"
    n=E.fromstring(parts[name])
    body=n.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
    for p in body.findall('{*}p'):
        body.remove(p)
    for fld in n.findall(".//{*}fld"):
        if fld.get("type")=="slidenum":
            fld.set("id","{"+str(uuid.uuid5(uuid.NAMESPACE_URL,"ocs-flash-"+str(viva)+"-"+str(idx))).upper()+"}")
            fld.find("{*}t").text=str(idx)
    for v in n.findall('.//{*}creationId'):
        if v.get("val"):
            v.set("val",str(2900100000+idx+int(viva)*100))
    lines(body,"Notes",13,BLUE,True,"l")
    main=viva and k==0
    lines(body,f"Slide {idx}    "+("40 seconds" if main else "Questions only"),11,GREY,True,"l",bullet=True)
    for lang in (("en","cn") if main else ("cn","en")):
        lines(body,card[lang],12,NAVY,False,"l",bullet=True,zh=lang=="cn")
    lines(body,"提示　"+card["cue"],11,TEAL,False,"l",bullet=True,zh=True)
    lines(body,"\n",8,NAVY,False,"l")
    lines(body,"Sources",12,BLUE,True,"l")
    lines(body,card["source"],10,GREY,False,"l",bullet=True)
    parts[name]=xml(n)


def partnames(i):
    return (f"ppt/slides/slide{i}.xml",f"ppt/slides/_rels/slide{i}.xml.rels",
            f"ppt/notesSlides/notesSlide{i}.xml",f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels")


def copy_page(parts,template,i):
    for j,(old,new) in enumerate(zip(partnames(template),partnames(i))):
        buf=parts[old]
        if j==1:
            buf=buf.replace(f"notesSlide{template}.xml".encode(),f"notesSlide{i}.xml".encode())
        if j==3:
            buf=buf.replace(f"slide{template}.xml".encode(),f"slide{i}.xml".encode())
        parts[new]=buf


def update_deck_info(parts,total,visible):
    properties=E.fromstring(parts["docProps/app.xml"])
    for k,v in [("Slides",total),("Notes",total),("HiddenSlides",total-visible)]:
        properties.find('{*}'+k).text=str(v)
    # Remove out-of-date optional title and word-count caches rather than attributing them to new slides.
    for key in ["TitlesOfParts","HeadingPairs","Words","Paragraphs"]:
        item=properties.find('{*}'+key)
        if item is not None:
            properties.remove(item)
    parts["docProps/app.xml"]=xml(properties)
    pres=E.fromstring(parts["ppt/presentation.xml"])
    rels=E.fromstring(parts["ppt/_rels/presentation.xml.rels"])
    types=E.fromstring(parts["[Content_Types].xml"])
    sl=pres.find('{*}sldIdLst')
    for i in range(len(sl)+1,total+1):
        rid="rIdFlash"+str(i)
        rel(rels,rid,"slide",f"slides/slide{i}.xml")
        sid=el(sl,P,"sldId",id=1+max(int(x.get("id")) for x in sl))
        sid.set("{"+R+"}id",rid)
        for name,kind in zip(partnames(i)[::2],["slide","notesSlide"]):
            el(types,CT,"Override",PartName="/"+name,ContentType=
               "application/vnd.openxmlformats-officedocument.presentationml."+kind+"+xml")
    targets={r.get("Id"):r.get("Target") for r in rels}
    assert [targets[sid.get("{"+R+"}id")] for sid in sl]==[f"slides/slide{i}.xml" for i in range(1,total+1)]
    if not any(x.get("Extension")=="xlsx" for x in types):
        default=E.Element("{"+CT+"}Default",Extension="xlsx",ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        types.insert(0,default)
    parts["[Content_Types].xml"]=xml(types)
    parts["ppt/presentation.xml"]=xml(pres)
    parts["ppt/_rels/presentation.xml.rels"]=xml(rels)

TALK15=dict(
en="The same passage can answer one question and fail another. It gives a specimen length. On the right, the user asks about mass, and the model repeats the length. A later display check catches this example. It helped shape the fix, so a fresh comparison matters. What does the full system add to Flash?",
cn="同一段话能答左边的问题，却答不了右边的问题。原文给了试样的长度，右边问质量，模型却重复了长度。后来的展示检查能发现这处错误，但这个例子本身参与了规则修改。所以还要另做比较，看看完整系统跟直接问 Flash 到底差在哪。")


def move_viva(parts):
    for i in range(26,15,-1):
        copy_page(parts,i,i+1)
    for i in range(1,28):
        if i==16:
            continue
        old=i if i<16 else i-1
        name,_,n,_=partnames(i)
        parts[name]=parts[name].replace(f">{old:02d} / 19<".encode(),f">{i:02d} / 20<".encode())
        if old==15:
            for lang,val in TALK15.items():
                raw=CARDS[14][lang].encode()
                assert raw in parts[n]
                parts[n]=parts[n].replace(raw,val.encode())
        if old==18:
            parts[name]=parts[name].replace(b"Fresh questions, verified editions and source-by-source review",b"Independent questions, competing editions and source review")
        if old!=i:
            parts[n]=parts[n].replace(f">{old:02d}  ".encode(),f">{i:02d}  ".encode())


def package_zip(parts):
    out=BytesIO()
    from zipfile import ZipInfo
    with ZipFile(out,"w",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for k,v in parts.items():
            z.writestr(ZipInfo(k,date_time=(2026,12,26,10,0,0)),v,compress_type=ZIP_DEFLATED)
    return out.getvalue()


def fit_s8(raw):
    # A 1.4 pt text overhang in the source sits inside the centre gutter.
    # Widen only that box by 4 pt in the derivative and check the rendered pixels.
    x=E.fromstring(raw)
    sp=x.xpath('//p:sp[.//p:cNvPr[@name="Body 1109"]]',namespaces=NS)[0]
    ext=sp.find('.//{*}ext')
    assert ext.get("cx")=="5092700"
    ext.set("cx",str(405*12700))
    return xml(x)


# Audited live UI captures. Only three screenshots are replaced. The historical
# model comparison in backup slide 13 keeps both model names and original data.
SCREEN = {
    False: {2:("003.png","case-003","Source 1103"),3:("041.png","notice-041","Source 1115")},
    True: {18:("0c524f0e5cf84bad.png","case-041","Figure 19")}
}
CHANGES = {
    False: {
       2: [("December V4 Pro replay","26 Dec Flash replay"),("12 月 Pro 回放","12 月 26 日 Flash 回放")],
       3: [("December V4 Pro replay","26 Dec Flash replay"),
           ("右图是 12 月单独的 Pro 回放","右图是 12 月 26 日独立运行的 Flash 回放"),
           ("The V4 Pro screenshot is from a separate December replay (paired_result.json).",
            "The Flash screenshot is from the separate 26 December E1 run, test-041.B3.1.")],
       9: [("The system passed 249 automated tests and 21 browser checks.",
            "The Flash build passed 252 tests in a clean environment."),
           ("程序通过了 249 项自动化测试和 21 项浏览器检查。","Flash 版在全新环境中通过了 252 项测试。"),
           ("Local checks in software.json and browser.json.","Flash build recorded in reproduce/clean-install.json.")],
       13:[("问为什么界面显示 Pro 时用这页。","老师问换用另一个模型会怎样时再翻这页。")],
    },
    True:{
       18:[("Separate Pro replay of 041   An uncertain sign sends the reader to file page 10 to check the instrument precision.",
            "Flash replay of 041 on 26 December. The reader can check the uncertain sign on file page 10."),
           ("a separate Pro replay","a separate Flash replay"),("右侧另用 Pro 的回放","右侧另用十二月 Flash 的回放"),
           ("64 archived B3 answers.","64 archived B3 replies."),
           ("See tables/display-population.csv","See tables/display-population.csv and E1 test-041.B3.1")]
    }
}


def latest_captures():
    saved=TEMP/"actual"
    proof=json.loads((saved/"source.json").read_text(encoding="utf8"))
    assert proof["database_unchanged"] and proof["external_calls"]==0
    assert proof["source"]==digest(ROOT/"project/qa_system/app.py")
    assert proof["flash"]==digest(ROOT/"project/qa_system/ocs_qa/flash_archive.py")
    assert read("reproduce/clean-install.json")["tests"]==252
    for name,s in proof["screen"].items():
        assert digest(saved/s["file"])==s["sha256"]
    return proof


def refresh(parts,viva):
    proof=latest_captures()
    for i,pairs in CHANGES[viva].items():
        page,_,notes,_=partnames(i)
        for before,after in pairs:
            assert before.encode() in parts[page]+parts[notes],(i,before)
            for f in (page,notes):
                parts[f]=parts[f].replace(before.encode(),after.encode())
        if i not in SCREEN[viva]:
            continue
        file,key,tag=SCREEN[viva][i]
        shot=proof["screen"][key]
        frame=shot["css_box"]
        raw=(TEMP/"actual"/shot["file"]).read_bytes()
        media="ppt/media/"+file
        assert media in parts
        parts[media]=raw
        root=E.fromstring(parts[page])
        pic=root.xpath('//p:pic[.//p:cNvPr[@name="'+tag+'"]]',namespaces=NS)[0]
        crop=pic.find('.//{*}srcRect')
        if crop is not None:
            crop.getparent().remove(crop)
        pos=pic.find('.//{*}xfrm/{*}off')
        ext=pic.find('.//{*}xfrm/{*}ext')
        w,h=int(ext.get("cx")),int(ext.get("cy"))
        scale=min(w/frame["width"],h/frame["height"])
        nw,nh=round(frame["width"]*scale), round(frame["height"]*scale)
        pos.set("y",str(int(pos.get("y"))+(h-nh)//2))
        pos.set("x",str(int(pos.get("x"))+(w-nw)//2))
        ext.set("cx",str(nw))
        ext.set("cy",str(nh))
        parts[page]=xml(root)


def build(viva,folder):
    r=facts()
    where="viva" if viva else "midterm"
    parts=blob(VIVA if viva else MID)
    if viva:
        move_viva(parts)
    else:
        parts["ppt/slides/slide8.xml"]=fit_s8(parts["ppt/slides/slide8.xml"])
    refresh(parts,viva)
    template=21 if viva else 10
    update_deck_info(parts,30 if viva else 17,20 if viva else 8)
    for k,i in enumerate(PAGES[where]):
        copy_page(parts,template,i)
        pg=Page(parts,i,EXTRA[k]["title"])
        for element in list(pg.sheet):
            if element.tag.split('}')[-1] not in ("cSld","clrMapOvr"):
                pg.sheet.remove(element)
        if viva and i==16:
            pg.sheet.attrib.pop("show",None)
        draw(pg,k,viva)
        pg.save()
        notes(parts,i,k,viva)
    # Reuse the original editable PowerPoint chart implementation and its underlying workbook.
    seed_parts=("ppt/charts/chart3.xml","ppt/charts/_rels/chart3.xml.rels","ppt/embeddings/Chart3.xlsx")
    if viva:
        source=blob(MID)
        for key in seed_parts:
            parts[key]=source[key]
    edit_chart(parts,6,"Complete answers out of 64",["Flash alone","Full system"],
         [r[arm]["correct"] for arm in ["D0","B3"]],64,'0"/64"',
         "December 2026 Flash supplement, E1. Same 64 answerable questions, D0 and B3. "
         "Human review pending. The 16 other items are outside this denominator.",color=TEAL,sz=17,external=True)
    if viva:
        for key in seed_parts:
            del parts[key]
    filename="ppt/embeddings/Chart6.xlsx"
    wb=openpyxl.load_workbook(BytesIO(parts[filename]))
    wb.active["A1"]="System"
    data=BytesIO()
    wb.save(data)
    with ZipFile(data) as z:
        files={k:z.read(k) for k in z.namelist()}
    # Omit volatile workbook author / date fields. This is a derived analysis.
    meta=E.fromstring(files["docProps/core.xml"])
    for entry in list(meta):
        if entry.tag.split("}")[-1] in ("creator","lastModifiedBy","created","modified"):
            meta.remove(entry)
    files["docProps/core.xml"]=xml(meta)
    parts[filename]=package_zip(files)
    folder.mkdir(exist_ok=True,parents=True)
    result=folder/(NAMES[int(viva)]+".pptx")
    result.write_bytes(package_zip(parts))
    print(result.name, len(parts),digest(result))
    return result


def script(viva,folder):
    if viva:
        rows=deepcopy(CARDS)
        rows[14].update(TALK15)
        rows.insert(15,EXTRA[0])
        rows.extend(EXTRA[1:])
    else:
        rows=[dict(title=p[0],seconds=p[1],en=p[2],cn=p[3],cue=p[4],source=p[5]) for p in MID_NOTES]
        rows.extend([{**card,"seconds":0} for card in EXTRA])
    for i,pairs in CHANGES[viva].items():
        row=rows[i-1]
        for field in ("title","cn","en","cue","source"):
            if field in row:
                for old,new in pairs:
                    row[field]=row[field].replace(old,new)
    total=sum(t["seconds"] for t in rows)
    words=sum(len(t["en"].split()) for t in rows if t["seconds"])
    clock=lambda s:f"{s//60}:{s%60:02d}"
    lines=["# "+("Leeds Viva" if viva else "交大中期答辩")+"中英对照讲稿","",
       f"主讲到第 {20 if viva else 8} 页，英文按空格计约 {words} 词。练习时长 {clock(total)}，不含备答。以本人排练计时为准。",
       "", "十二月 Flash 实验独立于十一月首次实验。系统采用了更新后的展示检查，所有语义判分均待本人复核。","",
       "放映时可输入页码再按 Enter 跳转到隐藏页。"+("第 16 页讲系统对照，28–30 页备答。" if viva else
          "第 14 页回答为什么不直接问模型，第 15 页说明消融，第 16 页看干扰测试，第 17 页说明重复性和评分限制。"),""]
    now=0
    for i,r in enumerate(rows,1):
        t=clock(now)+"–"+clock(now+r["seconds"]) if r["seconds"] else "备答"
        now+=r["seconds"]
        lines.extend([f"## {i:02d}　{r['title']}　{t}","",r["en"],"",r["cn"],""])
        if r.get("cue"):
            lines.extend(["提示　"+r["cue"],""])
        lines.extend(["依据　"+r["source"],""])
    (folder/(NAMES[int(viva)].replace("_EN","_CN_EN")+".md")).write_text("\n".join(lines),encoding="utf8",newline="\n")
    return rows


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--folder",type=Path,default=TEMP/"draft")
    params=p.parse_args()
    for viva in [False,True]:
        build(viva,params.folder)
        script(viva,params.folder)
