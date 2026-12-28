"""Build the local visual edition. The locked source and its archive stay untouched."""
import shutil, subprocess, sys, json, tempfile
from copy import deepcopy
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
from lxml import etree as ET
from facts import OUT, R, SRC, ROOT, read, write, audit, digest
from narration import narratives, old
from produce import NAME,NS
from win32com.client import Dispatch
V=OUT/'visual'
B=R/'iteration-20261226/panel/progress'
RT=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies'
V.mkdir(exist_ok=True)
B.mkdir(exist_ok=True,parents=True)
def diagram():
    entry=B/'visual_method.mjs'
    shutil.copy2(SRC/entry.name,entry)
    if not (B/'node_modules').exists():
        subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{B/'node_modules'}' -Target '{RT/'node/node_modules'}'"],check=True)
    node=RT/'node/bin/node.exe'
    subprocess.run([node,'--check',entry],check=True)
    subprocess.run([node,entry,OUT/(NAME+'_EN.pptx'),B/'jieba.pptx'],check=True)

def contents():
    short,long=narratives()
    a,b=short[3],long[3]
    a['source']=b['source']='OCS QA preprocessing.py, retrieval.py and pipeline.py. Illustrative query, real Jieba tokens. TB/T 2074-2020, clause 3.4, PDF p. 6. Vector directions are schematic.'
    a['cue']='1:10–2:05　先顺着上方箭头读三个词，再指两处绿色的“螺栓”。右边箭头是示意。最后沿下方流程引出下一页。'
    a['pairs']=[
        ('How does the system find a useful passage? Suppose I ask, “How do I tighten the bolt?”','系统怎么找到有用的原文？假设我问，“螺栓怎么拧紧？”'),
        ('After checking the edition, I use Jieba to split the Chinese question into three words. Look at the green word, “bolt”. BM25 finds it in the question and the clause.','核对版本后，程序用结巴把这句话分成“螺栓、怎么、拧紧”。看绿色的“螺栓”，BM25 在问题和条款里都找到了这个词。'),
        ('The clause says “apply torque” where I said “tighten”. Dense search uses BGE-M3 to turn both texts into vectors. Similar directions suggest similar meanings.','我说的是“拧紧”，条款写的是“施加紧固力矩”。Dense 用 BGE-M3 把问题和段落变成向量，方向越接近，意思可能越相近。'),
        ('Hybrid averages the two scaled scores. The Evidence Gate screens the top five passages. DeepSeek only answers if at least one passes. Let’s check the citation.','Hybrid 将两种分数归一化后取平均。证据门控再筛前五段，至少一段通过才请 DeepSeek 回答。下面我们去核对引用。')]
    b['cue']='从左上向右看分词，指左侧共有词，再指右侧两根向量箭头。问题为口语化示例，下一页才是 Q003 实际回放。'
    b['pairs']=[
       ('We have a library of passages. How do we pick one? Imagine we have already selected the 2020 edition. I ask a short question in Chinese. How do I tighten the bolt?','有了这些段落，程序怎么找？假设已经选中了二〇二〇版，我用口语问一句，“螺栓怎么拧紧？”'),
       ('Chinese writing has no spaces between words. Jieba finds the boundaries. It keeps the two characters for “bolt” together and gives us three words in all.','中文词与词之间没有空格，结巴负责找分界。“螺”和“栓”合成一个词，整句切成“螺栓、怎么、拧紧”。'),
       ('BM25 scores words that also appear in the passage. The green word occurs in both texts. A match usually counts more if the word occurs in fewer passages.','BM25 给两边都出现的词打分。绿色的“螺栓”在问题和条款里都有。通常一个词出现在越少的段落里，匹配时分量就越重。'),
       ('What if the words differ? I say “tighten” and the clause says “apply torque”. BGE-M3 represents each full text as a vector. Dense search compares the directions using cosine similarity.','那用词不一样怎么办？我问“拧紧”，原文写“施加紧固力矩”。BGE-M3 将完整问题和段落分别转成向量，Dense 通过余弦相似度比较方向。'),
       ('The arrows illustrate the idea. For Hybrid search I scale both sets of scores from zero to one, average them for each passage and rank the passages.','箭头只是示意。做混合检索时，我把两组分数各自缩放到零到一，再按每段的平均分从高到低排序。'),
       ('The gate screens the top five. It ignores “how” when checking word coverage. BM25 kept that word earlier. If no passage passes, we stop. Otherwise DeepSeek can draft an answer with citations. Here is the actual test question.','门控检查前五段。计算词项覆盖率时会忽略“怎么”，前面的 BM25 分词仍保留它。没有段落通过就停下来。通过后，DeepSeek 才能依据原文起草带引用的回答。下面看真实测试题。')]
    return short,long
def build():
    audit()
    qa=ROOT/'project/qa_system'
    subprocess.run([qa/'.venv-win/Scripts/python.exe','-B','-X','utf8','-c',"from ocs_qa.preprocessing import tokens, content_terms; q='螺栓怎么拧紧？';assert tokens(q)==['螺栓','怎么','拧紧'] and content_terms(q)=={'螺栓','拧紧'}"],cwd=qa,check=True)
    with ZipFile(B/'jieba.pptx') as z:
        shapes=list(ET.fromstring(z.read('ppt/slides/slide4.xml')).find('.//{*}spTree'))[3:]
    for shape in shapes:
        for run in shape.findall('.//{*}rPr'):
            if any('\u4e00'<=c<='\u9fff' for c in ''.join(run.getparent().itertext())):
                for attr in ['latin','ea']:
                    ft=run.find('{*}'+attr)
                    if ft is None:ft=ET.SubElement(run,'{'+NS['a']+'}'+attr)
                    ft.set('typeface','Microsoft YaHei')
    for variant,rows in zip(['EN','Explained'],contents()):
        f=NAME+'_'+variant+'.pptx'
        key='ppt/slides/slide4.xml'
        nk='ppt/notesSlides/notesSlide4.xml'
        assert digest(OUT/f)==json.loads(read(OUT/'presentation_checks.json'))[variant]['sha256']
        with ZipFile(OUT/f) as z,ZipFile(V/f,'w',ZIP_DEFLATED) as target:
            slide=ET.fromstring(z.read(key))
            tree=slide.find('.//{*}spTree')
            for obj in list(tree)[3:]:tree.remove(obj)
            tree.extend(deepcopy(shapes))
            n=ET.fromstring(old.addnotes(z.read(nk),rows[3]))
            tx=n.xpath('//p:sp[.//p:ph[@type="body"]]/p:txBody',namespaces=NS)[0]
            tx.xpath('./a:p/a:r/a:t',namespaces=NS)[1].text='Slide 04    '+('55 seconds' if variant=='EN' else 'Extended talk')
            if variant=='EN':
                for run in tx.xpath('./a:p/a:r/a:rPr',namespaces=NS):
                    if int(run.get('sz'))>=850:run.set('sz','1300')
            for k in z.namelist():
                part={key:slide,nk:n}.get(k)
                target.writestr(k,z.read(k) if part is None else ET.tostring(part,encoding='UTF-8',xml_declaration=True,standalone=True))
        with ZipFile(OUT/f) as src,ZipFile(V/f) as dst:
            assert {k for k in src.namelist() if src.read(k)!=dst.read(k)}=={key,nk}
def preview():
    app=Dispatch('PowerPoint.Application')
    doc=app.Presentations.Open(str(V/(NAME+'_EN.pptx')),True,True,False)
    try:
        doc.Slides(4).Export(str(B/'view4.png'),'PNG',1440,810)
        for shape in doc.Slides(4).Shapes:
            if shape.HasTextFrame and shape.TextFrame.HasText:
                tr=shape.TextFrame.TextRange
                if tr.BoundHeight>shape.Height+2 or tr.BoundWidth>shape.Width+2:print(shape.Name,tr.Text, tr.BoundWidth,shape.Width)
    finally:doc.Close()
if __name__=='__main__':
    if 'draw' in sys.argv:diagram()
    build()
    preview()
