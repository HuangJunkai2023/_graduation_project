"""Check the primary run and two distinct diagnostic datasets. Does not call models."""
import json,sys,statistics,subprocess
from pathlib import Path
from collections import Counter
O=Path(__file__).resolve().parents[1]
V=O/'validation'
sys.path.insert(0,str(O.parent/'midterm-v2/source'))
import midterm_checks as m
def read(p):return json.loads(p.read_text(encoding='utf8'))
b,g,r=m.load()
m.OUT=V
m.diagnose(b,g,r)
a=read(V/'item_checks.json')
f=m.DATA/'freezes/closing-v1'
q=m.records(f/'questions.jsonl')
manifest=read(f/'manifest.json')
assert m.canonical(q)==manifest['dataset_sha256'] and not manifest['human_reviews_complete']
assert len(set(i['question_id'] for i in q))==100
assert Counter((i['split'],i['answerable']) for i in q)=={('dev',True):16,('dev',False):4,('test',True):64,('test',False):16}
dev,test=[{i['group_id'] for i in q if i['split']==split} for split in ['dev','test']]
assert not dev & test
assert all(r['B3'][i['question_id']]['question_snapshot']==i for i in q if i['split']=='test')
assert len(a['B3_source_counts'])==5
report={'freeze':b['freeze_sha256'],'verified_slots':len(g),'dev_groups':len(dev),'test_groups':len(test),'independent_review_complete':False,'arms':{}}
for arm,rows in r.items():
    counts=Counter()
    for i,row in rows.items():
        grade=g[arm,i]
        if row['answerable']:
            src=row['result'].get('retrieved_sources',[])[:5]
            ev=row['question_snapshot']['evidence_units']
            found=any(t['document_id']==s['document_id'] and t['location']==s['location'] and t['quote'] in s['text'] for s in src for t in ev)
            assert found==bool(row['metrics']['recall_at_5']),(arm,i)
            counts['recall_at_5']+=found
            counts['answer_correctness']+=bool(grade['correct'])
            counts['false_refusal']+=bool(grade['false_refusal'])
        else:counts['refusal_recall']+=bool(grade['justified_refusal'])
        counts['citation_support']+=sum(grade['claim_support'])
        counts['unsupported_answer_incidence']+=False in grade['claim_support']
        counts['wrong_edition_rate']+=bool(grade['wrong_edition'])
    den=dict(recall_at_5=64,answer_correctness=64,false_refusal=64,refusal_recall=16,
             citation_support=sum(len(g[arm,i]['claim_support']) for i in rows),unsupported_answer_incidence=80,wrong_edition_rate=68)
    for key,value in counts.items():
        stat=b['configurations'][arm][key]
        assert (value,den[key])==(stat['numerator'],stat['denominator']),(arm,key)
    report['arms'][arm]={k:[v,den[k]] for k,v in counts.items()}
fail={(arm,i) for arm,rec in a['scope'].items() for i in rec['protocol_failures']}
recovered=[(p.stem,x['question_id']) for p in (m.DATA/'results/recovery/attempt-02').glob('*.jsonl') for x in m.records(p)]
assert len(fail)==len(recovered)==9 and fail==set(recovered)
report.update(invalid_citations=len(fail),separate_retries=len(recovered))
supp=O.parent/'midterm-v2/research'
pairs=read(supp/'paired_result.json')['rows']
assert len(pairs)==140
for model,expect in [('deepseek-flash',50),('deepseek-v4-pro',56)]:
    sub=[v for v in pairs if v['model']==model]
    assert len(set(x['id'] for x in sub))==70
    hits={v['id'] for v in sub if v['quote_hit'] and v['answerable']}
    assert len(hits)==expect and sum(v['answerable'] for v in sub)==64
    report[model]=dict(quote_hits=len(hits),median_ms=statistics.median(v['elapsed_ms'] for v in sub))
    if expect==50:flash=hits
    else:assert flash<=hits
assert (supp/'clause_result.json').is_file()
subprocess.run([sys.executable,'-B','-X','utf8',str(supp.parent/'source/clause_probe.py')],check=True)
report['diagnostic_top1']=read(supp/'clause_result.json')['identifier_prefix']['total']
assert report['diagnostic_top1']['off']['target']==13 and report['diagnostic_top1']['on']['target']==16
m.write(V/'facts.json',report)
