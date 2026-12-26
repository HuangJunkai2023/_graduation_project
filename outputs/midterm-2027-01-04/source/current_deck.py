"""Publish the reviewed SWJTU midterm deck and check each editable exhibit against its source."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile

from lxml import etree as E
import openpyxl
import pymupdf as fitz

from panel_copy import PLAN as plan, ROWS, script, spoken_parts
from panel_deck import BASE, O, PRIVATE, ROOT, HASH, ORIGINAL, build, check_sources, load, render, save
from panel_objects import NS
from panel_deck import CONFIG_TABLE, METHOD_TABLE, SCORE_TABLE


def tm(n):
    return f'{n//60}:{n%60:02}'


def parse_text(body):
    assert body.strip() == script().strip(), 'The talk and the bilingual notes diverged. Check panel_copy.py.'
    return [list(row) for row in ROWS]


def parse():
    return parse_text(BASE.with_suffix('.md').read_text(encoding='utf-8-sig'))


def check_chart(archive, idx, labels, values):
    chart=E.fromstring(archive.read(f'ppt/charts/chart{idx}.xml'))
    ref=f'ppt/charts/_rels/chart{idx}.xml.rels'
    assert E.fromstring(archive.read(ref))[0].get('Target')==f'../embeddings/Chart{idx}.xlsx'
    series,=chart.xpath('//c:ser',namespaces=NS)
    cells=series.xpath('c:cat//c:pt/c:v/text()',namespaces=NS)
    cache=series.xpath('c:val//c:pt/c:v/text()',namespaces=NS)
    assert labels==cells and list(map(float,cache))==values,(idx,cells,cache)
    data=BytesIO(archive.read(f'ppt/embeddings/Chart{idx}.xlsx'))
    wb=openpyxl.load_workbook(data,data_only=False)
    try:
        ws=wb['Data']
        assert ws['B1'].value==series.xpath('c:tx//c:v/text()',namespaces=NS)[0]
        assert [ws.cell(k,1).value for k in range(2,len(labels)+2)]==labels
        assert [ws.cell(k,2).value for k in range(2,len(values)+2)]==values
        assert series.xpath('c:val//c:f/text()',namespaces=NS)==['Data!$B$2:$B$'+str(len(values)+1)]
        assert float(chart.xpath('//c:valAx/c:scaling/c:min/@val',namespaces=NS)[0])==0
        scale={1:64,2:16,3:64,4:2.5,5:12}[idx]
        assert float(chart.xpath('//c:valAx/c:scaling/c:max/@val',namespaces=NS)[0])==scale
        assert wb.active.title=='Data'
    finally:
        wb.close()


def verify(path,rows):
    assert [list(row) for row in rows]==[list(row) for row in ROWS]
    config,diag,lat,match,_=check_sources()
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        for prefix in ('slides/slide','notesSlides/notesSlide'):
            assert len([n for n in archive.namelist() if re.fullmatch(r'ppt/'+prefix+r'\d+.xml',n)])==13
        assert len([n for n in archive.namelist() if re.fullmatch(r'ppt/charts/chart\d+.xml',n)])==5
        assert len([n for n in archive.namelist() if n.startswith('ppt/embeddings/')])==5
        for name in archive.namelist():
            if name.endswith('.rels'):
                assert not E.fromstring(archive.read(name)).xpath('//*[@TargetMode="External"]')
        show=E.fromstring(archive.read('ppt/presProps.xml')).find('{*}showPr')
        assert show.get('useTimings')=='0' and show.get('loop')=='0'
        assert show.find('{*}sldRg').attrib=={'st':'1','end':'8'}
        charts,tables=[],[]
        for i,row in enumerate(rows,1):
            sl=E.fromstring(archive.read(f'ppt/slides/slide{i}.xml'))
            assert (sl.get('show')=='0') == (i>8)
            charts.extend([i]*len(sl.xpath('//c:chart',namespaces=NS)))
            tables.extend([i]*len(sl.xpath('//a:tbl',namespaces=NS)))
            if i>1:
                assert row[0] in sl.xpath('//a:t/text()',namespaces=NS),(i,row[0])
            notes=E.fromstring(archive.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            tx=notes.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
            sec=f"{row[1]} seconds" if row[1] else "Questions only"
            parts=spoken_parts(i)
            assert ' '.join(parts)==row[2]
            speech=[*parts,'中文对照　'+row[3]] if row[1] else [row[3],*parts]
            expected=['Notes',f'Slide {i}    {sec}',*speech,'提示　'+row[4],'','','Sources',row[5]]
            paragraphs=tx.xpath('./a:p',namespaces=NS)
            assert [''.join(p.xpath('.//a:t/text()',namespaces=NS)) for p in paragraphs]==expected,i
            for paragraph,line in zip(paragraphs,expected):
                bullet=bool(paragraph.xpath('./a:pPr/a:buChar',namespaces=NS))
                assert bullet==(line not in ('Notes','Sources','')),(i,line)
                if line in ('Notes','Sources'):
                    assert paragraph.xpath('.//a:rPr/@b',namespaces=NS)==['1']
            if i in (4,5,10):
                native=sl.xpath('//a:tbl',namespaces=NS)
                expected_table={4:CONFIG_TABLE,5:METHOD_TABLE,10:SCORE_TABLE}[i]
                actual=[[''.join(c.xpath('.//a:t/text()',namespaces=NS)) for c in line.xpath('a:tc',namespaces=NS)]
                        for line in native[0].xpath('a:tr',namespaces=NS)]
                assert actual==expected_table,(i,actual)
            if i==10:
                vals=native[1].xpath('a:tr[position()>1]',namespaces=NS)
                assert [[int(c) for c in line.xpath('a:tc[position()>1]//a:t/text()',namespaces=NS)]
                        for line in vals]==diag
        assert charts==[5,5,6,13,13] and tables==[4,5,7,10,10,12]
        labels=['BM25','Dense','Hybrid']
        check_chart(archive,1,labels,[config[k]['recall_at_5']['numerator'] for k in ('B1','B2','B3')])
        check_chart(archive,2,['Filter off','Filter on'],[13,16])
        check_chart(archive,3,['Flash','V4 Pro'],match)
        check_chart(archive,4,['Flash','V4 Pro'],lat)
        check_chart(archive,5,labels,diag[3])
        original=PRIVATE/'midterm-c92c960.pptx'
        if not original.exists():
            import subprocess
            original.write_bytes(subprocess.check_output(['git','show',ORIGINAL],cwd=ROOT))
        assert sha256(original.read_bytes()).hexdigest()==HASH
        with ZipFile(original) as master:
            for name in master.namelist():
                if name.startswith(('ppt/slideMasters/','ppt/slideLayouts/','ppt/theme/')) or name=='ppt/slides/slide1.xml':
                    assert master.read(name)==archive.read(name),name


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



def editing_probe(ppt):
    """Check that PowerPoint can edit the actual native objects on a detached copy."""
    from win32com.client import Dispatch
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=PRIVATE) as folder:
        tmp=Path(folder)/'check.pptx'
        app=Dispatch('PowerPoint.Application')
        work=app.Presentations.Open(str(ppt.resolve()),ReadOnly=True,Untitled=True,WithWindow=False)
        try:
            def specimen(deck):
                title=next(sh for sh in deck.Slides(2).Shapes if sh.Name=='Title')
                table=next(sh for sh in deck.Slides(4).Shapes if sh.HasTable)
                chart=next(sh for sh in deck.Slides(5).Shapes if sh.HasChart)
                return title,table,chart
            title,table,chart=specimen(work)
            title.TextFrame.TextRange.Text='Editable title'
            table.Table.Cell(2,1).Shape.TextFrame.TextRange.Text='Editable row'
            initial=chart.Width
            chart.Width=initial-8
            assert tuple(chart.Chart.SeriesCollection(1).Values)==(62,49,61)
            work.SaveCopyAs(str(tmp),24)
        finally:
            work.Saved=True
            work.Close()
        reread=app.Presentations.Open(str(tmp),ReadOnly=True,Untitled=True,WithWindow=False)
        try:
            title,table,chart=specimen(reread)
            assert title.TextFrame.TextRange.Text=='Editable title'
            assert table.Table.Cell(2,1).Shape.TextFrame.TextRange.Text=='Editable row'
            assert abs(chart.Width-initial+8)<.05
            assert tuple(chart.Chart.SeriesCollection(1).Values)==(62,49,61)
            assert reread.Slides.Count==13 and reread.SlideShowSettings.EndingSlide==8
            assert all(bool(sl.SlideShowTransition.Hidden)==(sl.SlideIndex>8) for sl in reread.Slides)
        finally:
            reread.Saved=True
            reread.Close()
    return 'PowerPoint save and reopen of a temporary copy. Text edit, table edit, chart resize and native data verified.'


def publish(folder, dry=False):
    ppt=folder/BASE.with_suffix('.pptx').name
    rows=parse_text(ppt.with_suffix('.md').read_text(encoding='utf8'))
    verify(ppt,rows)
    native=load(folder/'powerpoint.json')
    assert not native['warnings'] and len(native['native'])==11
    with fitz.open(ppt.with_suffix('.pdf')) as doc:
        assert len(doc)==13
        for n,slide in enumerate(doc):
            text=' '.join(slide.get_text().split())
            assert '�' not in text and len(text)>40
            if n:assert ' '.join(rows[n][0].split()) in text,(n+1,text[:80])
    summary=dict(main=8,hidden=5,seconds=sum(plan),english_words=sum(len(r[2].split()) for r in rows[:8]),
                 notes_in_two_languages=13,charts=5,embedded_workbooks=5,tables=6,
                 matched_primary_metric_cells=35,matched_supplementary_cells=12,
                 native_layout_warnings=native['warnings'],template_source_sha256=HASH,
                 files={x:sha256(ppt.with_suffix(x).read_bytes()).hexdigest() for x in ('.pptx','.pdf','.md')})
    for check in ('integrity','layout'):
        if not (folder/(check+'.json')).exists():continue
        result=load(folder/(check+'.json'))
        assert result['finding_count']==0
        assert all(item['slide']==1 and item['kind']=='object_outside_slide_boundary'
                   for item in result.get('warnings',[]))
        summary[check]={'findings':0,'unchanged_cover_overhangs':result.get('warnings',[])}
    summary['editable']=editing_probe(ppt)
    assert summary['files']['.pptx']==sha256(ppt.read_bytes()).hexdigest()
    print(summary['editable'])
    if dry:
        print('All checks passed on the review copy.')
        return
    files=[]
    for ext in ('.pptx','.pdf','.md'):
        files.append((ppt.with_suffix(ext),BASE.with_suffix(ext)))
        if ext!='.md':
            files.append((ppt.with_suffix(ext),O/'show'/('OCS_Midterm_5min_EN'+ext)))
    for stem in [f'{i:02}' for i in range(1,14)]+['overview']:
        files.append((folder/'previews'/(stem+'.png'),O/'previews'/(stem+'.png')))
    # The approved draft, its visual review, and the copies opened by the student are identical.
    for src,target in files:
        assert src.exists() and src.stat().st_size>0
        if target.exists():
            with target.open('r+b'):pass
    for src,target in files:
        shutil.copyfile(src,target)
        assert target.read_bytes()==src.read_bytes()
    save(O/'validation/current-deck.json',json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print('Published',len(files),'files for the',summary['english_words'],'word presentation.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accept',type=str,help='Publish an already rendered and reviewed local draft, e.g. p3.')
    parser.add_argument('--check',action='store_true',help='Verify without replacing any published files.')
    opts=parser.parse_args()
    if opts.accept:
        assert re.fullmatch(r'[A-Za-z0-9_-]+',opts.accept)
        publish(PRIVATE/opts.accept,opts.check)
    else:
        ppt=build(PRIVATE/'rebuild')
        render(ppt)
        publish(ppt.parent,opts.check)


if __name__=='__main__':
    main()
