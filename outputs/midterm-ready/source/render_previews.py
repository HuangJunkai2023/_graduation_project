"""Render every final PDF page and make contact sheets for projection and print QA."""
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
WORK=HERE.parents[2]/"project/qa_system/runtime/midterm-ready"
PRE=OUT/"previews"

def render(source, folder, prefix, width):
    folder.mkdir(parents=True, exist_ok=True)
    paths=[]
    with pymupdf.open(source) as pages:
        for i,page in enumerate(pages,1):
            path=folder/f"{prefix}{i:02d}.png"
            scale=width/page.rect.width
            page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False).save(path)
            paths.append(path)
    return paths

def sheet(paths,dest,columns,tw,th,labels):
    rows=(len(paths)+columns-1)//columns
    unit=round(tw/22)
    img=Image.new("RGB",(columns*(tw+12)+12,rows*(th+unit+15)+12),"#E6ECF0")
    draw=ImageDraw.Draw(img)
    font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",max(13,unit-1))
    for i,(path,label) in enumerate(zip(paths,labels)):
        x=12+(i%columns)*(tw+12);y=12+(i//columns)*(th+unit+15)
        with Image.open(path) as page:
            page.thumbnail((tw,th));img.paste(page,(x,y))
        draw.text((x+3,y+th+2),label,fill="#1A3651",font=font)
    img.save(dest,optimize=True)

def main():
    slides=render(OUT/"OCS_Midterm_Defense_EN.pdf",PRE,"slide-",1440)
    import json
    picks = [row["page"]-1 for row in json.loads((HERE/"talk.json").read_text(encoding="utf8")) if row["short_zh"]]
    with pymupdf.open(OUT/"OCS_Midterm_Defense_EN.pdf") as original:
        with pymupdf.open() as reduced:
            for number in picks:
                reduced.insert_pdf(original,from_page=number,to_page=number,final=int(number==picks[-1]))
            reduced.set_metadata({"title":"OCS midterm defence | Five-minute route", "author":"Junkai Huang"})
            reduced.save(OUT/"training/OCS_Midterm_5min.pdf",garbage=4,deflate=True)
    labels=[f"{n:02d}" + ("  /  backup" if n>17 else "") for n in range(1,len(slides)+1)]
    sheet(slides,PRE/"overview.png",4,400,225,labels)
    for i in range(0,len(slides),4):
        sheet(slides[i:i+4],WORK/f"review-slides-{i+1:02}.png",2,720,405,labels[i:i+4])
    school=[];sl=[]
    for source in sorted((OUT/"school").glob("*.pdf")):
        n=source.name[0]
        pp=render(source,PRE/"school",f"form-{n}-",1040)
        school+=pp;sl.extend([f"{n} / {i}" for i in range(1,len(pp)+1)])
    if school:sheet(school,WORK/"review-school.png",2,470,665,sl)
if __name__=="__main__":
    main()
