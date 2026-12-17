"""Revise the local SWJTU deck in place within a new package. Preserve its master and two shows."""
from pathlib import Path
from zipfile import ZipFile
import json, posixpath, re
from lxml import etree as E

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
OLD=OUT.parent/'midterm-v2'
PPT=OUT/'OCS_Midterm_Defense_EN.pptx'
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
def pack(tree):
    return E.tostring(tree,encoding='UTF-8',xml_declaration=True,standalone=True)
def notespath(z,n):
    rel=E.fromstring(z.read('ppt/slides/_rels/slide%d.xml.rels'%n))
    name=next(r.get('Target') for r in rel if r.get('Type').endswith('/notesSlide'))
    return posixpath.normpath(posixpath.join('ppt/slides',name))
def write_notes(node,row):
    parent=node.xpath('//*[local-name()="sp" and .//*[local-name()="ph" and @type="body"]]/*[local-name()="txBody"]')[0]
    for item in parent.findall(A+'p'):parent.remove(item)
    def line(s='',heading=False):
        p=E.SubElement(parent,A+'p')
        if not s:return
        pp=E.SubElement(p,A+'pPr')
        if heading:E.SubElement(pp,A+'buNone')
        else:
            pp.set('marL','228600');pp.set('indent','-190500');E.SubElement(pp,A+'buChar',char='•')
        run=E.SubElement(p,A+'r')
        E.SubElement(run,A+'rPr',lang='zh-CN' if re.search('[一-龥]',s) else 'en-GB',sz='1150',b='1' if heading else '0')
        E.SubElement(run,A+'t').text=s
    line('Notes',True)
    line(row['key']+'　'+row['cue'])
    line(row['zh'])
    line('备问 '+str(row['qa']).zfill(2)+'　'+row['question'])
    if row['page']<=17:
        line('Five-minute route',True)
        line(row['short_zh'] or '五分钟路线直接跳过此页。')
    line('English',True)
    line(row['en'])
    if row['short_en']:line(row['short_en'])
    line();line();line('Sources',True);line(row['source'])
def main():
    rows=read(HERE/'talk.json')
    qs=(OUT/'training/OCS_Midterm_QA_CN_EN.md').read_text('utf8')
    qmap={int(k):q for k,q in re.findall(r'^### (\d+)　(.+?) / ',qs,re.M)}
    edits={
      2:{2:'A question about accuracy',4:'How the system works',6:'What the tests showed',8:'Progress and next steps'},
      3:{2:'A question about accuracy',3:'Two different requirements on the same page'},
      4:{0:'Which requirement does the reader need?',4:'How accurate must the',5:'torque instrument be in',6:'a tightening test?'},
      5:{0:'Two answers cite the same page',14:'The question asks about the instrument, not the assembly.'},
      6:{0:'What do earlier studies tell us?',3:'Railway studies show why the edition matters',4:'A traction power review discusses changing standards [10]. A railway QA study uses UNISIG documents [11].'},
      7:{2:'How the system works',3:'From a question to the original clause'},
      8:{0:'How the system checks an answer',4:'25 documents',5:'PDF and DOCX',10:'Two types of score',16:'Rank passages',17:'Screen the top five',19:'Draft answer',30:'Readers can inspect the original page when the software cannot verify a value.'},
      9:{0:'Why the new check withheld one answer',4:'Definition shown',8:'Symbol unclear'},
      10:{2:'What the tests showed',3:'Three questions and five configurations'},
      11:{0:'What did the five configurations test?',1:'November, Flash. The same AI assistant prepared questions and scored answers. Independent review is pending.',10:'Does Hybrid find more target passages than',11:'BM25 or Dense alone?',14:'Does checking the year reduce wrong-edition answers?',17:'Can the gate reduce unsupported answers without excessive refusal?',19:'80 questions × 5 configurations = 400 first attempts'},
      12:{0:'BM25 found 62 of 64 targets within specified standards',1:'Each question fixed one edition. 52 named it directly and 12 used the conversation. The targets came from five PDFs.',3:'RETRIEVER',4:'TARGET IN THE TOP FIVE',5:'FULLY CORRECT',16:'13 gains and 1 loss on the same 64 questions',19:'0 gains and 1 loss on the same 64 questions'},
      13:{0:'Both checks left the main error counts unchanged',3:'RQ2 / YEAR CHECK, B3 vs A1',6:'The main corpus had just one edition',7:'per standard family.',8:'RQ3 / EVIDENCE GATE, B3 vs A2',11:'Both handled 14 of 16 unanswerable',12:'questions appropriately.',13:'SEPARATE TEST / CLAUSE RETRIEVAL',15:'Eight pairs of clauses across two editions.',16:'The top result must match clause and year.',17:'PASSAGES AFTER SCREENING',19:'The gate removed 22 passages. All five',20:'passages for the error on item 050 passed.'},
      14:{2:'Progress and next steps',3:'What changes when two models read',4:'the same passages?'},
      15:{0:'Pro matched the target text on six more questions',18:'Checking answer completeness requires',19:'a separate assessment.'},
      16:{0:'What works now and what remains to verify?',1:'Case 079. The interface now asks for clarification. Week numbers refer to the proposal schedule.',3:'AFTER A QUESTION ABOUT TWO STANDARDS',4:'“What is the minimum length in that standard?”',8:'W11–16 / System',9:'25 documents',11:'W17–20 / Study',12:'400 first attempts',13:'Run on 12 November.',14:'20 cases await review.',15:'W24 / Delivery',16:'Report and demo',17:'Next test full answers',18:'across editions.'},
      17:{1:'Which object does the clause cover?'},
      18:{26:'All five estimates met their targets. The two switches left wrong-edition and',27:'unsupported-answer rates unchanged.'},
      19:{0:'How the system ranks and filters passages',4:'B and D are the BM25 and cosine scores after min–max scaling within the selected standard.',5:'Item 041 at w = 0.50 gives 0.873 for accuracy and 0.859 for torque tolerance.',7:'Weights 0.25, 0.50 and 0.75 tied on Recall@5 and MRR@5.',8:'The predefined tie rule selected 0.50.',10:'Keep a passage if term coverage ≥ 0.20 or raw cosine ≥ 0.50.',11:'Item 050 passed both stages of checking with the wrong device.'},
      20:{0:'Why did 14 Flash answers lack a target quote?',11:'Checking the saved responses after the spacing fix'},
      21:{0:'Who prepared and checked the evidence?',7:'Codex prepared the questions and scored 296 distinct outputs with the',8:'configuration labels hidden. An independent reader has yet to check them.',10:'The reading guide covers RAG [1], BM25 [2], DPR [3], BGE-M3 [8] and',11:'railway applications [10, 11]. Source [10] covers the abstract only.'},
      22:{0:'Why did five retrieval hits fall short?',5:'Incorrect',12:'56 questions had both a hit',13:'and a complete answer.'}
    }
    edits[5][14]='Only the percentage describes instrument accuracy.'
    edits[19][11]='For item 050 all five passed, yet the answer mixed up two devices.'
    edits[6][3]='Earlier railway studies motivate three checks'
    assert read(OUT/'validation/regression.json')['passed'] >= read(OLD/'validation/portable.json')['tests']
    edits[16][10] = str(read(OUT/'validation/regression.json')['passed'])+' software tests passed.'
    draw={}
    with ZipFile(OLD/'OCS_Midterm_Defense_EN_v2.pptx') as src:
        for i,row in enumerate(rows,1):
            assert i==row['page']
            slide=f'ppt/slides/slide{i}.xml'
            tree=E.fromstring(src.read(slide))
            ts=tree.findall('.//'+A+'t')
            for j,t in edits.get(i,{}).items():
                ts[j].text=t
            if i in edits:draw[slide]=pack(tree)
            row['question']=qmap[row['qa']]
            note=notespath(src,i)
            book=E.fromstring(src.read(note))
            write_notes(book,row)
            draw[note]=pack(book)
        with ZipFile(PPT,'w') as dst:
            for item in src.infolist():dst.writestr(item,draw.get(item.filename,src.read(item.filename)))
    (HERE/'talk.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
