"""Make an offline, two-page speaking aid with searchable Chinese text and real UI excerpts."""
from pathlib import Path
import pymupdf as pdf


HERE=Path(__file__).resolve().parent
OUT=HERE.parent
ASSETS=OUT.parent/'midterm-v2/source/assets'
BLUE=(0.07,0.28,0.53)
INK=(0.09,0.18,0.26)
TEAL=(0.02,0.42,0.41)
MUTED=(0.28,0.37,0.42)
LIGHT=(0.90,0.94,0.95)
CHARS={'Yahei':set(), 'YaheiB':set()}

def label(page,x,y,t,size=13,color=INK,bold=False):
    fontname="YaheiB" if bold else "Yahei"
    CHARS[fontname].update(t)
    page.insert_text((x,y),t,fontname=fontname,fontsize=size,color=color)
def block(page,x,y,w,h):
    page.draw_rect(pdf.Rect(x,y,x+w,y+h),color=None,fill=LIGHT)
def new_page(doc):
    p=doc.new_page(width=842,height=595)
    for name,fn in [('Yahei','msyh.ttc'),('YaheiB','msyhbd.ttc')]:
        p.insert_font(fontname=name,fontfile='C:/Windows/Fonts/'+fn)
    return p

def map_card_text(doc):
    # The complete TTC includes glyphs outside the BMP. Keep only actual text
    # in ToUnicode to avoid malformed five-digit mappings for unused glyphs.
    for ref, _, _, _, name, encoding in doc[0].get_fonts():
        assert encoding=='Identity-H'
        fn='msyhbd.ttc' if name=='YaheiB' else 'msyh.ttc'
        font=pdf.Font(fontfile='C:/Windows/Fonts/'+fn)
        pairs=sorted((font.has_glyph(ord(c)), c.encode('utf-16-be').hex()) for c in CHARS[name])
        assert pairs[0][0] and len({g for g,_ in pairs})==len(pairs)
        lines=['/CIDInit /ProcSet findresource begin','12 dict begin','begincmap',
               '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def',
               '/CMapName /Adobe-Identity-UCS def','/CMapType 2 def',
               '1 begincodespacerange','<0000> <FFFF>','endcodespacerange']
        for start in range(0,len(pairs),100):
            group=pairs[start:start+100]
            lines+=[f'{len(group)} beginbfchar',*(f'<{g:04x}> <{c}>' for g,c in group),'endbfchar']
        lines+=['endcmap','CMapName currentdict /CMap defineresource pop','end','end','']
        cmap=int(doc.xref_get_key(ref,'ToUnicode')[1].split()[0])
        doc.update_stream(cmap,'\n'.join(lines).encode('ascii'))

def main():
    doc=pdf.open()
    p=new_page(doc)
    label(p,38,45,"中期答辩  /  为什么引对了页码还会答错？",24,BLUE,True)
    label(p,39,75,"黄俊凯    2026 年 12 月 17 日    按 8 分钟主讲、5 分钟提问排练，具体用时以本届安排为准。",13,MUTED)
    for j,(h,b,c) in enumerate([
            ("P1–6　问题","041 问仪器精度。","同一页还有装配力矩公差。"),
            ("P7–9　方法","定版本、找段落、筛证据。","拿到回答后，回原页核对。"),
            ("P10–13　结果","20 题选参数，80 题测试。","400 条首次记录，重试另计。"),
            ("P14–17　进展","演示版改进与原实验分开。","第 17 页停，等评委提问。")]):
        x=38+j*194
        block(p,x,97,183,93)
        label(p,x+10,121,h,15,TEAL,True)
        label(p,x+10,148,b,11.2)
        label(p,x+10,172,c,11.2)
    label(p,39,222,"从 041 讲起",17,BLUE,True)
    label(p,172,222,"TB/T 2074-2020，PDF 第 10 页，5.6.2。11 月混合组找到精度要求，Dense 答成装配公差。",12.4)
    label(p,39,255,"先说范围",14,TEAL,True)
    label(p,172,255,"64 道可答题里，52 道写明标准和年份，12 道沿用上文。每题只搜一份文件，依据集中在五份 PDF。",11.9)
    for j,(h,b,c) in enumerate([
            ("RQ1　找对段落","前五命中数依次为 BM25 62、Dense 49、Hybrid 61。整题答对数分别为 59、45、57。","混合比 Dense 多命中 12 题，比 BM25 少 1 题。当前结果支持保留关键词基线。"),
            ("RQ2　用对版本","两组错版均为 0/68，含 64 次有版、4 次缺版。冻结库中，同一标准没有两个年份竞争。","另取两个系列各两版的条款，正文含编号和年份。首位检索命中从 13/16 到 16/16，仅测定位。"),
            ("RQ3　筛掉什么","可答题两组均留 320 段。不可答题开门控留 28/50，关闭留 50/50，合计分别为 348、370。","两组无支持回答均为 1/80，合理拒答 14/16，误拒答 0/64。006、069 的候选排序有差异。")]):
        y=294+j*59
        label(p,39,y,h,13,TEAL,True);label(p,172,y,b,12.1);label(p,172,y+21,c,11.9,MUTED)
    p.draw_line((39,453),(802,453),color=LIGHT,width=1.4)
    label(p,39,479,"12 月模型复查",13,TEAL,True)
    label(p,172,479,"同样 70 份输入。64 道可答题的引文重合为 Flash 50、Pro 56。它衡量文字重合，不能当作正确率。",11.8)
    label(p,39,512,"评分与下一步",13,TEAL,True)
    label(p,172,512,"同一 AI 助手参与命题和评分。400 条首次记录去重为 296 条，隐藏组名后评分。20 题待独立人工复核。",11.7)
    label(p,39,559,"只用于学习和查阅标准。涉及工程审批和运营决策时，请回到适用的正式文件与专业审核。",11,BLUE,True)
    label(p,755,559,"1 / 2",11,MUTED)

    p=new_page(doc)
    label(p,38,44,"提问时再翻  /  P18–22 与离线演示",23,BLUE,True)
    label(p,39,74,"P18 目标完成度      P19 参数与消融      P20 引文漏项      P21 评分和来源      P22 命中与答对",13,TEAL,True)
    label(p,39,104,"P22　混合组 61 次命中里有 56 次完整答对。008 用替代证据答对，所以完整答对共 57 道。",12.6)
    label(p,39,128,"P13　050 混了两种装置。12 月 15 日的六项合成检查中，原句通过，改数值、换单位被拦，换对象、漏条件、改边界仍通过。",11.4)
    label(p,39,156,"45 秒回放先讲 003、再讲 041。另两项可关掉生成，用本地 BM25。换电脑时优先播 46 秒短片。",12.2,BLUE,True)
    rows=[
        ("003　出处可核对","回放归档 Pro 请求。","紧固力矩试验，来源 1，第 6 页。","accepted-result.png"),
        ("041　量值暂缓展示","回放归档 Pro 请求，放大第 10 页。","文字层将正负号读成了汉字“士”。","held-result.png"),
        ("缺版本　实时本地检索","请求冻结库没有的 2010 版。","说明目前收录年份，不用新版代答。","missing-result.png"),
        ("有歧义　实时本地检索","上文同时提到两本标准。","先问清所指，再继续原问题。","choice-result.png")]
    for i,(h,b,c,path) in enumerate(rows):
        y=170+i*84
        block(p,38,y,767,78)
        label(p,50,y+21,h,13.5,TEAL,True)
        label(p,50,y+43,b,10.7);label(p,50,y+63,c,10.7)
        p.insert_image(pdf.Rect(270,y+5,795,y+73),filename=str(ASSETS/path),keep_proportion=True)
    label(p,39,531,"截图取自 12 月 12 日。12 月 17 日演示版补查全角连字符、首轮仅给年份、追问出现两个年份的处理。",11.3,MUTED)
    label(p,39,559,"主讲停在 P17。短场可走 5 分钟路线，跳过 P6 和 P8。演示可替换 P9，避免重复计时。",11,BLUE,True)
    label(p,755,559,"2 / 2",11,MUTED)
    doc.set_metadata({"title":"中期答辩随身卡","subject":"接触网标准问答，主讲和提问时的证据定位"})
    (OUT/'training').mkdir(parents=True,exist_ok=True)
    doc.subset_fonts()
    map_card_text(doc)
    doc.save(OUT/'training/中期答辩随身卡.pdf',garbage=4,deflate=True)
    doc.close()


if __name__=='__main__':
    main()
