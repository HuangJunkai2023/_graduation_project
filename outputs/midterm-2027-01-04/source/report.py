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
from report_layout import fill,sections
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
            run(p,label+'：',24,True);add(add(p,'r'),'tab')
            lines=['A Study on a Large-Model-Based','Intelligent Question-Answering System','for the Overhead Contact System Field'] if i==8 else [value]
            assert ' '.join(lines)==value
            for j,segment in enumerate(lines):
                if j:add(add(p,'r'),'br')
                run(p,segment,24 if i==8 else (23 if i==9 else 25),False,True)
                r=add(p,'r');add(add(r,'rPr'),'u',val='single');add(r,'tab')
        rows=root.findall('.//'+w+'tr')
        cell=rows[0].findall(w+'tc')[1];p=cell.find(w+'p');p.clear();style(p,295,40,'center');run(p,title,22,True)
        fill(z,dest,root,rows)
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
    from current_deck import previews
    previews(path.with_suffix('.pdf'),O/'previews','report-')
