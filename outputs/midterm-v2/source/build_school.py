"""Build editable student transfer copies when the cohort's official blank forms are unavailable."""
from pathlib import Path
import json
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'school'
TITLE='A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field'
SW=json.loads((HERE.parent/'validation/software.json').read_text(encoding='utf8'))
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
    d.core_properties.author='SWJTU–Leeds Joint School project materials'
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
    d=make_doc('中期检查报告   黄俊凯   2023115799');front(d,'本科毕业设计（论文）中期检查报告');identity(d)
    heading(d,'研究目标与实现  /  Project aim')
    para(d,'This project supports readers of Chinese overhead contact system standards. A reader can ask about a requirement in a named edition and inspect the original evidence. The study evaluates passage retrieval, edition selection and evidence sufficiency. Its intended use is technical learning and document consultation. [1]')
    para(d,'Permitted PDF pages and Word paragraphs or table rows are split and indexed with their source identity. The local Streamlit interface routes a question through edition filtering, BM25, Dense or Hybrid retrieval, an Evidence Gate, DeepSeek generation and citation checks. The reader can open a PDF file page or locate a Word passage. [2]')
    heading(d,'对照开题计划的实际进度  /  Progress against the proposal')
    table(d,[['Planned point','Dated evidence available by this review'],
             ['W11  Corpus / baseline','25 distinct document identifiers, 3,341 passages and 3,341 vectors. File hashes verified again on 12 December.'],
             ['W16  Integration','Working interface and grouped benchmark with 20 development and 80 test questions. The local evidence path was exercised on 12 December.'],
             ['W17  Freeze','Corpus, vectors, benchmark, prompts, parameters and research code fixed on 12 November.'],
             ['W20  Evaluation','Five runs of 80 primary slots recorded in November. On 12 December the archived first-attempt statistics were recomputed exactly.'],
             ['W24  Submission','Final review, school sign-off and submission remain future milestones.']], [44,120])
    para(d,'Evidence reviewed through 12 December 2026. Teaching weeks above refer to the signed proposal. [1–3]',9.5,False,GRAY,0)
    d.add_page_break()
    para(d,'阶段结果与原文核验',19,True,INK,5);para(d,'Frozen first attempts and separate December checks',13,False,GRAY,9)
    heading(d,'RQ1  /  Retrieving the evidence')
    para(d,'Twenty development items selected the configuration. The 80 held-out questions comprised 64 answerable and 16 unanswerable items. Each configuration saw the same test questions. Four hundred first attempts include nine invalid-citation failures. Nine recovery attempts are recorded separately. [2]')
    table(d,[['Retriever','Evidence in first five','Complete correct answer'],
             ['BM25','62 / 64  (96.9%)','59 / 64  (92.2%)'],
             ['Dense','49 / 64  (76.6%)','45 / 64  (70.3%)'],
             ['Hybrid','61 / 64  (95.3%)','57 / 64  (89.1%)']],[40,61,63])
    para(d,'Hybrid exceeded Dense by 18.75 percentage points in Recall@5 (paired 95% interval 6.90 to 32.00), and trailed BM25 by 1.56 points (−4.35 to 0.00). In test-041, Dense cited assembly torque tolerances when the question asked about instrument precision. Hybrid returned the required fact. The original locator is TB/T 2074-2020, PDF file page 10, clause 5.6.2. [2]')
    heading(d,'RQ2  /  Following the requested edition')
    para(d,'B3 and A1 each produced zero wrong-edition answers in 68 eligible edition requests. Each frozen family had a single admitted edition. In December, the original 2010 scans and the two 2020 PDFs were compared for TB/T 2073 and TB/T 2074. A separate local index used eight source-checked bibliographic cards. On eight questions, enabling the year check returned the target card first eight times, compared with two with the year check off. This small retrieval exercise does not measure generated-answer performance. [2,3]')
    heading(d,'RQ3  /  Screening evidence')
    para(d,'The Evidence Gate retained 348 of 370 candidate passages in B3. Five questions lost candidates and four lost all candidates. B3 and A2 each produced one unsupported answer in 80 questions, 14 appropriate refusals in 16 and zero false refusals in 64. A heuristic threshold changed the available text, with no observed improvement on these endpoint metrics. [2,3]')
    d.add_page_break()
    para(d,'中期改进、问题与后续安排',19,True,INK,5);para(d,'Engineering changes and remaining research work',13,False,GRAY,9)
    heading(d,'从失败到修复  /  An actionable failure')
    para(d,'In test-079 an ambiguous follow-up referred to two standards. The first-attempt answer supplied a table from one of them. The revised interface asks which standard or edition is intended, retains the pending question and resumes after a short selection. A request to compare both standards still returns both. The earlier miss remains in the primary results. [2,3]')
    para(d,f'The application passed {SW["full_regression"]["passed"]} tests. The source viewer checks the file hash and can magnify a matching phrase. In item 041, the PDF text layer distorted a plus or minus sign. The revised check withheld a visually correct answer, leaving the original available to the reader. [3]')
    heading(d,'模型复核  /  Matched generation inputs')
    para(d,'Flash and V4 Pro each received the same 70 archived Hybrid inputs. On the 64 answerable items, a displayed quote shared eight or more consecutive non-space characters with the target at its location in 50 cases for Flash and 56 for Pro. Median request time rose from 1.24 to 2.01 seconds. This exploratory replay measures text overlap. The November correctness scores remain separate. [3]')
    heading(d,'局限与下一阶段  /  Limits and work to complete')
    para(d,'The 64 answerable test questions drew on five PDFs. Twelve additional, predeclared targets in two other PDFs and two Word documents tested BM25 passage location. It found nine. A separated Word definition and distorted PDF text motivate checking paragraph boundaries and text extraction. The additional results have their own denominator. [3]')
    para(d,'The same assistant workflow contributed to creating and scoring the benchmark. Two source-reading passes and configuration-blinded grading document the checks performed. Independent domain review remains outstanding. The next tasks are to obtain a separately attributed review sample, examine disagreements against the originals, and extend the limited edition probe to substantive clauses. Each new analysis will retain its own data and run identity. [2,3]')
    heading(d,'核验依据  /  Evidence accompanying this report')
    para(d,'[1] Readable signed-proposal baseline, Proposal_English_Final.pdf, pp. 2–5. [2] Frozen observations, Results_Supplement_EN.md and the protocol amendment. [3] Paired input lock, paired_result.json, observations.json and software.json.',9.5,False,GRAY,5)
    para(d,'本稿供院表转填。题目性质以教务系统登记为准，评语、检查结论和签署按实际办理。',9.5,False,GRAY,2)
    signature(d,['学生签名','指导教师签名'])
    d.save(OUT/(REPORT+'.docx'))


def form():
    d=make_doc('中期检查表学生部分   黄俊凯   2023115799');front(d,'本科毕业设计（论文）工作中期检查表');identity(d)
    para(d,'填表依据',12,True,BLUE,4)
    para(d,'个人信息与交大开题报告一致。本页供核对及转填，题目性质请按教务系统登记值填写。',11,False,INK,9)
    heading(d,'学生中期进展摘要（供教务系统学生栏转填）')
    para(d,'已建立含 25 份文档、3,341 个文本块及对应向量的本地知识库，实现按标准编号和年份筛选、三种检索方式、带来源回答及原页定位。80 道正式测试题在五种配置下产生 400 个首次记录。12 月 12 日从归档输出和评分复算，指标一致。')
    para(d,'新增 Pro 问答、原页放大、量值检查和离线回放。对相同的 70 份输入做两模型复查，64 道可答题中引文与目标重合的题数为 Flash 50、Pro 56。后续拟进行独立原页评阅和跨版条款比较。')
    heading(d,'指导教师评语及签名')
    para(d,'____________________________________________________________________________',10,False,GRAY,9)
    signature(d,['指导教师签名'])
    heading(d,'课程中方负责人意见及签名')
    para(d,'____________________________________________________________________________',10,False,GRAY,9)
    signature(d,['课程中方负责人签名'])
    d.save(OUT/(FORM+'.docx'))


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    report();form()
