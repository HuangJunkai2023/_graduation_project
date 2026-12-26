"""Assemble a personal review archive from a narrow file list. No submission or signing."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from hashlib import sha256
from io import BytesIO
import json
import posixpath
import re

import pymupdf as fitz
from playwright.sync_api import sync_playwright, expect
from guide import BASE, MID, ROOT, read, receipt, data, GUIDE, table
from verify_guide import exercise, digest

DEST=BASE/'OCS_个人审阅包_20261226_双语讲稿版.zip'
WORK=ROOT/'project/qa_system/runtime/iteration-20261226'
CORE='OCS_QA_source.zip'
MIDNAME='交大中期'
ENTRY="打开项目手册.html"
ALL_LINKS=re.compile(r'\[([^\]\n]+)\]\(([^)\n]+)\)')
INTRO="""接触网问答系统 · 个人审阅包　2026-12-26

先解压整个压缩包。用 Edge 或 Chrome 打开“打开项目手册.html”，点“文件与复核”即可选材料。
请保留原目录，浏览器若不能直接预览 Markdown，用记事本或编辑器打开。PPT 和 Word 请用 Office。

一、交大中期。交大中期文件夹自带练习室，8 页主讲和 5 页隐藏备答。第 8 页计时结束后可以查看逐页用时。点“两位评委追问”可练习十道题。报告按个人真实登记核实、签字，现场携带两份。中期检查表另行办理。
二、利兹审阅。report 放论文及合并审阅稿，viva 放演示和双语讲稿，video 放无声录屏、字幕和本机录音页。portfolio 放清单和两页工作表。文件尚不能直接交学校。
三、程序复现。OCS_QA_source.zip 内的 START_HERE.md 说明如何运行无外部请求的虚构样例。受控研究复算、本人打分、录音合成和提交预检须回原项目电脑。离线包内的本机网页链接仅在已启动对应服务的电脑有效。
四、研究口径。初评由同一助手制题和评分，实际学生复核、本人反思、真实认可、录音、签字、校内访问与提交仍需核实。请保留初评和补充实验的边界。
五、文件完整性。SHA256SUMS.txt 逐项列出本包文件的校验值。文件夹 checks 保留生成和验证时在原仓库记录的凭据。为保证离线阅读，部分 Markdown 和手册链接已改为包内路径，仓库中对应的文件指纹可能不同。

含学生信息和局部示例，仅限个人和获授权的校内审阅。请勿整包公开或作为正式交件。未随包提供原标准库、密钥、模型原始应答、私人复核记录或签名。
"""


def clean_name(name):
    path=PurePosixPath(name)
    assert name and not name.startswith(('/', '\\')) and not path.is_absolute()
    assert name==str(path) and not any(x in name for x in ('\\',':','\x00'))
    assert not any(p.lower() in ('','..','.git','.env','runtime','__pycache__','.venv-win') for p in path.parts)
    assert path.suffix.lower() not in ('.sqlite3','.sqlite','.db','.jsonl','.pem','.key','.exe','.dll','.webm')
    return path


def inventory():
    paths={}
    def keep(p,dest=None):
        assert p.is_file() and not p.is_symlink()
        name=dest or p.relative_to(BASE).as_posix()
        clean_name(name)
        assert name not in paths
        paths[name]=p
    for name in ('README.md','大白话讲清项目.md','本人原文复核.md','成本与权限.md','PROTOCOL.md',ENTRY,
                 'portfolio/README.md','portfolio/Review_Document_Working_Template.docx',
                 'portfolio/Review_Document_Working_Template.pdf','repro/REPRODUCE.md'):
        keep(BASE/name)
    for name in ('OCS_Final_Report_EN.docx','OCS_Final_Report_EN.md','OCS_Final_Report_EN.pdf',
                 'OCS_Submission_Review_Draft.docx','OCS_Submission_Review_Draft.pdf',
                 'previews/report-overview.png','previews/assembly-overview.png'):
        keep(BASE/'report'/name)
    for name in ('OCS_Viva_EN.pptx','OCS_Viva_EN.pdf','OCS_Viva_QA_CN_EN.pdf','OCS_Viva_QA_CN_EN.md',
                 'OCS_Viva_CN_EN_Script.md','OCS_Viva_CN_EN_Script.pdf',
                 'Week18_Symposium_Rehearsal.pdf','Week18_Symposium_Rehearsal.md'):
        keep(BASE/'viva'/name)
    for name in ('OCS_Demo_CN.srt','OCS_Demo_EN.srt','OCS_Demo_CN_EN_Script.md',
                 'OCS_Demo_EN_Visual_Draft.mp4','README.md','录音与跟读.html','scenes-1.jpg','scenes-2.jpg'):
        keep(BASE/'video'/name)
    for stem in ('source-path','query-conditions','paired-recall'):
        for suffix in ('pdf','svg','png'):
            keep(BASE/'figures'/f'{stem}.{suffix}')
    for stem in ('display-population','editions','evidence','failed-first-attempts','intervals','latency',
                 'pooled-and-category','provisional-errors','rankings'):
        keep(BASE/'tables'/(stem+'.csv'))
    for name in ('analysis','browser','display-core-v2','display-final','replay-population','paper','viva',
                 'video','video-build','player','restoration','software','guide','comparison','clean-install','supplement-results','supplement-plan'):
        keep(BASE/'checks'/f'{name}.json')
    keep(MID/CORE,CORE)
    midzip=MID/'OCS_中期答辩离线包.zip'
    assert digest(midzip)==receipt("kit",MID/'validation')["sha256"]
    with ZipFile(midzip) as z:
        kit=receipt("kit",MID/'validation')
        assert len(z.namelist())==kit['files']==42 and not z.testzip()
        assert kit['panel_questions']==10 and 'training/模拟评委审查与答辩.pdf' in z.namelist()
        for name in z.namelist():
            clean_name(name)
            src=MID/name
            assert z.read(name)==src.read_bytes() or (
                src.suffix in ('.md','.html') and z.read(name).decode('utf8').splitlines()==read(src).splitlines()
            ),name
            assert src.suffix in ('.md','.html','.pptx','.docx','.pdf','.png','.mp4')
            keep(src,MIDNAME+'/'+name)
    assert len(set(n.casefold() for n in paths))==len(paths)
    return paths


def bytes_for(p,name,paths):
    if p.suffix=='.html' and name==ENTRY:
        html=read(p).replace('../midterm-2027-01-04/'+CORE,CORE).replace('../midterm-2027-01-04/',MIDNAME+'/')
        return html.encode('utf8')
    if p.suffix!='.md':
        return p.read_bytes()
    inverse={src.resolve():key for key,src in paths.items()}
    def rewrite(match):
        title,href=match.groups()
        if href.startswith(('https://','http://','#')):
            return match[0]
        path=(p.parent/unquote(href.split('#',1)[0])).resolve()
        if path in inverse:
            dest=posixpath.relpath(inverse[path],start=str(PurePosixPath(name).parent))
            return f"[{title}]({dest})"
        if path.is_file() and path.is_relative_to(ROOT):
            return title+'（见原仓库）'
        raise ValueError((name,href))
    text=ALL_LINKS.sub(rewrite,read(p))
    return text.encode('utf8')


def ensure_no_secret(payload,keys):
    if any(token in payload for token in keys):
        raise RuntimeError("A credential appeared in a review file. Nothing released.")


def scan(name,payload,keys,depth=0):
    path=clean_name(name)
    ensure_no_secret(payload,keys)
    if path.suffix.lower() in ('.pptx','.docx','.xlsx','.zip'):
        assert depth<4
        with ZipFile(BytesIO(payload)) as z:
            assert z.testzip() is None
            for child in z.namelist():
                if child.endswith('/'):
                    continue
                assert not child.lower().endswith('vbaproject.bin')
                scan(child,z.read(child),keys,depth+1)
    elif path.suffix.lower()=='.pdf':
        with fitz.open(stream=payload,filetype="pdf") as pdf:
            assert len(pdf)>0 and not pdf.needs_pass
            if pdf.embfile_count():
                # Word also embeds a 197-byte accessible MathML copy of (1−w)B+wD.
                assert name in ("report/OCS_Final_Report_EN.pdf","report/OCS_Submission_Review_Draft.pdf")
                assert pdf.embfile_names()==["equation-1.xml"]
                math=pdf.embfile_get(0)
                assert sha256(math).hexdigest()=="b3b8bc75f97adc00084b693ce58146e31db3406b6387fa9fe9ad2ebd51d655f0"
                ensure_no_secret(math,keys)
            for page in pdf:
                ensure_no_secret(page.get_text().encode(),keys)


def keys_from_private():
    # Match existing provider secrets in memory. Never include their values or hashes in the receipt.
    private=ROOT/'project/qa_system/.env'
    keys=[]
    if private.exists():
        for line in read(private).splitlines():
            k,_,v=line.partition('=')
            v=v.strip().strip('"').strip("'")
            if k.strip().endswith('_API_KEY') and len(v)>7:
                keys.extend([v.encode(),v.encode('utf-16le')])
    return keys


def record(z,name,value):
    info=ZipInfo(name,(2026,12,26,0,0,0))
    info.external_attr=0o600 << 16
    z.writestr(info,value,compress_type=ZIP_DEFLATED,compresslevel=6)


def verify_originals():
    data()
    preliminary=receipt('restoration')
    assert preliminary['primary']['attempts']==400 and preliminary['primary']['exact_summary_match']
    assert preliminary['primary']['grades']==296 and preliminary['primary']['verified_sources']==25
    assert preliminary['supplement']['verified_requests']==64 and preliminary['supplement']['rankings']==144
    assert preliminary['supplement']['gate_decisions']==16
    assert receipt('replay-population')['displayed']==312
    assert len(table('display-population'))==400
    assert len(table('failed-first-attempts'))==9
    assert len(table('evidence'))==8
    assert receipt('guide')['guide']==digest(GUIDE)
    for stem,doc in receipt('guide')['pdfs'].items():
        assert digest(BASE/'viva'/(stem+'.pdf'))==doc['sha256']
    p=receipt('paper')
    assert p['content_match_excluding_running_headers']
    for doc,stem,pages in [('report','OCS_Final_Report_EN',5),('assembly','OCS_Submission_Review_Draft',8)]:
        configured=p['documents'][doc]
        assert configured['pages']==pages and configured['lo_labels']==list(range(1,17))
        assert configured['docx_sha256']==digest(BASE/'report'/(stem+'.docx'))
        assert configured['sha256']==digest(BASE/'report'/(stem+'.pdf'))
        assert configured['editable_equations']==1
    talk=receipt('viva')
    assert talk['pptx_sha256']==digest(BASE/'viva/OCS_Viva_EN.pptx')
    assert talk['pdf_sha256']==digest(BASE/'viva/OCS_Viva_EN.pdf')==receipt('video-build')['viva_pdf_sha256']
    assert digest(BASE/'video/OCS_Demo_EN_Visual_Draft.mp4')==receipt('player')['video']==receipt('video')['mp4_sha256']
    assert receipt('player')['player']==digest(BASE/'video/录音与跟读.html')
    assert receipt('player')['rate']==1 and not receipt('player')['error']
    assert digest(MID/CORE)==receipt('software')['isolated_source_zip']['sha256']
    fresh=receipt('clean-install')
    assert digest(MID/CORE)==fresh['archive']
    assert fresh['tests']==receipt('software')['current']['passed']==249
    assert fresh['installed_pins_verified'] and fresh['pip_check'] and fresh['chrome_empty_application']
    assert not any(fresh[k] for k in ('failures','errors','skipped','provider_calls'))
    same=receipt('comparison')
    assert (same['records'],same['slots'],same['claims'])==(296,400,534)
    assert same['score_changes']==same['student_records_written']==0 and same['unchanged_metric_pairs']==30
    for ext in ['.pptx','.pdf']:
        assert digest(MID/'show'/('OCS_Midterm_5min_EN'+ext))==digest(ROOT/'docs'/('OCS_Midterm_Defense_EN'+ext))
    assert receipt('delivery',MID/'validation')['matched_metric_cells']==35
    return preliminary['primary']['freeze']


def verify_links(root):
    links=0
    pages=0
    for path in root.rglob('*'):
        if path.suffix=='.md':
            values=[t[1] for t in ALL_LINKS.findall(read(path))]
        elif path.suffix=='.html':
            values=re.findall(r'(?:href|src)="([^"]+)"',read(path))
            values=[v for v in values if not any(s in v for s in ('{','+','data:'))]
        elif path.suffix=='.pdf':
            with fitz.open(path) as pdf:
                pages+=len(pdf)
            continue
        else:
            continue
        for href in values:
            if href.startswith(('#','http://','https://')):
                continue
            target=(path.parent/unquote(href.split('#')[0])).resolve()
            assert target.is_relative_to(root) and target.is_file(),(path,href)
            links+=1
    return links,pages


def rehearsal(root):
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking'])
        guide_links=exercise(browser,root/ENTRY,data(),False)
        page=browser.new_page(offline=True,viewport={'width':1366,'height':800})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda req:errors.append('external') if req.url.startswith(('http:','https:')) else None)
        page.set_default_timeout(12000)
        page.goto((root/MIDNAME/'打开练习室.html').as_uri())
        for i in range(13):
            page.select_option('#goto',str(i))
            page.wait_for_function("()=>document.querySelector('img').complete && document.querySelector('img').naturalWidth>0")
            assert ' '.join(page.inner_text('#en').split())==read(MID/'source/talk.txt').splitlines()[i].split('|')[2]
            if i==8:assert '249 automated tests and 21 browser checks' in page.inner_text('#en')
        page.select_option('#goto','7')
        expect(page.locator('#counter')).to_have_text('8 / 8')
        page.click('#modeQuiz')
        expect(page.locator('#question')).to_be_visible()
        page.click('#modePanel')
        for i,label in [(4,'评委甲'),(5,'评委乙')]:
            page.select_option('#group',index=i)
            assert label in page.inner_text('#index')
            page.locator('#evidence button').first.click()
            page.wait_for_function("()=>document.getElementById('ref').complete && document.getElementById('ref').naturalWidth>0")
        page.goto((root/'video/录音与跟读.html').as_uri())
        movie=page.locator("video")
        expect(movie).to_have_js_property('duration',267,timeout=15000)
        for moment in [0,90,152,196,265]:
            movie.evaluate('(m,t)=>{m.currentTime=t}',moment)
            expect(movie).to_have_js_property('currentTime',moment)
            assert movie.evaluate("el=>!el.error")
        browser.close()
    assert not errors,errors
    return dict(handbook_links=guide_links,midterm=13,faculty_practice_groups=2,video_seconds=267,external_requests=0,errors=[])


def main(check_only=False):
    freeze=verify_originals()
    paths=inventory()
    secrets=keys_from_private()
    print('Allowed file count',len(paths),flush=True)
    with TemporaryDirectory(dir=WORK,prefix='handover-') as tmp:
        area=Path(tmp).resolve()
        out=area/'review.zip'
        root=area/'unpacked'
        recorded={}
        def store(z,name,raw):
            assert name not in recorded
            scan(name,raw,secrets)
            recorded[name]=sha256(raw).hexdigest()
            record(z,name,raw)
        with ZipFile(out,'w') as archive:
            store(archive,'00_请先阅读.txt',b'\xef\xbb\xbf'+INTRO.encode('utf8'))
            for name,p in sorted(paths.items()):
                store(archive,name,bytes_for(p,name,paths))
            record(archive,'SHA256SUMS.txt',''.join(h+'  '+n+'\n' for n,h in recorded.items()).encode('utf8'))
        print('Verifying contents',len(recorded)+1,flush=True)
        with ZipFile(out) as archive:
            assert not archive.testzip()
            assert len(archive.namelist())==len(recorded)+1
            assert all(clean_name(name) for name in archive.namelist())
            archive.extractall(root)
        for name,h in recorded.items():
            assert digest(root/name)==h
        links,pages=verify_links(root)
        proof=rehearsal(root)
        meta=dict(package=DEST.name,sha256=digest(out),bytes=out.stat().st_size,files=len(recorded)+1,
                 hash_readback=len(recorded),review_only=True,archive_contents_sha256=digest(root/'SHA256SUMS.txt'),
                 no_plain_provider_keys_detected=bool(secrets),no_database_or_private_review_files=True,
                 pdf_pages=pages,local_links_verified=links,offline_chrome=proof,freeze=freeze,
                 includes=['question-answering source package','private rehearsal documents',
                           'provisional experiment tables','silent subtitled demo','unsigned review drafts'])
        if check_only:
            print(meta)
            return
        if DEST.exists() and digest(DEST)!=meta["sha256"]:
            raise FileExistsError("Preserve the earlier personal package before generating a new version.")
        if not DEST.exists():
            out.rename(DEST)
        assert digest(DEST)==meta["sha256"]
    (BASE/'checks/handover.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',
                                              encoding='utf8',newline='\n')
    print(meta)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",help="Verify a temporary archive without publishing it.")
    main(parser.parse_args().check)
