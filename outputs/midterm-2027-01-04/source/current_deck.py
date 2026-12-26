"""Refresh the 8+5 deck in-place without regenerating its master, chart workbooks or pictures."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from hashlib import sha256
import json
import re
import shutil
import tempfile
import pymupdf as fitz

O = Path(__file__).resolve().parents[1]
ROOT = O.parents[1]
BASE = ROOT / 'docs/OCS_Midterm_Defense_EN'
PRIVATE = ROOT / 'project/qa_system/runtime/iteration-20261226'
plan = [13,33,34,41,47,35,40,32]
assert sum(plan)==275
def tm(n): return f'{n//60}:{n%60:02}'
changes = {
 'The gate removed twenty-two of fifty candidate passages and saved four model calls.':
 'For unanswerable questions, the gate removed twenty-two of fifty passages and saved four model calls.',
 '门控剔除了五十个候选段次中的二十二个，少调用模型四次。':
 '在不可回答题中，门控剔除了五十个候选段次中的二十二个，少调用模型四次。',
 'I’ll also ask a second reader to check twenty cases independently.':
 'I’ll report where my judgements differ from the initial grades.',
 '，并请第二位读者独立核查二十个案例。':'，并报告与初评分歧对结论的影响。',
 '二十例为预选的 B3 风险案例，不能估计总体一致率。':'本人看过原结果，事后复核仍有偏差，不能称为独立评阅。',
 '，另请第二位读者独立核查 20 个重点案例。':'。本人已看过原结果，将按单人事后复核报告分歧和影响，暂无独立评分人。',
 'The software also passed 145 tests and fourteen browser checks.':
 'In December, the system passed 249 software tests and twenty-one browser checks.',
 'In December, the system passed 145 software tests and fourteen browser checks.':
 'In December, the system passed 249 software tests and twenty-one browser checks.',
 '软件还通过了 145 项测试和 14 项浏览器检查。':'12 月 26 日复测通过 249 项软件测试和 21 项浏览器检查。',
 '12 月的验收记录显示，软件通过了 145 项测试和 14 项浏览器检查。':'12 月 26 日复测通过 249 项软件测试和 21 项浏览器检查。',
 '三个权重在开发集两项指标上均并列，按预设规则选 0.50，未使用测试集选参。':
 '开发集两项指标上三个权重均并列，按预设规则选 0.50，未用测试集选参。另用 12 个事实各问四次，仅看检索。在不指定编号的 12 个口语问法中，BM25、Dense、Hybrid 各命中 2、8、9 次。与 64 道主测试题分别报告，不能推及所有用户。',
 '固定列表重放只观察门控对同一批候选段落的筛选行为。':
 '固定列表重放只检验候选筛选。另用 4 对固定证据案例，门控放行全部 8 个。在设计为证据不足的 4 个案例中，模型拒答 2 个，当前展示检查拦住另 2 个。G4 的质量与长度混淆是在观察错误后才修复的，不能回填成原来的成绩。',
}
def revised(text):
    for a,b in changes.items():
        text=text.replace(a,b)
    return text
def parse():
    return parse_text(BASE.with_suffix('.md').read_text(encoding='utf8'))

def parse_text(body):
    sections=body.strip().split('\n## ')[1:]
    assert len(sections)==13
    rows=[]
    sources=['项目 Proposal 第 1 页','12 月 26 日程序复测','12 月 003 回放，文件第 6 页','原始五组配置与首次记录','冻结检索结果与 041 原页','双版条款诊断和主实验分层','固定候选回放及 050 初评','单人事后复核安排','当前查询程序','开发集权重试验与另行改写检索','开发阈值与固定证据对照','首次结果与 296 条评分映射','12 月配对回放']
    for i,section in enumerate(sections):
        fields=section.strip().split('\n\n')
        title=fields[0].split('—')[-1].split('（')[0].strip()
        if i<8:
            assert str(plan[i])+' 秒' in fields[0]
            rows.append([title,plan[i],fields[1],fields[2],fields[3].split('**')[-1].strip(),sources[i]])
        else:
            rows.append([title,0,'',fields[1],'备用页，仅在问答时使用。',sources[i]])
    return rows

def update(src,dest):
    edits = {(5,'403'):'64 answerable questions. Provisional grading for correctness.',
             (8,'420'):'Report how grading disagreements affect the findings.',
             (12,'407'):'Provisional grades. Student review pending.',
             (2,'434'):'26 December 2026     249 software tests and 21 browser checks passed'}
    found=set()
    with ZipFile(src) as original, ZipFile(dest,'w') as updated:
        for info in original.infolist():
            data=original.read(info)
            slide=re.fullmatch(r'ppt/slides/slide(\d+).xml',info.filename)
            notes=re.fullmatch(r'ppt/notesSlides/notesSlide(\d+).xml',info.filename)
            if slide or notes:
                i=int((slide or notes)[1])
                root=E.fromstring(data)
                changed=False
                if slide:
                    assert (root.get('show')=='0')==(i>8)
                    for shp in root.xpath('//*[local-name()="sp"]'):
                        key=(i,shp.xpath('.//*[local-name()="cNvPr"]')[0].get('id'))
                        if key in edits:
                            runs=shp.xpath('.//*[local-name()="t"]')
                            assert len(runs)==1
                            runs[0].text=edits[key]
                            if key==(5,'403'):
                                shp.xpath('.//*[local-name()="rPr"]')[0].set('sz','1550')
                            changed=True
                            found.add(key)
                else:
                    for elem in root.xpath('//*[local-name()="t"]'):
                        if elem.text and revised(elem.text)!=elem.text:
                            elem.text=revised(elem.text)
                            changed=True
                if changed:
                    data=E.tostring(root, encoding='UTF-8',xml_declaration=True, standalone=True)
            updated.writestr(info,data)
    assert found==set(edits)

def verify(path,rows):
    with ZipFile(path) as archive:
        assert not archive.testzip()
        assert len([n for n in archive.namelist() if re.fullmatch(r'ppt/charts/chart\d+.xml',n)])==4
        for i,row in enumerate(rows,1):
            text=''.join(E.fromstring(archive.read(f'ppt/notesSlides/notesSlide{i}.xml')).xpath('//*[local-name()="t"]/text()'))
            for part in row[2:5] if i<9 else row[3:4]:
                assert part in text,(i,part[:50])
            assert '第二位' not in text and 'second reader' not in text
        for i in [4,12]:
            assert E.fromstring(archive.read(f'ppt/slides/slide{i}.xml')).xpath('//*[local-name()="tbl"]')

def render(file,n,main):
    from win32com.client import Dispatch
    pres=Dispatch('PowerPoint.Application').Presentations.Open(str(file),ReadOnly=True,Untitled=True,WithWindow=False)
    try:
        assert pres.Slides.Count==n
        for slide in pres.Slides:
            assert bool(slide.SlideShowTransition.Hidden)==(slide.SlideIndex>main)
            slide.SlideShowTransition.Hidden=0
            for shape in slide.Shapes:
                if shape.HasTextFrame and shape.TextFrame.HasText:
                    tr=shape.TextFrame.TextRange
                    if tr.BoundHeight>shape.Height+2 or tr.BoundWidth>shape.Width+2:
                        raise ValueError((slide.SlideIndex,shape.Id,tr.Text[:55],tr.BoundWidth,shape.Width))
        pres.ExportAsFixedFormat(str(file.with_suffix('.pdf')),2,2,0,1,1,-1,None)
    finally:
        pres.Saved=True
        pres.Close()

def previews(pdf,folder,stem=''):
    with fitz.open(pdf) as doc:
        assert len(doc)==(5 if stem else 13)
        cols=3
        w,h=((262,372) if stem else (426,240))
        out=fitz.open()
        page=out.new_page(width=(w+6)*cols,height=(h+6)*((len(doc)+cols-1)//cols))
        for i,p in enumerate(doc):
            assert '�' not in p.get_text()
            name=(stem+str(i+1)) if stem else f'{i+1:02}'
            p.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(folder/f'{name}.png')
            x,y=(w+6)*(i%cols),(h+6)*(i//cols)
            page.show_pdf_page(fitz.Rect(x,y,x+w,y+h),doc,i)
        page.get_pixmap().save(folder/f'{stem}overview.png')
        out.close()

def main():
    PRIVATE.mkdir(exist_ok=True,parents=True)
    md=BASE.with_suffix('.md')
    old=md.read_text(encoding='utf8')
    content=revised(old)
    with tempfile.TemporaryDirectory(dir=PRIVATE) as tmp:
        file=Path(tmp)/BASE.with_suffix('.pptx').name
        update(BASE.with_suffix('.pptx'),file)
        # Both the script and its notes must pass before publishing the PowerPoint.
        rows=parse_text(content)
        verify(file,rows)
        render(file,13,8)
        previews(file.with_suffix('.pdf'),O/'previews')
        for ext in ['.pptx','.pdf']:
            shutil.copyfile(file.with_suffix(ext),BASE.with_suffix(ext))
            shutil.copyfile(file.with_suffix(ext),O/'show'/('OCS_Midterm_5min_EN'+ext))
        md.write_text(content,encoding='utf8')
    receipt={'main':8,'hidden':5,'charts':4,'seconds':sum(plan),'english_words':sum(len(r[2].split()) for r in rows),
             'files':{f.suffix:sha256(f.read_bytes()).hexdigest() for f in BASE.parent.glob(BASE.name+'.*')}}
    (O/'validation/current-deck.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    print(receipt)
if __name__=='__main__':main()
