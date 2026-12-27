"""Practice handouts, offline extract and speech timing. All media stay local."""
from produce import *
from playwright.sync_api import sync_playwright
import html, pymupdf as fitz
import subprocess,imageio_ffmpeg,cv2
from tempfile import TemporaryDirectory
import wave, tempfile
from PIL import Image
from win32com.client import Dispatch
def timing():
    voice=Dispatch('SAPI.SpVoice')
    voice.Voice=next(v for v in voice.GetVoices() if 'Zira' in v.GetDescription())
    voice.Rate=-2
    times=[]
    with TemporaryDirectory() as d:
        for i,row in enumerate(talk()):
            st=Dispatch('SAPI.SpFileStream')
            path=str(Path(d)/f't{i}.wav')
            st.Open(path,3)
            voice.AudioOutputStream=st
            voice.Speak(' '.join(a for a,z in row['pairs']).replace('3,341','three thousand three hundred and forty one').replace('296','two hundred and ninety six').replace('BGE-M3','B G E M three').replace('BM25','B M twenty five'),0)
            st.Close()
            with wave.open(path,'rb') as wav:times.append(round(wav.getnframes()/wav.getframerate(),2))
    assert sum(times)<285
    return dict(voice='SAPI Zira -2, synthetic, not student rehearsal',seconds=times,total=round(sum(times),2),target=[r['sec'] for r in talk()])

def illustrate():
    script=OUT/(NAME+'_EN_Script.pdf')
    with fitz.open(script) as doc,fitz.open(OUT/(NAME+'_EN.pdf')) as deck:
        for page in doc:
            if page.get_images():continue
            for r in page.search_for("逐页详讲稿"):
                page.add_redact_annot(fitz.Rect(35,r.y0-1,205,r.y1+1),fill=(1,1,1))
                page.apply_redactions()
                page.insert_text((43,r.y1-2),"Junkai Huang    /    Midterm presentation",fontname="helv",fontsize=9,color=(.3,.4,.46))
        for j in range(8):
            p=doc[j]
            assert f'PPT {j+1}' in p.get_text()
            if p.get_images():continue
            top=max(b[3] for b in p.get_text('blocks') if b[1]<p.rect.height-45)+16
            width=min(504,(p.rect.height-60-top)*16/9)
            assert width>360,(j,width)
            x=(p.rect.width-width)/2
            box=fitz.Rect(x,top,x+width,top+width*9/16)
            p.insert_image(box,filename=str(OUT/'previews'/f'{j+1:02}.png'))
            p.draw_rect(box,color=(.77,.84,.9),width=.6)
        payload=doc.tobytes(garbage=4,deflate=True)
    script.write_bytes(payload)

def questions():
    # References always use the projection page number, not the printed script page.
    groups=['2、5、7','4、9','5、16','4、11','7、11','5、6、14','7、12','12、15','15','13','14','6、14','17','8','8、17','11','14','4、9','9','9','16','16','15','14','12、15','11、15','3、10','3、10','9、12','6、17']
    source=read(O/'source/qa.txt').splitlines()
    assert len(source)==len(groups)==30
    entries=[]
    for i,(g,line) in enumerate(zip(groups,source),1):
        _,q,a,c,f,d=line.split('|')
        if i==12:
            f="第 6 页的警告和主实验是同一次运行吗？"
            d="右图是十二月的 Flash 回放。对十一月保存的回答做后续检查时，也触发了符号警告。"
        if i==29:
            q="252 项测试和 400 次首次运行有什么差别？"
            c="Flash 软件包在全新环境通过了 252 项程序测试。400 次首次运行来自十一月的 80 道题和 5 种设置。前者检查代码行为，后者检验问答表现。"
            f="重新安装时需要额外调用模型吗？"
            d="本次隔离安装和测试没有调用外部服务。实际在线生成仍需要服务凭据。"
        if i==21:
            q="十二月的 52/64 和十一月的 57/64 为什么不同？"
            a="两轮使用了不同的展示检查，模型的生成也可能变化。"
            c="十一月是冻结的主实验，十二月是单独的 Flash 补充比较。后者有 55 份答案实际展示，52 份答全，48 份同时满足引文逐项支持。不能把差距全部归因于某项代码改动。"
            f="为什么不拿新的结果替换旧结果？"
            d="看过测试错误再改程序，会让这批题影响设计。两轮记录要分开报告。"
        if i==22:
            q="没有提供资料时，Flash 为什么只答全了 6 道？"
            a="直接问模型时，它没有本地标准可读，也可以拒答。"
            c="十二月的比较固定了 64 道可答题和 Flash。直接问模型有 6 道答全，完整系统初评有 52 道。两组提示词、证据和后续检查也有差异，因此只能比较两套整体做法。"
            f="换一批问题还有这个现象吗？"
            d="同一资料库另选的 32 道题中，初评分别答全 3 道和 28 道。换一个领域仍需重新验证。"
        entries.append((g,q,a,c,f,d))
    entries.extend([
     ('3、10','为什么本地有一千多份资料，系统只查 25 份？','1,051 是筛查过的文件数，25 是实验选定的标准数。','按主题和编号初筛出 138 条候选，排除提取质量不足、重复或版本信息有问题的材料等，得到 27 份合格候选，选 25 份用于实验，另留两份备用。','系统最多能查 25 份吗？','可以继续导入获准的 PDF 和 DOCX。新增向量需要重新索引相应内容，原实验冻结库保持不变。'),
     ('3、10','15 个文件怎么变成 25 份标准？','14 个单独文件加上一本合订本中的 11 份独立编号标准。','合订本里各分部分标准有自己的编号和封面。保留原页范围和偏移，方便回到原文件。','随便拆一个章节能算一份吗？','不能。这里按独立的标准标识统计，没有按章节凑数。'),
     ('6、17','符号检查已经解决了读错正负号的问题吗？','它能提醒读者原文与回答可能不一致，还不能自动恢复所有符号。','抽取文本本身读错时，正确答案也可能被拦住。对 64 条曾经展示的回复做后续检查，12 条触发提示，其中 9 条原本初评正确。','接下来怎么改？','先对照原页区分抽取错误和回答错误，再把典型例子做成回归测试，避免简单地放宽所有检查。'),
     ('2、8、17','开题计划要求人工核题，为什么还显示待复核？','题集和实验已经固定运行，但本人逐题核对这一步没有完成。','原计划的人工核题与现状存在差异。初评由同一个 AI 助手参与出题和评分，隐藏组名也不能排除偏差。我会保留旧记录，重新核实每条证据并报告变化。','如果发现原题有问题怎么办？','保留原题、原因和影响范围。修订另建版本，必要时另跑受影响的实验，避免覆盖历史结果。'),
     ('4、6、14','证据门控和量值检查有什么区别？','一个在模型回答之前筛材料，另一个在回答之后核对数字、单位和符号。','如果五个候选都过不了相关性筛选，就不生成。假如材料够相关，但回答中的符号与引文不一致，后置检查会提示核对原件。','通过两道检查就一定对吗？','仍可能把另一种设备的条件拿过来，最终要读原件核对适用对象。'),
     ('8、17','如果本人复核后结果下降怎么办？','按复核后的真实结果说明差异，保留初评分。','我会记录哪一条评分改变了、依据是哪一页、哪些指标和结论受到影响。对同题相同输出共用的评分，还要按对应的全部首次运行重新汇总。','本人独自复核有什么限制？','我已经见过结果，属于事后自查。没有第二位独立评分者，不能给出评审者间一致性。')])
    assert len(entries)==len({q for _,q,*v in entries})==36
    return entries

def qa():
    items=questions()
    md=['# 交大中期答辩 · 中文问答 36 题','先用第一句回答。需要时再举例，按标注的 PPT 页码在投影 PDF 中查图。数字来自冻结主实验或明确标注的补充比较，回答评分均待本人核查。']
    pages=[]
    for start in range(0,len(items),3):
        cards=[]
        for idx,(g,q,a,c,f,d) in enumerate(items[start:start+3],1+start):
            md.extend([f'## {idx:02}　{q}（PPT {g}）',a,c,'**追问**　'+f,d])
            cards.append(f'<article><b>{idx:02}　PPT {g}</b><h2>{q}</h2><p class="first">{a}</p><p>{c}</p><p><strong>追问　{f}</strong>　{d}</p></article>')
        pages.append(f'<section><header><b>交大中期答辩　 /　 中文问答</b><span>主实验与补充比较分开报告　 ·　 评分待复核</span></header><main>{"".join(cards)}</main><footer><span>黄俊凯　 /　 按 PPT 页码在投影 PDF 中查图</span><b>{start//3+1:02} / 12</b></footer></section>')
    dest=OUT/'OCS_Midterm_QA_CN.pdf'
    write(dest.with_suffix('.md'),'\n\n'.join(md)+'\n')
    css=old.STYLE+'article{padding:14px 0 10px;min-height:303px}article:first-child{padding-top:14px}h2{margin:5px 0;font-size:20px;color:#174c83}p{font-size:15.5px;line-height:1.55;margin:6px 0}.first{font-weight:bold}strong{color:#8d370e}article b{font-size:13px}'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        pg=browser.new_page(offline=True)
        pg.set_content('<meta charset="utf-8"><style>'+css+'</style>'+''.join(pages))
        gaps=pg.evaluate("()=>Array.from(document.querySelectorAll('section'),s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('main').getBoundingClientRect().bottom)")
        print('QA gaps',gaps)
        assert min(gaps)>8
        pg.pdf(path=str(dest),prefer_css_page_size=True,print_background=True,outline=True)
        browser.close()
    with fitz.open(dest) as doc:
        assert len(doc)==12
        clean=lambda x:re.sub(r'\s+','',x)
        for i,record in enumerate(items):
            t=clean(doc[i//3].get_text())
            assert all(clean(v) in t for v in record),(i,record[1])

def video():
    from facts import E as expansion
    source=expansion/'demo/OCS_Flash_Demo_EN_Visual_Draft.mp4'
    dest=OUT/'OCS_Offline_Demo.mp4'
    # The 33-second, captioned Flash replay uses Q003 and Q041. No network calls or speech.
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-ss','127','-i',str(source),'-t','33','-an','-c:v','libx264','-threads','3','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-y',str(dest)],check=True)
    cap=cv2.VideoCapture(str(dest))
    frames=0
    try:
        assert cap.get(cv2.CAP_PROP_FPS)==30
        while True:
            ok,im=cap.read()
            if not ok:break
            assert im.shape==(720,1280,3) and im.std()>3
            frames+=1
    finally:cap.release()
    assert frames==990,frames
    return dict(frames=frames,seconds=33,source_start=127,source_end=160,sha256=digest(dest),silent=True)

if __name__=='__main__':
    illustrate()
    qa()
    timing_result=timing()
    print(timing_result,flush=True)
    write(OUT/'practice_checks.json',json.dumps(dict(timing=timing_result,video=video(),questions=36),indent=2)+'\n')
