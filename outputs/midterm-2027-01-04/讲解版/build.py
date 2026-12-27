"""Build local, untimed teaching versions without changing the short rehearsals.
Run with the project's Windows Python, Chrome and python build dependencies.
"""
from pathlib import Path
import sys, re, json, hashlib, os
from html import escape as esc
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from copy import deepcopy

from playwright.sync_api import sync_playwright
import pymupdf as fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "source"))
from panel_objects import E, NS, A, P, BLUE, NAVY, GREY, TEAL, el, lines, xml
from panel_copy import ROWS

FLASH = ROOT / "outputs/iteration-20261226/expansion/defense"
BASE = ROOT / "docs/OCS_Midterm_Defense_EN.pptx"
SPEECH = (HERE / "speech.txt").read_text("utf8")

def content(flash):
    if flash:
        old = (FLASH/"OCS_Midterm_Flash_CN_EN.md").read_text("utf8")
        titles = [line.split("　",2)[1] for line in old.splitlines() if line.startswith("## ")]
        refs = re.findall(r"^依据　(.*)$",old,re.M)
        variants = ["12 月 26 日 Flash 回放",
                    "The Flash build passed 252 tests in a clean environment. These tests check how the program runs. They don’t tell us how often it gives the right answer.",
                    "Flash 版在全新环境中通过了 252 项程序测试。这些测试检查程序是否按设计运行，问答准确率还要另外测。"]
    else:
        titles = [r[0] for r in ROWS]
        refs = [r[5] for r in ROWS]
        variants = ["12 月 V4 Pro 回放",
                    "This build passed 249 automated tests and 21 browser checks. These tests check how the program runs. They don’t tell us how often it gives the right answer.",
                    "这一版通过了 249 项自动化测试和 21 项浏览器检查。这些测试检查程序是否按设计运行，问答准确率还要另外测。"]
    body = SPEECH
    for token, value in zip(["【演示】","【测试英】","【测试中】"],variants):
        body = body.replace(token,value)
    parts = re.split(r"^# ",body,flags=re.M)[1:]
    assert len(titles)==len(refs)==(17 if flash else 13) and len(parts)==17
    result = []
    for i,(part,title,ref) in enumerate(zip(parts,titles,refs),1):
        idx, cue, *pairs = part.strip().splitlines()
        assert int(idx)==i and len(pairs)%2==0 and all(pairs)
        pairs=list(zip(pairs[::2],pairs[1::2]))
        assert all(re.search("[a-zA-Z]",a) and re.search("[一-龥]",z) for a,z in pairs)
        result.append(dict(i=i,title=" ".join(title.split()),cue=cue,source=ref,pairs=pairs))
    return result

def addnotes(original,r):
    root = E.fromstring(original)
    # Only the personal notes sheet uses a small thumbnail. The actual slide is untouched.
    for role,rect in (("sldImg",(193,7,154,86.625)),("body",(18,102,504,571))):
        sp=root.xpath('//p:sp[.//p:ph[@type="'+role+'"]]',namespaces=NS)[0]
        prop=sp.find('{*}spPr')
        for k in list(prop):
            if k.tag.endswith("}xfrm"):prop.remove(k)
        tr=E.Element("{"+A+"}xfrm")
        prop.insert(0,tr)
        x,y,w,h=[round(12700*t) for t in rect]
        el(tr,A,"off",x=x,y=y)
        el(tr,A,"ext",cx=w,cy=h)
    tx=sp.find('{*}txBody')
    for k in list(tx):
        if k.tag.endswith('}p'):tx.remove(k)
    tx.find('{*}bodyPr').attrib.update({'lIns':'0','rIns':'0','tIns':'0','bIns':'0'})
    n=r["i"]
    size={4:9,5:8.5,6:10,7:10,8:10,10:10,12:10}.get(n,10.5)
    lines(tx,"Notes",size,BLUE,True,'l')
    lines(tx,("Slide %02d    "%n)+("Main talk" if n<=8 else "Questions only"),size,GREY,True,"l",bullet=True)
    sections=[("English",0),("中文对照",1)]
    if n>8:sections.reverse()
    for label,j in sections:
        lines(tx,label,size,BLUE,True,'l',zh=j==1)
        for pair in r["pairs"]:
            lines(tx,pair[j],size,NAVY,False,'l',bullet=True,zh=j==1)
    lines(tx,"提示　"+r["cue"],9,TEAL,False,'l',bullet=True,zh=True)
    lines(tx,'\n',6,GREY,False,'l')
    lines(tx,"Sources",8,BLUE,True,'l')
    lines(tx,r["source"],8,GREY,False,'l',bullet=True)
    return xml(root)

def deck(src,out,rows):
    notes={f"ppt/notesSlides/notesSlide{r['i']}.xml":r for r in rows}
    with ZipFile(src) as a, ZipFile(out,"w") as z:
        for item in a.infolist():
            k=item.filename
            raw=a.read(k)
            z.writestr(deepcopy(item),addnotes(raw,notes[k]) if k in notes else raw)
    with ZipFile(src) as a, ZipFile(out) as z:
        assert not z.testzip() and z.namelist()==a.namelist()
        assert {k for k in z.namelist() if z.read(k)!=a.read(k)}==set(notes)
        for key,r in notes.items():
            body=E.fromstring(z.read(key)).xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
            txt=body.xpath('.//a:t/text()',namespaces=NS)
            assert all(t in txt for pair in r["pairs"] for t in pair)
            assert "提示　"+r["cue"] in txt and txt[-1]==r["source"] and txt[0]=="Notes"
            assert len(body.xpath('./a:p[a:pPr/a:buChar]',namespaces=NS))==2*len(r["pairs"])+3
            assert len(body.xpath('./a:p[not(a:r)]',namespaces=NS))==2

STYLE="""@page{size:A4;margin:0}
*{box-sizing:border-box}body{margin:0;color:#162e45;font:16px/1.42 Arial,"Microsoft YaHei",sans-serif}
section{width:210mm;height:296.8mm;page-break-after:always;padding:14mm 15mm 15mm;position:relative}
section:last-child{page-break-after:auto}
header,footer{display:flex;justify-content:space-between;font-size:13px;color:#506477}
header{border-bottom:2px solid #174c83;padding-bottom:8px}
footer{position:absolute;bottom:9mm;left:15mm;right:15mm;border-top:1px solid #ccd8df;padding-top:6px}
b{color:#116e68}h1{font-size:25px;color:#144c8a;line-height:1.2;margin:15px 0 10px}
aside{font-size:14px;line-height:1.6;color:#184863;background:#eef5fa;padding:9px 12px;margin:12px 0}
article{margin:0 0 11px;border-top:1px solid #dce7ee;padding-top:9px}
article:first-child{border-top:none}p{margin:0 0 5px}p.en{font-size:17.5px;line-height:1.38;color:#142f48}
p.zh{font-size:15px;line-height:1.52;color:#455e71}
small{display:block;color:#5b6d7c;font:12px/1.35 Arial,sans-serif;padding-top:4px}
"""
def print_text(rows,folder,stem,version):
    intro="第 1–8 页是英文主讲，中文逐段对照。第 9 页起是备答，按现场问题选用。指图提示和出处不用念。"
    md=["# 中期答辩逐页详讲稿", version, intro]
    html=[]
    for r in rows:
        n=r['i']
        tag='英文主讲' if n<=8 else '问答备用'
        name=f"{n:02}　{r['title']}"
        md.extend([f"## {name}",f"**{tag}**　{r['cue']}"])
        for a,z in r["pairs"]: md.extend([a,z] if n<=8 else [z,a])
        md.append("**出处**　"+r["source"])
        cards=[]
        for a,z in r["pairs"]:
            t=[f'<p class="en">{esc(a)}</p>',f'<p class="zh">{esc(z)}</p>']
            cards.append('<article>'+''.join(t if n<=8 else t[::-1])+'</article>')
        html.append(f"""<section data-num="{n}"><header><b>交大中期答辩　 /　 {tag}</b><span>{version}</span></header>
<h1>{esc(name)}</h1><aside>{esc(r['cue'])}</aside><main>{''.join(cards)}</main>
<small>{esc(r['source'])}</small><footer><span>黄俊凯　 /　 逐页详讲稿</span><b></b></footer></section>""")
    (folder/(stem+".md")).write_text("\n\n".join(md)+"\n",encoding="utf8",newline="\n")
    target=folder/(stem+".pdf")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        page=browser.new_page(offline=True)
        page.emulate_media(media="print")
        page.set_content("<meta charset=utf-8><style>"+STYLE+"</style>"+''.join(html))
        dims=page.evaluate("""async()=>{await document.fonts.ready;
          let gap=s=>s.querySelector("footer").getBoundingClientRect().top-s.querySelector("small").getBoundingClientRect().bottom;
          for(let s of Array.from(document.querySelectorAll('section'))){
            if(gap(s)>15)continue;
            let t=s.cloneNode(true); s.after(t);
            let rows=Array.from(s.querySelectorAll('article')),count=rows.length;
            t.querySelector('h1').textContent+='（续）';
            t.querySelector('aside').remove();
            s.querySelector('small').textContent="下一页接着讲同一张幻灯片。";
            let best=0,score=-1e6;
            for(let i=1;i<count;i++){
              s.querySelector('main').replaceChildren(...rows.slice(0,i));
              t.querySelector('main').replaceChildren(...rows.slice(i));
              let m=Math.min(gap(s),gap(t)); if(m>score){best=i;score=m}
            }
            s.querySelector('main').replaceChildren(...rows.slice(0,best));
            t.querySelector('main').replaceChildren(...rows.slice(best));
          }
          return Array.from(document.querySelectorAll('section')).map((s,i)=>{
            s.querySelector("footer b").textContent='PPT '+s.dataset.num+'　 /　 '+(i+1);
            return [Number(s.dataset.num),Math.floor(gap(s)),s.scrollWidth-s.clientWidth]
          })
        }""")
        print(stem,dims,flush=True)
        assert min(v[1] for v in dims)>9 and max(v[2] for v in dims)==0
        page.pdf(path=str(target),print_background=True,prefer_css_page_size=True,outline=True)
        browser.close()
    norm=lambda t:re.sub(r"\s+","",t).replace("ﬁ","fi").replace("ﬂ","fl")
    with fitz.open(target) as doc:
        assert len(doc)==len(dims)
        for r in rows:
            text=norm(''.join(doc[j].get_text() for j,v in enumerate(dims) if v[0]==r['i']))
            assert '�' not in text and norm(r['cue']) in text
            for pair in r["pairs"]:
                for t in pair: assert norm(t) in text,(r["i"],t)
    return len(dims)

def main():
    with TemporaryDirectory(dir=HERE) as tmp:
        folder=Path(tmp)
        for flash,src,stem,ver in [(False,BASE,'OCS_Midterm_Explained','V4 Pro 演示版'),(True,FLASH/'OCS_Midterm_Flash_EN.pptx','OCS_Midterm_Flash_Explained','Flash 演示版')]:
            rows=content(flash)
            deck(src,folder/(stem+'.pptx'),rows)
            pages=print_text(rows,folder,stem,ver)
            print(stem, 'pages',pages, 'words by slide', [sum(len(p[0].split()) for p in r['pairs']) for r in rows[:8]])
        for file in folder.iterdir():os.replace(file,HERE/file.name)

if __name__=="__main__":
    main()
