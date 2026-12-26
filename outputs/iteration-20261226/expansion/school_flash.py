"""Make a separate, monochrome Annex 2 from the reviewed midterm DOCX and check it in Word."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import re
from shutil import copyfile

from lxml import etree as et
from PIL import Image
import pymupdf as pdf
from win32com.client import DispatchEx

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "midterm-2027-01-04" / "school"
TARGET = HERE / "school"
WORK = HERE.parents[2] / "project/qa_system/runtime/iteration-20261226/flash-school"
STEM = "5.2023115799_黄俊凯_中期检查报告"
INPUT = BASE / (STEM + ".docx")
SOURCE = "d6f0a5e5b2f203131d49c3b2b9c838caf357b38ec618bd4d6b2e992d796c0c6f"
CHANGES = {
  32: "The study examines three decisions in retrieval-augmented generation (RAG). Does combining keyword and semantic search improve evidence recall? Does filtering by edition reduce wrong-edition answers? Can a threshold reduce unsupported answers without causing too many refusals?",
  42: "On 26 December, the revised system passed all 252 tests both in the project and in a clean environment on the same computer. Browser checks covered source navigation and replay of saved Flash answers.",
  43: "The same AI assistant drafted questions and scored answers with configuration labels hidden. The 400 November attempts map to 296 grading records. Only identical questions, answers, claims, ordered evidence and response states shared a grade. Masking cannot remove shared bias. All semantic scores remain provisional pending manual review.",
  46: "BM25 ranks by keyword match and Dense by cosine similarity. Hybrid gives the normalised scores equal weight because all three weights tied during development. Table 1 uses November first attempts. A hit requires the reference passage in the top five before screening.",
  71: "I will check the 100 references against the sources and rescore the 296 records with configuration labels and prior grades hidden. I will report disagreements and their effect on the findings. I have seen the results, so this is a retrospective review by one reader.",
  72: "The revised display rules held back 12 of 64 archived Hybrid responses, including nine initially judged correct. I will check for unnecessary holds, starting with the sign in 041. The December extension adds 40 new questions, 416 content records and 284 claim checks for separate review.",
  73: "The older scans lack extractable text. I will limit the two-edition comparison to clauses unless suitable copies become available. By Week 24 I plan to report my review separately from the preliminary scores.",
  77: "In November, citations supported 140 of 141 Hybrid claims. This measure misses omissions. A correct quotation can still leave out a condition that determines whether a requirement applies.",
  78: "A separate December study recorded 744 attempts across several comparisons. On the same 64 answerable questions, Flash alone gave six complete answers. The revised Hybrid system gave 52, of which 48 also had support for every claim. The two systems used different instructions and checks. The gap therefore measures the whole workflow.",
}
TEXT = "填表与中文对照.md"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def amend(path):
    assert digest(INPUT) == SOURCE
    assert json.loads((HERE/"reproduce/clean-install.json").read_text(encoding="utf8"))["tests"] == 252
    stats = json.loads((HERE/"tables/summary.json").read_text(encoding="utf8"))
    p = stats["paired"][0]
    assert (p["n"], p["wins"], p["both"], p["losses"]) == (64, 46, 6, 0)
    with ZipFile(INPUT) as origin, ZipFile(path, "w") as out:
        for item in origin.infolist():
            b = origin.read(item)
            if item.filename == "word/document.xml":
                root = et.fromstring(b)
                paragraphs = root.findall(".//{*}p")
                for idx, body in CHANGES.items():
                    nodes = paragraphs[idx].findall(".//{*}t")
                    assert len(nodes) == 1
                    nodes[0].text = body
                b = et.tostring(root,xml_declaration=True,encoding="UTF-8",standalone=True)
            out.writestr(item,b)
    with ZipFile(INPUT) as original, ZipFile(path) as written:
        assert written.namelist() == original.namelist()
        assert [k for k in written.namelist() if written.read(k)!=original.read(k)] == ["word/document.xml"]


def export(path):
    app = DispatchEx("Word.Application")
    app.Visible = False
    app.DisplayAlerts = 0
    try:
        doc = app.Documents.Open(str(path),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,Visible=False)
        try:
            doc.Repaginate()
            assert doc.ComputeStatistics(2) == 5
            doc.ExportAsFixedFormat(str(path.with_suffix(".pdf")),17,OpenAfterExport=False,OptimizeFor=0)
        finally:
            doc.Close(False)
    finally:
        app.Quit(0)


def cn_notes():
    note=(BASE/TEXT).read_text(encoding="utf-8-sig")
    start = note.index("12 月 26 日在当前工程")
    end = note.index("同一 AI 助手参与", start)
    note = note[:start]+"12 月 26 日更新的项目通过 252 项软件测试，另在同机全新环境复跑通过。浏览器核验包括来源定位及 Flash 同题回放。"+note[end:]
    note = note.replace("## 可直接发给导师的核对提纲",
        "### 两批 Flash 数字为什么不同\n\n"
        "11 月 400 次首次记录的 B3 结果为 57/64。12 月的 744 次补充运行还包含其他配置、重复轮次、新题和指定证据。只取其中面对相同 64 道可答题的两组作对照，直接提问答全 6 道，更新后的 B3 答全 52 道，其中 48 道每条主张都有引用支持。这次用的是新的展示校验、独立请求和初评。两批数据不能直接计算版本升级前后的因果效果。两组提示和校验不同，也不能把差异全部归给检索。\n\n"
        "计划单列复核此次新增 40 题、416 份内容、284 条主张与证据。原始试验、仅作诊断的重放和 12 月的新增实验均单独留存。第 5 页对应的是 12 月新增实验，下方签名不得提前代填。\n\n"
        "## 可直接发给导师的核对提纲")
    return note


def validate(path):
    output=path.with_suffix(".pdf")
    pages = []
    flat = lambda x: re.sub(r"\s+", "", x).replace("\u00ad","")
    sheet = Image.new("RGB",(3*480,2*680),"#dadfe0")
    with pdf.open(output) as report,pdf.open(INPUT.with_suffix(".pdf")) as orig:
        assert len(report)==len(orig)==5
        for n, page in enumerate(report,1):
            words=page.get_text("words")
            outside=[w[4] for w in words if not page.rect.contains(pdf.Rect(w[:4]))]
            body=flat(page.get_text())
            assert not outside and "\ufffd" not in body
            pix=page.get_pixmap(matrix=pdf.Matrix(1.45,1.45),alpha=False)
            im=Image.open(BytesIO(pix.tobytes("png")))
            rgb=im.convert("RGB").split()
            assert rgb[0].tobytes()==rgb[1].tobytes()==rgb[2].tobytes()
            im.save(WORK/f"page-{n}.png")
            im.thumbnail((476,676))
            sheet.paste(im,(((n-1)%3)*480,((n-1)//3)*680))
            expected={1:[],2:[32],3:[42,43],4:[46],5:[71,72,73,77,78]}[n]
            for i in expected:
                assert flat(CHANGES[i]) in body, (n,i)
            if n==5:
                assert "学生（签字）" in body and "指导教师（签字）" in body
            if n==1:
                assert flat(orig[0].get_text())==body
            pages.append(dict(page=n,words=len(words),verified_paragraphs=expected,missing=0,outside=0,grayscale=True))
    TARGET.mkdir(exist_ok=True)
    sheet.save(TARGET/"overview.png")
    for t in [path,output]:
        copyfile(t,TARGET/t.name)
    (TARGET/TEXT).write_text(cn_notes(),encoding="utf-8",newline="\n")
    status=dict(source_docx=SOURCE,renderer="Microsoft Word",docx=digest(path),pdf=digest(output),pages=pages,
                changed_members=["word/document.xml"],unchanged_original=digest(INPUT)==SOURCE,
                form_fields="Owner, registration and signatures pending")
    (TARGET/"checks.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Word, 5 pages, grayscale pixels and all edited paragraphs verified.")


if __name__=="__main__":
    WORK.mkdir(parents=True,exist_ok=True)
    draft=WORK/INPUT.name
    amend(draft)
    export(draft)
    validate(draft)
