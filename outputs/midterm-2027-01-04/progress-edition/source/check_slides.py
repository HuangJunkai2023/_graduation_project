"""Render a temporary copy with hidden slides visible. Check both saved files in PowerPoint."""
from produce import *
import subprocess,shutil,tempfile
from PIL import Image
from win32com.client import Dispatch
import pymupdf as fitz
import openpyxl
from io import BytesIO

def run():
    helper=max((Path.home()/'.codex/plugins/cache/openai-primary-runtime/presentations').glob('*/skills/presentations/container_tools'),key=lambda f:f.parents[2].name)
    output=OUT/'previews'
    output.mkdir(exist_ok=True)
    result={}
    sheets=narratives()
    app=Dispatch('PowerPoint.Application')
    for variant,rows in zip(['EN','Explained'],sheets):
        path=OUT/(NAME+'_'+variant+'.pptx')
        report=result[variant]={'sha256':digest(path)}
        for check in ['layout_geometry','package_integrity']:
            cmd=[sys.executable,'-B','-X','utf8',str(helper/f'inspect_presentation_{check}.py'),str(path)]
            if check=='layout_geometry':
                cmd+=['--expected-slide-count','17','--cover-role','preserve','--cover-exhibit-source',str(BASE)]
            obj=json.loads(subprocess.check_output(cmd))
            print(variant,check,obj['finding_count'],str(obj.get('findings'))[:600],flush=True)
            assert obj['finding_count']==0 and all(w['slide']==1 and w['kind']=='object_outside_slide_boundary' for w in obj.get('warnings',[]))
            report[check]=dict(findings=0,original_cover_warnings=obj.get('warning_count',0))
        with ZipFile(path) as z,ZipFile(BASE) as base:
            for k in base.namelist():
                if k.startswith(('ppt/theme','ppt/slideMasters','ppt/slideLayouts')) or k=='ppt/slides/slide1.xml':
                    assert base.read(k)==z.read(k)
            for j,values in [(1,[62,49,61]),(2,[13,16]),(6,[6,52])]:
                sheet=openpyxl.load_workbook(BytesIO(z.read(f'ppt/embeddings/Chart{j}.xlsx')),data_only=True).active
                assert sorted(sheet.cell(i+2,2).value for i in range(len(values)))==sorted(values)
        with tempfile.TemporaryDirectory() as td:
            copy=Path(td)/('working_'+variant+'.pptx')
            shutil.copyfile(path,copy)
            pres=app.Presentations.Open(str(copy),True,True,False)
            try:
                sh=pres.SlideShowSettings
                assert pres.Slides.Count==17 and sh.StartingSlide==1 and sh.EndingSlide==8
                gaps=[];bad=[];tables=charts=0
                for sl in pres.Slides:
                    i=sl.SlideIndex
                    assert bool(sl.SlideShowTransition.Hidden)==(i>8)
                    tb=sl.NotesPage.Shapes.Placeholders(2)
                    txt=tb.TextFrame.TextRange
                    assert all(t in txt.Text for pair in rows[i-1]["pairs"] for t in pair)
                    gaps.append(round(tb.Top+tb.Height-txt.BoundTop-txt.BoundHeight,1))
                    for shape in sl.Shapes:
                        if shape.HasChart:charts+=1
                        if shape.HasTable:tables+=1
                        if not (shape.HasTextFrame and shape.TextFrame.HasText):continue
                        t=shape.TextFrame.TextRange
                        overflow=max(t.BoundHeight-shape.Height,t.BoundWidth-shape.Width)
                        if overflow>3:bad.append((i,t.Text[:45],round(overflow)))
                print('Native readback',charts,tables,gaps,bad,flush=True)
                assert min(gaps)>0 and not bad and tables>=5 and charts==3
                report.update(charts=charts,tables=tables,overflow=bad,minimum_notes_clearance_pt=min(gaps),bilingual_notes=17,visible=8,hidden=9)
                if variant=='EN':
                    for sl in pres.Slides:sl.SlideShowTransition.Hidden=False
                    sh.RangeType=1
                    sh.EndingSlide=17
                    pres.PrintOptions.PrintHiddenSlides=-1
                    pres.PrintOptions.RangeType=1
                    pres.ExportAsFixedFormat(str(path.with_suffix('.pdf')),2,2,0,1,1,-1,None,1)
            finally:
                pres.Saved=True
                pres.Close()
        assert digest(path)==report['sha256']
    with fitz.open(OUT/(NAME+'_EN.pdf')) as doc:
        assert len(doc)==17
        thumb=Image.new('RGB',(4*484,5*278),'#d5dee7')
        for i,pg in enumerate(doc,1):
            body=' '.join(pg.get_text().split())
            assert '�' not in body and (i==1 or sheets[0][i-1]['title'] in body),(i,body[:100])
            if i==7:assert all(x in body for x in ['62/64','61/64','49/64','400 first attempts'])
            png=output/f'{i:02}.png'
            pg.get_pixmap(matrix=fitz.Matrix(2,2)).save(png)
            with Image.open(png) as im:
                thumb.paste(im.resize((480,270),Image.Resampling.LANCZOS),(((i-1)%4)*484+2,((i-1)//4)*278+4))
        thumb.save(OUT/'Overview.png')
    write(OUT/'presentation_checks.json',json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run()
