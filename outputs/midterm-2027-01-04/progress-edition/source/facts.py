"""Local evidence and script checks. No API calls or changes to the experiment."""
import csv,json,re,sys
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile

SRC=Path(__file__).resolve().parent
OUT=SRC.parent
O=OUT.parent
ROOT=O.parents[1]
E=ROOT/'outputs/iteration-20261226/expansion'
R=ROOT/'project/qa_system/runtime'
BASE=E/'defense/OCS_Midterm_Flash_EN.pptx'
TEMPLATE=ROOT/'docs/交大ppt模板-1.pptx'
CORPUS=ROOT/'outputs/research/corpus'
sys.path.insert(0,str(O/'source'))
sys.path.append(str(E))
from panel_deck import check_sources
def read(p):return p.read_text('utf-8-sig')
def write(p,t):p.write_text(t,encoding='utf8',newline='\n')
def load(p):return json.loads(read(p))
def digest(p):return sha256(p.read_bytes()).hexdigest()
def talk():
    out=[]
    for i,s in enumerate(re.split('^# ',read(SRC/'talk.txt'),flags=re.M)[1:],1):
        head,cue,*body=s.strip().splitlines()
        k,title,time=head.split(' | ')
        assert int(k)==i and len(body)%2==0 and all(body)
        out.append(dict(i=i,title=title,sec=int(time),cue=cue,pairs=list(zip(body[::2],body[1::2]))))
    assert len(out)==8 and sum(r['sec'] for r in out)==285
    return out
def audit():
    assert digest(BASE)=='40ef878e6e8ba8ba53866ca3e735ae9a2e564388a4dc43d91c61254bc4bb1847'
    assert digest(TEMPLATE)=='fb50cfc8cc55cf23d29070878939b46d24100b4b73d7becc2268ee6347c36865'
    with ZipFile(BASE) as z,ZipFile(TEMPLATE) as t:
        for k in ('ppt/theme/theme1.xml','ppt/media/image1.png'):
            assert z.read(k)==t.read(k)
    c=load(CORPUS/'manifest.json')['counts']
    assert [c[k] for k in ('all_pdf_docx_files','name_screened_candidates','eligible_unique_editions','selected_documents','selected_original_source_files','selected_derived_formal_parts','selected_chunks','selected_edition_pair_families')]==[1051,138,27,25,15,11,3341,0]
    assert len(load(CORPUS/'candidate_inventory.json'))==138
    a,diag,_,_,_=check_sources()
    assert load(E/'reproduce/clean-install.json')['tests']==252
    trial={(x['population'],x['arm']):x for x in csv.DictReader(read(E/'tables/breakdown.csv').splitlines()) if x['level']=='all'}
    assert [int(trial[k]['correct']) for k in [('original','D0'),('original','B3'),('transfer','D0'),('transfer','B3')]]==[6,52,3,28]
    assert trial['original','B3']['complete_supported']=='48'
    script=talk()
    counts=[sum(len(en.split()) for en,zh in r['pairs']) for r in script]
    assert 450<=sum(counts)<=500
    print('Checked corpus, development split, primary freeze, grading, retrieval and Flash comparison.',counts,sum(counts))
if __name__=='__main__':audit()
