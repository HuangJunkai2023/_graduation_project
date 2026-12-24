"""Verify the mapping without reading scores into the reviewer interface."""
from collections import Counter
from pathlib import Path
import json
import sys

O = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(O.parent/'midterm-v2/source'))
import midterm_checks as m

def key(qid, snapshot, result):
    return m.canonical(dict(question_id=qid, question_snapshot=snapshot,
        answer=result.get('answer'), claims=result.get('claims', []),
        sources=[{k:s.get(k) for k in ('document_id','location','text')}
                 for s in result.get('sources', [])], status=result.get('status')))

def audit():
    baseline, slots, runs = m.load()
    qs = m.records(m.DATA/'freezes/closing-v1/questions.jsonl')
    manifest = json.loads((m.DATA/'freezes/closing-v1/manifest.json').read_text(encoding='utf8'))
    assert m.canonical(manifest)==baseline['freeze_sha256']
    assert m.canonical(qs)==manifest['dataset_sha256']
    assert len(qs)==len({q['question_id'] for q in qs})==100
    assert all(x['review_method']=='assistant_source_review' and x['reviewer']=='Codex'
               for x in [*qs,*slots.values()])
    by_q = {q['question_id']:q for q in qs}
    fingerprints, text_only, ids = Counter(), set(), {}
    for (arm, qid), grade in slots.items():
        row = runs[arm][qid]
        assert row['question_snapshot']==by_q[qid]
        h = key(qid, row['question_snapshot'], row['result'])
        assert h[:16]==grade['blind_id'] and ids.setdefault(h[:16],h)==h
        fingerprints[h]+=1
        text_only.add((qid,row['result'].get('answer')))
    exported = []
    for part in sorted((m.DATA/'scoring/closing-review-export').glob('part-*.jsonl')):
        for t in m.records(part):
            assert 'run_slots' not in t and 'review_method' not in t
            h = key(t['question_id'], t['question_snapshot'], t['result'])
            assert ids[t['blind_id']]==h
            exported.append(h)
    sizes = dict(sorted(Counter(fingerprints.values()).items()))
    assert len(exported)==len(set(exported))==len(fingerprints)==296
    assert sizes=={1:240,2:16,3:34,4:4,5:2} and len(text_only)==229
    assert sum(n*k for k,n in sizes.items())==len(slots)==400
    return dict(freeze=baseline['freeze_sha256'],grade_hash=baseline['grades_sha256'],
        basis='First attempts only. Same question ID, frozen question snapshot, answer, claims, ordered source IDs/locations/text and status.',
        reviewer='Codex',method='assistant_source_review',source_questions=len(qs),
        first_attempts=len(slots),verified_masked_tasks=len(exported),
        groups_by_number_of_attempts=sizes,shared_groups=len(fingerprints)-sizes[1],
        extra_mappings=len(slots)-len(fingerprints),question_and_answer_only=len(text_only),
        interpretation='Traceability check only. No independent human validation or rescoring.')

if __name__=='__main__':
    data=audit()
    m.write(O/'validation/grading_audit.json',data)
    print(data)
