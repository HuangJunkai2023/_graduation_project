"""Read-only item diagnostics and an optional local review desk. No model calls."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import base64
import json
import random
import re

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/'research'
RUN = HERE.parents[2]/'project/qa_system/runtime'
DATA = RUN/'research'
FROZEN = HERE.parents[2]/'outputs/research/closing-experiment/measured_results.json'
LOCAL = RUN/'midterm-review'
# Deliberate stress cases, selected after the primary results were known.
STRATA = {'term':[3,4,5,7,8], 'clause':[19,21,24,28,35], 'edition':[41,45,50,51],
          'follow_up':[53,59,61], 'unanswerable':[65,72,79]}


def records(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()]


def canonical(obj):
    return sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def load():
    baseline=json.loads(FROZEN.read_text(encoding='utf-8'))
    grades=records(DATA/'scoring/grades.jsonl')
    assert len(grades)==296 and canonical(grades)==baseline['grades_sha256']
    slots={}
    for grade in grades:
        for item in grade['run_slots']:
            k=Path(item['run_file']).stem,item['question_id']
            assert k not in slots and grade['question_id']==k[1]
            slots[k]=grade
    runs={}
    for a in ['B1','B2','B3','A1','A2']:
        path=DATA/'results'/f'{a}.jsonl'
        assert sha256(path.read_bytes()).hexdigest()==baseline['run_files_sha256'][path.name]
        raw=records(path)
        assert all(r['freeze_sha256']==baseline['freeze_sha256'] and r['split']=='test' for r in raw)
        runs[a]={r['question_id']:r for r in raw}
        assert len(runs[a])==len(raw)==80
        assert all(r['question_snapshot']==runs['B1'][i]['question_snapshot'] for i,r in runs[a].items())
    assert set(slots)=={(a,i) for a in runs for i in runs[a]}
    return baseline,slots,runs


def replay_thresholds(baseline,runs):
    """Evaluate both gate decisions on each archived list, without retrieving or generating."""
    folder=DATA/'freezes/closing-v1'
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
    calibration=json.loads((folder/'calibration.json').read_text(encoding='utf8'))
    assert canonical(manifest)==baseline['freeze_sha256']
    assert canonical(calibration)==manifest['calibration_sha256']
    settings=calibration['selected']
    assert all(manifest['config'][k]==settings[k] for k in ('min_coverage','min_cosine'))
    audit={'unit':'candidate occurrences per archived ranking, not unique passages or independent samples',
           'scope':'Post hoc threshold replay. No retrieval, tuning or generation.',
           'min_coverage':settings['min_coverage'],'min_cosine':settings['min_cosine'],'arms':{}}
    for arm in ('B3','A2'):
        totals={}
        for answerable,key in ((True,'answerable'),(False,'unanswerable')):
            counts=Counter()
            removed={}
            no_candidates=[]
            for q,row in runs[arm].items():
                if row['answerable']!=answerable:continue
                counts['questions']+=1
                res=row['result']
                before=res.get('retrieved_sources',[])
                after=res.get('sources',[])
                kept=[]
                if not before:no_candidates.append(q)
                for s in before:
                    lexical=s['lexical_coverage']>=settings['min_coverage']
                    cosine=s['vector_score'] is not None and s['vector_score']>=settings['min_cosine']
                    bucket=('both' if lexical and cosine else 'coverage_only' if lexical
                            else 'cosine_only' if cosine else 'neither')
                    counts[bucket]+=1
                    if lexical or cosine:kept.append(s)
                counts['off']+=len(before)
                counts['on']+=len(kept)
                if len(kept)!=len(before):removed[q]=len(before)-len(kept)
                expected=kept if arm=='B3' else before
                assert [s['id'] for s in expected]==[s['id'] for s in after],(arm,q)
            assert counts['on']+counts['neither']==counts['off']
            assert counts['on']==counts['both']+counts['coverage_only']+counts['cosine_only']
            totals[key]={k:counts[k] for k in ('questions','off','both','coverage_only','cosine_only','neither','on')}
            totals[key].update(removed_by_item=removed,zero_input=no_candidates)
        audit['arms'][arm]=totals
    assert audit['arms']['B3']==audit['arms']['A2']
    a,u=totals['answerable'],totals['unanswerable']
    assert (a['off'],a['on'],a['cosine_only'],u['off'],u['on'])==(320,320,21,50,28)
    assert u['removed_by_item']=={f'test-{n:03}':5 if n<76 else 2 for n in range(72,77)}
    return audit


def diagnose(baseline,slots,runs):
    c=runs['B3']
    q=[i for i,r in c.items() if r['answerable']]
    assert len(q)==64
    def hit(a,i):return int(runs[a][i]['metrics']['recall_at_5'])
    def ok(a,i):return int(slots[a,i]['correct'])
    def cells(fn):
        return {key:[i for i in q if fn(i)==key] for key in ('11','10','01','00')}
    out={'type':'Post hoc, primary slots only. The first digit marks a Hybrid hit. No score changes.',
         'freeze':baseline['freeze_sha256'],'slot_count':len(slots),'grade_hash':canonical(records(DATA/'scoring/grades.jsonl')),
         'retrieval_pairs':{},'scope':{},'available_edition_questions':dict(Counter(r['edition_stratum'] for r in c.values()))}
    for a in runs:
        totals=baseline['configurations'][a]
        assert sum(hit(a,i) for i in q)==totals['recall_at_5']['numerator']
        assert sum(ok(a,i) for i in q)==totals['answer_correctness']['numerator']
        unsupported=[i for i in c if False in slots[a,i]['claim_support']]
        out['scope'][a]={'unsupported':unsupported,'protocol_failures':[i for i in c if runs[a][i]['result']['status']=='invalid_citation']}
        if a in ('B1','B2'):
            four=cells(lambda i:f"{hit('B3',i)}{hit(a,i)}")
            prior=baseline['analysis']['paired_comparisons']['B3_minus_'+a]['recall_at_5']
            assert (len(four['10'])-len(four['01']))/64==prior['absolute_difference']
            out['retrieval_pairs'][a]={'both':len(four['11']),'hybrid_only':four['10'],'other_only':four['01'],
                'neither':four['00'],'difference_pp':100*prior['absolute_difference'],'frozen_ci95_pp':[round(100*x,2) for x in prior['ci_95']]}
    cross=cells(lambda i:f"{hit('B3',i)}{ok('B3',i)}")
    assert list(map(len,cross.values()))==[56,5,1,2]
    out['B3_hit_then_correct']=cross
    out['B3_incorrect']={i:slots['B3',i]['failure_type'] for i in q if not ok('B3',i)}
    out['B3_unresolved_actions']=[i for i in c if i not in q and not slots['B3',i]['justified_refusal']]
    def ids(a,i,key):return [s['id'] for s in runs[a][i]['result'].get(key,[])]
    filtered=[]
    for i in c:
        before=ids('B3',i,'retrieved_sources')
        after=ids('B3',i,'sources')
        if before!=after:
            filtered.append({'id':i,'before':len(before),'retained':len(after),
                'b3_call':bool(c[i]['result'].get('usage')),'a2_call':bool(runs['A2'][i]['result'].get('usage')),
                'b3_status':c[i]['result']['status'],'a2_status':runs['A2'][i]['result']['status']})
    out['gate_changes']=filtered
    out['fixed_rank_gate_replay']=replay_thresholds(baseline,runs)
    out['B3_A2_rank_diff']=[i for i in c if ids('B3',i,'retrieved_sources')!=ids('A2',i,'retrieved_sources')]
    out['B3_A2_correctness_diff']=[i for i in q if ok('B3',i)!=ok('A2',i)]
    assert len(filtered)==5 and sum(r['before']-r['retained'] for r in filtered)==22
    assert sum(r['a2_call'] and not r['b3_call'] for r in filtered)==4
    assert all(r['b3_status']==r['a2_status']=='insufficient_evidence' for r in filtered)
    assert out['scope']['A2']['unsupported']==out['scope']['B3']['unsupported']==['test-050']
    out['B3_source_counts']=dict(Counter(c[i]['question_snapshot']['evidence_units'][0]['document_id'] for i in q))
    write(OUT/'item_checks.json',out)
    print('Verified',len(slots),'first attempts. Hybrid hit/right contingency',list(map(len,cross.values())))
    print(out['available_edition_questions'],out['B3_A2_correctness_diff'])


def make_desk(baseline,slots,runs):
    import pymupdf
    LOCAL.mkdir(parents=True,exist_ok=True)
    rows=runs['B3']
    docs={s['document_id']:s['document'] for r in rows.values() for s in r['result'].get('sources',[])}
    photos={}
    checked={}
    def scan(token,loc):
        m=re.fullmatch(r'PDF第(\d+)页',loc)
        if not m:return None
        n=int(m[1])
        key=token+':'+str(n)
        if key not in photos:
            meta=docs[token]
            src=Path(meta['path'])
            if token not in checked:
                assert src.suffix.lower()=='.pdf' and sha256(src.read_bytes()).hexdigest()==token
                checked[token]=src
            with pymupdf.open(src) as doc:
                pg=doc[n-1]
                z=1440/pg.rect.width
                pixels=pg.get_pixmap(matrix=pymupdf.Matrix(z,z),alpha=False)
                photos[key]=base64.b64encode(pixels.tobytes('jpeg',jpg_quality=80)).decode('ascii')
        return key
    samples=[]
    for category,numbers in STRATA.items():
        for n in numbers:
            i=f'test-{n:03}'
            source=rows[i]
            assert source['category']==category
            snap=source['question_snapshot']
            r=source['result']
            pages={}
            def add(s,why):
                token=s['document_id']
                meta=docs[token]
                title=f"{meta['standard']}-{meta['year']} · {s['location']}"
                page=pages.setdefault(title,{'page':scan(token,s['location']),'tags':[]})
                if why not in page['tags']:page['tags'].append(why)
            for e in snap['evidence_units']:add(e,'可核对位置')
            refs={s['source']:s for s in r.get('sources',[])}
            for claim in r.get('claims',[]):
                for cite in claim['citations']:add(refs[cite['source']],f"来源 {cite['source']}")
            assert all(p['page'] for p in pages.values())
            samples.append({'id':i,'question':snap['question'],'history':[h['question'] for h in snap['history']],
                            'shown':r['answer'],'pages':pages})
    random.Random(3801).shuffle(samples)
    assert len(samples)==len({r['id'] for r in samples})==20
    key=canonical([baseline['freeze_sha256'],[r['id'] for r in samples]])
    payload={'items':samples,'pages':photos,'key':key}
    template=(HERE/'audit.html').read_text(encoding='utf8')
    path=LOCAL/'20题原文复核.html'
    path.write_text(template.replace('/*DATA*/',json.dumps(payload,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
    # Original labels stay out of the form. No human results are created.
    write(OUT/'sample_design.json',{'scope':'Targeted first-attempt spot check. Known cases, no population inference.',
          'seed_for_order_only':3801,'sample_id':key,'strata':STRATA,'unique_pdfs_checked':len(checked),
          'original_pages':len(photos),'answerable':sum(rows[x['id']]['answerable'] for x in samples),
          'distinct_groups':len({rows[x['id']]['question_snapshot']['group_id'] for x in samples})})
    print(len(photos),'verified local PDF pages.',path.name)


def reconcile(file,slots,runs):
    report=json.loads(file.read_text(encoding='utf-8-sig'))
    design=json.loads((OUT/'sample_design.json').read_text(encoding='utf8'))
    assert report['key']==design['sample_id'] and report['reviewer'].strip() and report['role'] in ('student','other')
    labels=report['items']
    assert set(labels)=={f'test-{n:03}' for nums in STRATA.values() for n in nums}
    cases=[]
    for i,data in labels.items():
        prior=slots['B3',i]
        known=runs['B3'][i]['answerable']
        expected=prior['correct'] if known else prior['justified_refusal']
        assert type(expected) is bool and data['note'].strip() and data['time']
        assert data['verdict'] in ('pass','fail','unclear') and data['support'] in ('all','some','na','unclear')
        compare=lambda x,y:'pending' if x=='unclear' else 'agree' if x==y else 'disagree'
        support='na' if not prior['claim_support'] else 'all' if all(prior['claim_support']) else 'some'
        cases.append({'id':i,'assessment':data,'old_reason':prior['reason'],'old_correct_or_appropriate':expected,
                      'decision_agreement':compare(data['verdict'],'pass' if expected else 'fail'),
                      'support_agreement':compare(data['support'],support)})
    path=LOCAL/f'comparison-{sha256(file.read_bytes()).hexdigest()[:12]}.json'
    result={'submitted_by':report['reviewer'],'role_self_report':report['role'],'receipt_time':report['saved'],
            'notice':'Reported judgement, no automatic adjudication or replacement of original grades.',
            'counts':{k:dict(Counter(r[k] for r in cases)) for k in ('decision_agreement','support_agreement')},'cases':cases}
    with path.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print(path.name,result['counts'])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--desk',action='store_true')
    ap.add_argument('--compare',type=Path)
    args=ap.parse_args()
    base,grades,all_runs=load()
    if args.compare:reconcile(args.compare,grades,all_runs)
    else:
        diagnose(base,grades,all_runs)
        if args.desk:make_desk(base,grades,all_runs)
