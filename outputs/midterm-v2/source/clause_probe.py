"""Local-only exploratory version test. Keep the primary knowledge base and outputs read-only."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import pymupdf

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
QA=ROOT/'project/qa_system'
OUT=HERE.parent/'research'
sys.path.insert(0,str(QA))
from ocs_qa.retrieval import Retriever
from ocs_qa.preprocessing import preprocessing_identity


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def digest(data):
    return sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()


def check_files():
    index=read(ROOT/'outputs/research/corpus/candidate_inventory.json')
    rows=read(ROOT/'outputs/midterm-defense/research/edition_cards.json')['sources']
    pages={}
    for r in rows:
        f=next(x for x in index if x.get('document_id')==r['sha256'] and x['permission']['allowed_for_project'])
        file=ROOT/f['path']
        assert digest(file.read_bytes())==r['sha256']
        with pymupdf.open(file) as doc:
            pages[r['standard'],r['year']]=(r['sha256'],len(doc))
    assert len(pages)==4
    return pages


def evaluate(records, private, with_header, reverse=False):
    table=[]
    for r in records:
        ident=r['id']
        span=private[ident]
        assert digest(span)==r['span_sha256']
        body=r['clause']+' '+span
        pre='TB/T '+r['standard'][3:]+'-'+r['year']+' ' if with_header else ''
        table.append({'id':digest(ident),'document':{'standard':r['standard'],'year':r['year'],
                      'publication_status':'source_checked'},'text':pre+body,'key':ident})
    # No API client and no write access to the actual document store.
    search=Retriever(SimpleNamespace(settings=SimpleNamespace(top_k=8,vector_weight=0.5),
                                    records=lambda:table[::-1] if reverse else table),None)
    outcomes=[]
    for r in records:
        for active in [False,True]:
            hits=search.search(r['prompt'],mode='bm25',top_k=8,edition_filter=active)
            assert hits['candidate_count']==(4 if active else 8)
            candidates=hits['sources']
            assert all(s['document']['standard']==r['standard'] for s in candidates)
            if active:assert all(s['document']['year']==r['year'] for s in candidates)
            first=candidates[0] if candidates else None
            top=first['key'] if first else None
            outcomes.append({'question':r['id'],'type':r['type'],'year_filter':active,
               'first':top,'target':top==r['id'],'right_topic':bool(top and top[0]==r['topic']),
               'different_year':bool(top and top[1:]!=r['year']),
               'tied':len(candidates)>1 and abs(first['score']-candidates[1]['score'])<1e-10,
               'ranked':[s['key'] for s in candidates]})
    def summarize(kind=None):
        return {setting:dict(Counter({k:sum(v[k] for v in subset) for k in ['target','right_topic','different_year','tied']}),n=len(subset))
                for setting,enabled in [('off',False),('on',True)]
                for subset in [[v for v in outcomes if v['year_filter']==enabled and (not kind or v['type']==kind)]]}
    return {'total':summarize(),'changed':summarize('changed'),'control':summarize('control'),'rows':outcomes}


def main():
    lock=OUT/'clause_plan.json'
    entries=read(lock)['records']
    local=read(QA/'runtime/midterm-review/clauses-private.json')
    sources=check_files()
    assert len(entries)==16 and set(local)=={r['id'] for r in entries}
    assert all(1<=r['pdf_page']<=sources[r['standard'],r['year']][1] for r in entries)
    assert Counter(r['topic'] for r in entries)==Counter({k:2 for k in 'ABCDEFGH'})
    assert all(r['prompt'].replace(r['year'],'YEAR')==entries[i^1]['prompt'].replace(entries[i^1]['year'],'YEAR') for i,r in enumerate(entries))
    data={'plan_sha256':digest(lock.read_bytes().replace(b'\r\n',b'\n')),
          'protocol':'Local BM25 top-one exact clause and edition, exploratory selected spans. No generation.',
          'preprocessing':preprocessing_identity(),'retrieval_sha256':digest((QA/'ocs_qa/retrieval.py').read_bytes().replace(b'\r\n',b'\n')),
          'input_hashes':{s+'-'+y:val[0] for (s,y),val in sources.items()}}
    for header,key in [(False,'body_only'),(True,'identifier_prefix')]:
        result=evaluate(entries,local,header)
        assert evaluate(entries,local,header,True)==result
        data[key]=result
        print(key,result['total'],result['changed'],result['control'])
    data['reverse_order_same']=True
    dest=OUT/'clause_result.json'
    if dest.exists():
        assert read(dest)==data,'Result differs from existing version. Inspect before saving a separate revision.'
    else:
        with dest.open('x',encoding='utf8',newline='\n') as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.write('\n')


if __name__=='__main__':
    main()
