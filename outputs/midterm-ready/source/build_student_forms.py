"""Editable midterm transfer drafts. Reuse the A4 styles and field positions of midterm-v2/build_school.py."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'school'
TITLE='A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field'
INK='21374C'; BLUE='134C91'; GRAY='496173'
REPORT='5.2023115799_黄俊凯_中期检查报告_学生审阅稿'
FORM='4.2023115799_黄俊凯_中期检查表_学生部分'


def font(run,sz=None,bold=False,color=INK):
    run.font.name='Times New Roman';run.bold=bold;run.font.color.rgb=RGBColor.from_string(color)
    if sz:run.font.size=Pt(sz)
    rpr=run._element.get_or_add_rPr();rpr.rFonts.set(qn('w:eastAsia'),'微软雅黑')
    return run


def para(d,s='',sz=11,bold=False,color=INK,after=5,center=False):
    p=d.add_paragraph();p.paragraph_format.space_after=Pt(after)
    if center:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    font(p.add_run(s),sz,bold,color)
    return p


def heading(d,s):
    p=d.add_paragraph(style='Heading 2');p.paragraph_format.space_before=Pt(10);p.paragraph_format.space_after=Pt(4)
    font(p.add_run(s),14,True,BLUE)
    return p


def table(d,rows,widths,header=True):
    t=d.add_table(rows=0,cols=len(widths));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for col,w in zip(t.columns,widths):col.width=Mm(w)
    for n,row in enumerate(rows):
        cells=t.add_row().cells
        for j,(cell,txt) in enumerate(zip(cells,row)):
            cell.width=Mm(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell._tc.get_or_add_tcPr().append(OxmlElement('w:tcMar'))
            fill=OxmlElement('w:shd');fill.set(qn('w:fill'),('E3EDF5' if n==0 and header else ('F3F6F8' if n%2==0 else 'FFFFFF')))
            cell._tc.get_or_add_tcPr().append(fill)
            p=cell.paragraphs[0];p.paragraph_format.space_before=Pt(3);p.paragraph_format.space_after=Pt(4)
            font(p.add_run(txt),10.5,header and n==0)
        trpr=t.rows[-1]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        if n==0 and header:trpr.append(OxmlElement('w:tblHeader'))
    return t


def make_doc(footer):
    d=Document();s=d.sections[0];s.page_width=Mm(210);s.page_height=Mm(297)
    s.left_margin=Mm(23);s.right_margin=Mm(23);s.top_margin=Mm(20);s.bottom_margin=Mm(20);s.footer_distance=Mm(10)
    st=d.styles['Normal'];st.font.name='Times New Roman';st.font.size=Pt(11)
    st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微软雅黑')
    st.paragraph_format.line_spacing=1.12;st.paragraph_format.space_after=Pt(5)
    d.core_properties.author='Junkai Huang'
    d.core_properties.title=footer.split('   ')[0]+'（学生转填稿）'
    d.core_properties.comments='学生审阅稿。内容核对至 2026 年 12 月 17 日。'
    p=s.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font(p.add_run(footer+'     /     '),9,False,GRAY)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
    return d


def front(d,name):
    para(d,'西南交通大学－利兹学院',11,True,BLUE,3,True)
    para(d,name,19,True,INK,4,True)
    para(d,'2027 届电子信息工程专业　学生审阅稿，供转填学院当届表格',9.5,False,GRAY,14,True)


def identity(d):
    table(d,[
        ['学生姓名','黄俊凯  /  Junkai Huang','交大学号','2023115799'],
        ['指导教师','黄德青教授  /  Prof. Deqing Huang','专业','电子信息工程'],
        ['开题英文专业','Electronic and Electrical Engineering','题目性质','________________'],
    ],[28,65,27,44],False)
    para(d,'毕业设计英文题目',10,True,GRAY,2)
    para(d,TITLE,13,True,INK,8)


def signature(d,names):
    p=d.add_paragraph();p.paragraph_format.space_before=Pt(39);p.paragraph_format.space_after=Pt(3)
    font(p.add_run('                         '.join(name+'  __________________' for name in names)),10.5,False,INK)
    para(d,'签署日期按实际填写　________ 年 ____ 月 ____ 日',10,False,GRAY,3)


def report():
    d=make_doc('中期检查报告   黄俊凯   2023115799')
    front(d,'本科毕业设计（论文）中期检查报告')
    identity(d)
    heading(d,'研究目标与实现  /  Project aim')
    para(d,'How can a reader check that a numerical answer comes from the right clause in the requested edition? This project tests passage retrieval, edition selection and evidence screening for Chinese overhead contact system standards. It supports study and document consultation. Engineering approval and operational decisions are outside its scope. [1]')
    para(d,'The application filters documents by standard and year, retrieves passages and screens them before DeepSeek drafts an answer. The reader can check a citation against a PDF page, Word paragraph or table row. If the requested edition is missing, the system lists the available years. [2]')
    heading(d,'对照开题计划的实际进度  /  Progress against the proposal')
    table(d,[['Planned milestone','Evidence available on 17 December 2026'],
             ['W11  Corpus','25 indexed documents, 3,341 passages and 3,341 vectors. The frozen corpus contains one edition per standard family.'],
             ['W16  Integration','The interface links questions to sources. Local retrieval and recorded model responses were demonstrated in December.'],
             ['W17  Freeze','The study fixed the corpus, questions, code, prompts and parameters on 12 November. Later interface changes are separate.'],
             ['W20  Evaluation','Five configurations attempted 80 tests each on 12 November. A 12 December check reproduced the archived scores. Independent human review remains open.'],
             ['W24  Submission','The final report, Portfolio, video and approvals still require checks before submission.']], [44,120])
    para(d,'The weeks are proposal targets. The dates above refer to the actual work. [1–3]',9.5,False,GRAY,4)
    heading(d,'评估方法的变动  /  Change to the review method')
    para(d,'The proposal specified manual checks. In November, the same AI assistant helped prepare the questions and scored the answers with configuration labels hidden. Concealing the labels did not provide independent human validation. All answer scores below use this provisional review. [1,2]')
    d.add_page_break()

    para(d,'阶段结果与原文核验',19,True,INK,5)
    para(d,'November first attempts and a separate December retrieval check',13,False,GRAY,9)
    heading(d,'RQ1  /  Does hybrid retrieval find more evidence?')
    para(d,'The study used 20 development questions to select parameters and 80 held-out questions to test five configurations. All 400 first attempts count, including nine citation failures. Nine retries are separate. Each retrieval score uses the top five passages before screening. [2]')
    para(d,'Of the 64 answerable questions, 52 named the standard and year and 12 inherited both from the conversation. This restricted each search to one document. The target passages came from five PDFs. The other 16 questions were unanswerable. [2,3]')
    table(d,[['Retriever','Target in top five','Fully correct answer'],
             ['BM25','62 / 64  (96.9%)','59 / 64  (92.2%)'],
             ['Dense','49 / 64  (76.6%)','45 / 64  (70.3%)'],
             ['Hybrid','61 / 64  (95.3%)','57 / 64  (89.1%)']],[40,61,63])
    para(d,'Hybrid found 12 more targets than Dense and one fewer than BM25. Compared with Dense, Hybrid gained 13 hits and lost one. Compared with BM25, it gained none and lost one. The results support keeping BM25 as the baseline for these narrowly scoped questions. [2,3]')
    para(d,'In item 041, the Dense answer gave an assembly torque tolerance when the question asked about instrument precision. Hybrid found the requested fact on PDF page 10 of TB/T 2074-2020, clause 5.6.2. Both figures occur on the same page. [2]')
    heading(d,'RQ2  /  Did year filtering reduce wrong-edition answers?')
    para(d,'Hybrid (B3) checked the requested edition. Removing the year and availability checks (A1) kept the standard family filter. Both runs gave zero wrong-edition answers in 68 requests, including four for unavailable editions. No two years competed in the frozen corpus. [2]')
    para(d,'A separate BM25 check used eight pairs of excerpts from the 2010 and 2020 editions of TB/T 2073 and 2074. With the standard and year in each passage, adding the filter raised first-place matches from 13/16 to 16/16. This check measured clause retrieval only. [3]')
    heading(d,'RQ3  /  Did evidence screening prevent unsupported answers?')
    para(d,'The gate (B3) kept all 320 passages for answerable questions and 28 of 50 for unanswerable ones. With the gate off (A2), all 370 remained. The prompt and citation checks stayed in place. Both runs produced one unsupported answer in 80, 14 justified refusals in 16 and no false refusals in 64. Candidate rankings differed on items 006 and 069. [2,4]')
    d.add_page_break()

    para(d,'中期改进、问题与后续安排',19,True,INK,5)
    para(d,'What changed after the study and what remains to be tested',13,False,GRAY,9)
    heading(d,'从失败到修复  /  Clarifying the request')
    para(d,'In item 079 two standards were in scope. The original answer picked one without asking. The demonstration now asks the reader to resolve ambiguity. It recognises a full-width hyphen before a year, asks for the standard when only a year is given and clarifies conflicting years in a follow-up. Explicit comparisons remain possible. These changes leave the November scores intact. [3,5]')
    heading(d,'核验的局限  /  When the quotation is genuine')
    para(d,'In item 050 the answer added a requirement for a different device. On 15 December, six synthetic checks used one quotation about a label at least 12 mm wide under refrigeration. The checker accepted the original and blocked a changed number and a changed unit in separate cases. It also accepted the wrong object, an omitted condition and a stricter inequality. These examples expose limits of the checker. They cannot estimate a real-world error rate. [4]')
    heading(d,'模型复查  /  What text overlap tells us')
    para(d,'Flash and Pro received the same 70 saved inputs. Among the 64 answerable items, the displayed quote matched at least eight consecutive non-space characters at the target location in 50 cases for Flash and 56 for Pro. This measures overlap. Answer correctness requires checking the object, value, unit and conditions against the source. [3]')
    heading(d,'后续安排  /  Next steps')
    para(d,'A 20-item sample awaits an authorised independent reviewer. One issue is whether the wording of item 051 calls for the operating conditions required by the scoring rule. The next steps are to record disagreements and, subject to access and supervision, test complete answers across editions using questions and rules fixed in advance. These results will be reported separately. [2,3]')
    heading(d,'核验依据  /  Supporting records')
    para(d,'[1] Project Proposal, pp. 2–5.   [2] Results Supplement and Source Review Protocol Amendment, 12 Nov.   [3] December item analysis, clause retrieval and paired model records.   [4] Week 15, E15-06 and E15-07, 15 Dec.   [5] Demonstration software checks, 17 Dec.',9.5,False,GRAY,5)
    para(d,'供学生核对并转填当届院表。题目性质、个人贡献、指导意见与签署以真实记录为准。',9.5,False,GRAY,2)
    signature(d,['学生签名','指导教师签名'])
    d.save(OUT/(REPORT+'.docx'))


def form():
    d=make_doc('中期检查表学生部分   黄俊凯   2023115799')
    front(d,'本科毕业设计（论文）工作中期检查表')
    identity(d)
    para(d,'核对截至 2026 年 12 月 17 日。题目性质请按教务系统登记填写。',10,False,GRAY,3)
    heading(d,'学生中期进展摘要（供教务系统学生栏转填）')
    para(d,'系统支持接触网标准学习和原文查询，工程审批与运营决策不在使用范围内。已索引 25 份文档、3,341 个文本块及对应向量。11 月 12 日，五种配置各测 80 题，保留 400 条首次记录，另计 9 次重试。')
    para(d,'64 道可答题中，52 道明确指定标准和年份，12 道从上文继承，每题仅在一份文档内检索。前五段命中数分别为 BM25 62、稠密检索 49、混合检索 61。同一 AI 助手参与制题和评分，20 题样本待独立人工复核。')
    para(d,'冻结库每个系列只有一个年份，开启和关闭年份过滤都未观察到错版回答。证据门控筛掉 22 段。开启和关闭门控时，80 题中各有 1 题的回答缺少依据。')
    para(d,'12 月 15 日的六项合成检查中，程序拦下了数值或单位变动，仍漏过换对象、漏条件和改边界。演示版已改进年份识别和追问澄清。下一步拟核对评分分歧并验证跨版完整回答。')
    heading(d,'指导教师评语及签名')
    para(d,'____________________________________________________________________________',10,False,GRAY,9)
    signature(d,['指导教师签名'])
    heading(d,'课程中方负责人意见及签名')
    para(d,'____________________________________________________________________________',10,False,GRAY,9)
    signature(d,['课程中方负责人签名'])
    d.save(OUT/(FORM+'.docx'))


if __name__=='__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    report()
    form()
