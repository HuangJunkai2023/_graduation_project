"""Generate the presentation pair and bilingual handouts. Run in the original project."""
from facts import *
from narration import narratives,old
from design import design,package_zip
from panel_objects import E,NS
import argparse
NAME="OCS_Midterm_Progress"
def build(printout=True):
    audit()
    short,long=narratives()
    content=design(short)
    for suffix,items,headline in [('_EN',short,'正式稿　 /　 4 分 45 秒'),('_Explained',long,'详讲稿　 /　 自主控制时间')]:
        deck=content.copy()
        for r in items:
            i=r['i']
            key=f'ppt/notesSlides/notesSlide{i}.xml'
            n=E.fromstring(old.addnotes(content[key],r))
            tx=n.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
            if i<=8:
                tx.xpath('./a:p/a:r/a:t',namespaces=NS)[1].text=f"Slide {i:02}    "+(f"{r['sec']} seconds" if items==short else "Extended talk")
            if items==short and i<=8:
                for run in tx.xpath('./a:p/a:r/a:rPr',namespaces=NS):
                    if int(run.get('sz'))>=850:run.set('sz','1300')
            deck[key]=E.tostring(n,encoding='UTF-8',xml_declaration=True,standalone=True)
        path=OUT/(NAME+suffix+'.pptx')
        path.write_bytes(package_zip(deck))
        with ZipFile(path) as z:
            assert not z.testzip()
            for r in items:
                i=r['i']
                doc=E.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
                strings=doc.xpath('//a:t/text()',namespaces=NS)
                assert all(t in strings for pair in r['pairs'] for t in pair) and r['source'] in strings
                assert "提示　"+r["cue"] in strings and "Sources" in strings
                slide=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
                assert (slide.get('show')=='0')==(i>8)
                assert i==1 or r['title'] in slide.xpath('//a:t/text()',namespaces=NS)
        if printout:
            old.print_text(items,OUT,NAME+suffix+'_Script',headline)
            md=OUT/(NAME+suffix+'_Script.md')
            write(md,read(md).replace('中期答辩逐页详讲稿','中期答辩逐页双语讲稿'))
    with ZipFile(OUT/(NAME+'_EN.pptx')) as a,ZipFile(OUT/(NAME+'_Explained.pptx')) as b:
        assert set(a.namelist())==set(b.namelist())
        changes={k for k in a.namelist() if a.read(k)!=b.read(k)}
        assert changes=={f'ppt/notesSlides/notesSlide{i}.xml' for i in range(1,9)},changes
    print('Identical slides with separate bilingual speaker notes.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--decks-only',action='store_true')
    build(not p.parse_args().decks_only)
