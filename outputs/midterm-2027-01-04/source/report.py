"""Transfer to the actual SWJTU form through a private Word conversion. No signature automation."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import win32com.client as com
import hashlib,sys,json
O=Path(__file__).resolve().parents[1]
R=O.parents[1]
original=next((R/'交大资料').glob('*中期检查报告 (1).doc'))
assert hashlib.sha256(original.read_bytes()).hexdigest()=='68b25c0be2c971f80a19ac493049614bfed73393de107f5c41f1138c49526b74'
blank=R/'project/qa_system/runtime/midterm-ready/blank.docx'
blank.parent.mkdir(exist_ok=True,parents=True)
path=O/'school/5.2023115799_黄俊凯_中期检查报告.docx'
title='A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field'
sections=[
"""The project implements a question-answering system for studying overhead contact system standards. A reader can specify a standard and edition, ask a question in Chinese and follow the citation back to the source. The system supports document consultation. Railway certification and operational decisions remain outside its scope.

The software extracts passages from PDF and DOCX files and records their source locations in SQLite. It resolves the requested edition before ranking passages. BM25 matches words, dense retrieval uses BGE-M3 vectors, and Hybrid combines the two scores. An Evidence Gate screens the five highest-ranked passages before DeepSeek drafts an answer. The interface allows readers to inspect the original page or clarify an ambiguous request.

The Streamlit interface provides separate routes for local search and replay of saved model responses. If the requested edition is missing, the reader receives a warning. If a follow-up could refer to either of two standards, the system asks the reader to choose one before continuing.

Three questions guide the evaluation. Does Hybrid retrieve the required evidence more often than either method alone? Does edition filtering reduce answers from a different edition? Can the gate reduce unsupported answers without refusing too many answerable questions?

One test illustrates why these checks matter. Page 10 of TB/T 2074-2020 contains both an assembly torque tolerance and an instrument accuracy requirement. An answer can point to the right page yet report a value for the wrong object. The study therefore evaluates retrieval and answer correctness separately.""",
"""The proposal schedules indexing for Week 11, integration for Week 16, benchmark freeze for Week 17 and evaluation for Week 20. The index now contains 25 documents with 3,341 passages and matching vectors. The working interface supports follow-up questions and source inspection.

An early experiment on 12 November 2026 used 20 development questions to select settings and 80 test questions across five configurations. All 400 first attempts remain in the analysis, including nine citation failures. Nine retries remain separate. The same assistant prepared the questions and scored 296 distinct outputs with configuration labels hidden. Independent review remains outstanding.

On 23 December, all 145 software tests passed in an isolated copy. Fourteen browser checks covered edition ambiguity, source display and replay of saved model responses without external API calls. The plan reserves the remaining period through Week 24 for verification, reporting and delivery.""",
"""On 64 answerable questions, BM25, Dense and Hybrid retrieved the target in the top five on 62, 49 and 61 occasions. They produced 59, 45 and 57 fully correct answers respectively. Hybrid improved on Dense but fell one retrieval hit short of BM25.

With and without year checks, neither configuration returned a wrong edition in 68 requests. Each family had only one edition. In a separate BM25 test on paired excerpts, filtering raised first-place matches from 13/16 to 16/16.

Screening removed 22 candidate passages and avoided four generation calls. Both settings still produced one unsupported answer in 80 and handled 14 of 16 unanswerable questions appropriately. Neither falsely refused an answerable question. Item 050 combined requirements for different devices.

A separate replay gave Flash and V4 Pro the same 70 inputs. Among the 64 answerable cases, displayed quotations overlapped the reference in 50 and 56 cases respectively. This comparison measures quotation overlap only.""",
"""The next priority is to arrange a second reading of 20 selected cases by an authorised independent reviewer. The reviewer should first identify the required facts from the question and source page, then assess the answer without seeing the original grade. The record will retain disagreements and unresolved items alongside the original scores.

For the edition study, I plan to verify the text of the scanned editions and check permissions before testing complete answers. If suitable documents remain unavailable, the comparison will stay limited to clause retrieval. For the gate study, I will compare decisions on identical candidates and examine errors involving the wrong device, units or conditions.

The final report will separate the frozen results from subsequent software changes. The demonstration and reproducibility guide will cover unavailable editions, ambiguous follow-ups and source inspection.""",
"""The 64 answerable test questions draw their targets from five PDFs and specify a standard directly or through earlier dialogue. Performance on unrestricted queries across the full collection remains uncertain. The paired edition test uses selected excerpts and measures retrieval alone.

A relevance threshold can admit text about the wrong device. Extraction can also change a symbol, as in item 041, where the extracted text lost the plus-or-minus sign. The demonstration now withholds an unverifiable quantity and offers the source page for inspection.

Using the same assistant for question preparation and scoring creates a risk of shared judgement errors. A targeted review can uncover examples of disagreement but cannot establish accuracy across all standards."""]
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def add(parent,tag,**args):return E.SubElement(parent,w+tag,{w+k:str(v) for k,v in args.items()})
def run(p,text,size=23,bold=False,line=False):
    r=add(p,'r');pr=add(r,'rPr')
    add(pr,'rFonts',ascii='Times New Roman',hAnsi='Times New Roman',eastAsia='宋体')
    if bold:add(pr,'b')
    if line:add(pr,'u',val='single')
    add(pr,'sz',val=size)
    t=add(r,'t');t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=text
def style(p,lh,after,align='both'):
    pr=add(p,'pPr');add(pr,'snapToGrid',val='0');add(pr,'spacing',before=0,after=after,line=lh,lineRule='exact')
    add(pr,'jc',val=align)
    return pr
def build():
    with ZipFile(blank) as z,ZipFile(path,'w') as dest:
        root=E.fromstring(z.read('word/document.xml'))
        ps=root.find(w+'body').findall(w+'p')
        for i,(label,value) in enumerate(zip(['题    目','专    业','学    号','姓    名','指导教师','填表日期'],[title,'Electronic and Electrical Engineering','2023115799','黄俊凯','黄德青','']),8):
            p=ps[i];p.clear();pr=style(p,430 if i==8 else 590,70,'left')
            add(pr,'ind',left=2540,hanging=1340);tabs=add(pr,'tabs');add(tabs,'tab',val='left',pos=2540);add(tabs,'tab',val='left',pos=8080)
            run(p,label+'：',24,True);add(add(p,'r'),'tab');run(p,value,23 if i<10 else 25,False,True)
            r=add(p,'r');add(add(r,'rPr'),'u',val='single');add(r,'tab')
        rows=root.findall('.//'+w+'tr')
        cell=rows[0].findall(w+'tc')[1];p=cell.find(w+'p');p.clear();style(p,295,40,'center');run(p,title,22,True)
        for idx,(row,section) in enumerate(zip(rows[3:],sections)):
            prop=row.find(w+'trPr')
            if prop is None:prop=E.Element(w+'trPr');row.insert(0,prop)
            for child in list(prop):
                if child.tag in (w+'trHeight',w+'cantSplit'):prop.remove(child)
            add(prop,'cantSplit');add(prop,'trHeight',val=[9870,5840,6340,5750,5310][idx],hRule='atLeast')
            cell=row.find(w+'tc');pr=cell.find(w+'tcPr')
            for child in list(pr):
                if child.tag in (w+'vAlign',w+'tcMar'):pr.remove(child)
            mar=add(pr,'tcMar')
            for side in ('left','right','top','bottom'):add(mar,side,w=145,type='dxa')
            add(pr,'vAlign',val='top')
            ps=cell.findall(w+'p')
            for p in ps[1:]:cell.remove(p)
            for text in section.split('\n\n'):
                p=add(cell,'p');style(p,[359,330,330,349,350][idx],125)
                run(p,text,24 if idx==0 else 23)
        for file in z.infolist():dest.writestr(file,E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True) if file.filename=='word/document.xml' else z.read(file))
if __name__=='__main__':
    app=com.DispatchEx('Word.Application');app.Visible=False;app.DisplayAlerts=0
    def op(p):return app.Documents.Open(str(p),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,Visible=False)
    try:
        if not blank.exists() or '--convert' in sys.argv:
            d=op(original)
            try:d.SaveAs2(str(blank),16,AddToRecentFiles=False)
            finally:d.Close(0)
        build()
        d=op(path)
        try:
            print('Pages',d.ComputeStatistics(2),'table',d.Tables.Count)
            d.ExportAsFixedFormat(str(path.with_suffix('.pdf')),17)
        finally:d.Close(0)
    finally:app.Quit(0)
