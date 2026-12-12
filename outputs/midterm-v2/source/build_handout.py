"""Make an offline, two-page speaking aid with searchable Chinese text and real UI excerpts."""
from pathlib import Path
import pymupdf as pdf
from PIL import Image

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
BROWSER=HERE.parents[2]/'project/qa_system/runtime/midterm-20261212/browser'
ASSETS=HERE/'assets'
BLUE=(0.07,0.28,0.53)
INK=(0.09,0.18,0.26)
TEAL=(0.02,0.42,0.41)
MUTED=(0.28,0.37,0.42)
LIGHT=(0.90,0.94,0.95)

def label(page,x,y,t,size=13,color=INK,bold=False):
    page.insert_text((x,y),t,fontname="YaheiB" if bold else "Yahei",fontsize=size,color=color)
def block(page,x,y,w,h):
    page.draw_rect(pdf.Rect(x,y,x+w,y+h),color=None,fill=LIGHT)
def new_page(doc):
    p=doc.new_page(width=842,height=595)
    for name,fn in [('Yahei','msyh.ttc'),('YaheiB','msyhbd.ttc')]:
        p.insert_font(fontname=name,fontfile='C:/Windows/Fonts/'+fn)
    return p
def main():
    normal=ASSETS/'accepted-result.png'
    missing=ASSETS/'missing-result.png'
    weak=ASSETS/'held-result.png'
    doc=pdf.open()
    p=new_page(doc)
    label(p,38,49,"一张图讲清接触网标准问答",28,BLUE,True)
    label(p,39,78,"评委问一个数字，你带他看清楚用的是哪本书、哪个对象、哪一句原文。",15,MUTED)
    for j,(h,b,c) in enumerate([
            ("认书","先确认标准号和年份。","指代含糊就请读者选。"),
            ("翻页","BM25 找关键词。","Dense 找语义，Hybrid 合并。"),
            ("看依据","Evidence Gate 检查候选。","证据太弱就停下来。"),
            ("回原文","DeepSeek 整理并标来源。","打开原页核对对象与条件。")]):
        x=38+j*194
        block(p,x,112,177,104)
        label(p,x+11,144,h,19,TEAL,True)
        label(p,x+11,174,b,11.1)
        label(p,x+11,196,c,10.3)
        if j<3:label(p,x+178,174,"›",22,TEAL,True)
    label(p,39,252,"沿着一次扭矩测试仪查询往下讲",19,BLUE,True)
    label(p,39,284,"问的是仪器精度，Dense 答了装配扭矩公差。两者都有来源、都有数字，所指对象却不同。",15)
    label(p,39,311,"11 月混合组给出精度应优于 ±3%。位置是 TB/T 2074-2020，PDF 文件第 10 页，5.6.2。",15)
    for j,(h,b) in enumerate([
            ("RQ1　找对段落了吗","可答 64 题，前五命中 BM25 62、Dense 49、Hybrid 61。"),
            ("RQ2　拿对版本了吗","正式错版两组均为 0/68。另测条款与年份，首位命中从 13/16 到 16/16。"),
            ("RQ3　门控改了什么","370 段留下 348 段，开关两组无支持答案均为 1/80。")]):
        y=357+j*50
        label(p,39,y,h,14,TEAL,True);label(p,246,y,b,13.4)
    p.draw_line((39,483),(802,483),color=LIGHT,width=1.3)
    label(p,39,517,"12 月引文重合　Flash 50/64，Pro 56/64。完整正确率只引用 11 月评分。",15,BLUE,True)
    label(p,39,563,"黄俊凯  /  西南交通大学－利兹学院  /  中期答辩随身卡",10,MUTED)
    label(p,756,563,"1 / 2",11,MUTED)
    p=new_page(doc)
    label(p,38,45,"现场优先演示这四种情况",26,BLUE,True)
    label(p,39,75,"2026 年 12 月 12 日实拍。断网可直接用“离线回放”展示 003 和 041，缺版和澄清用本地 BM25。",14,MUTED)
    rows=[
        ("问准了","紧固力矩试验的定义。","引用指向指定版第 6 页。",normal),
        ("说不清","上文同时提到两本标准。","问清所指，再接着回答原问题。",ASSETS/'choice-result.png'),
        ("缺版本","请求冻结库未收录的 2010 版。","界面列出目前收录的年份。",missing),
        ("核符号","正负号被识别成了汉字。","暂停作答，带读者回到第 10 页。",weak)]
    for i,(h,b,c,path) in enumerate(rows):
        y=100+i*106
        block(p,38,y,767,96)
        label(p,50,y+27,h,16,TEAL,True)
        label(p,50,y+52,b,11.5);label(p,50,y+76,c,10.7)
        p.insert_image(pdf.Rect(282,y+8,794,y+88),filename=str(path),keep_proportion=True)
    label(p,39,544,"首尾两幅是 Pro 实测。中间两幅没有调用问答模型。独立专家复核及跨版正文验证仍待完成。",12,MUTED)
    label(p,755,563,"2 / 2",11,MUTED)
    doc.set_metadata({"title":"中期答辩随身卡","subject":"研究认知图和实际系统离线演示"})
    doc.subset_fonts()
    doc.save(OUT/'training/中期答辩随身卡.pdf',garbage=4,deflate=True)
    doc.close()
if __name__=='__main__':
    main()
