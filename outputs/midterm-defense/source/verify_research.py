"""Reproduce the archived study and the separately locked midterm diagnostics, offline."""
import argparse
from collections import Counter
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'outputs/midterm-defense/research'
DATA = ROOT / 'project/qa_system/runtime/research'
LOCAL = DATA.parent / 'midterm-20261211'
ARCHIVE = ROOT / 'outputs/closing/repro/OCS_Public_Code_submission-v2.zip'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def stable(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
    return sha256(raw).hexdigest()


def archived_code():
    expected = read(ROOT / 'outputs/closing/repro/windows_recheck_receipt.json')['public_zip_sha256']
    assert digest(ARCHIVE) == expected
    destination = LOCAL / 'baseline'
    with ZipFile(ARCHIVE) as archive:
        for item in archive.infolist():
            if item.filename.startswith('project/qa_system/') and not item.is_dir():
                path = destination / item.filename
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(archive.read(item))
    sys.path.insert(0, str(destination / 'project/qa_system'))
    sys.path.insert(1, str(ROOT / 'docs/progress_journal/evidence/week11'))
    return expected


def diagnose_retrieval(store, questions, frozen_questions):
    from ocs_qa.retrieval import Retriever
    used = {q['requested_standard'] for q in frozen_questions if q['answerable']}
    refs = {r['id']: r for r in store.records()}
    retriever = Retriever(store, None)
    observed = []
    for q in questions:
        gold = refs[q['chunk']]
        assert q['standard'] not in used
        assert (gold['document']['standard'], gold['document']['year'], gold['location']) == (
            q['standard'], q['year'], q['location'])
        result = retriever.search(q['question'], mode='bm25', top_k=5)
        ids = [s['id'] for s in result['sources']]
        observed.append({'id': q['id'], 'standard': q['standard'], 'gold': q['location'],
                         'rank': ids.index(q['chunk']) + 1 if q['chunk'] in ids else None,
                         'top5': [{'chunk': s['id'], 'location': s['location']} for s in result['sources']]})
    return {'metric': 'exact predeclared passage located in Top 5', 'hits': sum(r['rank'] is not None for r in observed),
            'n': len(observed), 'rows': observed}


def diagnose_editions(settings, cards):
    from ocs_qa.retrieval import Retriever
    candidates = read(ROOT / 'outputs/research/corpus/candidate_inventory.json')
    by_hash = {c.get('document_id'): c for c in candidates if c.get('document_id')}
    records, questions = [], []
    for c in cards:
        item = by_hash[c['sha256']]
        assert item['permission']['allowed_for_project'] and digest(ROOT / item['path']) == c['sha256']
        s, y = c['standard'], c['year']
        display = s.replace('TBT', 'TB/T ')
        for key, page, subject, answer, question in [
            ('cover', 1, '封面 代替的上一版标准', c['replaces'], '封面注明代替的上一版标准是哪一版？'),
            ('references', c['reference_page'], '规范性引用文件 '+c['reference_subject'], c['reference_id'],
             '规范性引用文件列出的'+c['reference_subject'].replace(' ', '')+'标准编号是什么？')]:
            identity = f'{s}-{y}-{key}'
            records.append({'id': identity, 'document_id': c['sha256'], 'document': {
                'standard': s, 'year': y, 'publication_status': 'source_checked', 'id': c['sha256']},
                'page': page, 'location': f'PDF第{page}页', 'text': subject+' '+answer})
            questions.append((identity, s, y, f'{display}-{y} {question}'))
    retriever = Retriever(SimpleNamespace(settings=settings, records=lambda: records), None)
    rows = []
    for identity, family, year, query in questions:
        obs = {}
        for label, enabled in [('on', True), ('off', False)]:
            result = retriever.search(query, mode='bm25', top_k=5, edition_filter=enabled)
            ids = [r['id'] for r in result['sources']]
            assert all(s['document']['standard'] == family for s in result['sources'])
            obs[label] = {'ids': ids, 'first_is_target': bool(ids and ids[0] == identity),
                          'requested_year_only': bool(ids) and all(s['document']['year']==year for s in result['sources'])}
        rows.append({'target': identity, 'query': query, **obs})
    return {'index': 'Eight source-checked bibliographic cards in four original PDFs; BM25 retrieval only.',
            'questions': len(rows), 'rows': rows,
            'summary': {k: {m: sum(r[k][m] for r in rows) for m in ['first_is_target','requested_year_only']}
                        for k in ['on','off']}}


def gate_diagnosis():
    from ocs_qa.study import load_questions
    on = load_questions(DATA / 'results/B3.jsonl')
    off = {r['question_id']: r['result'] for r in load_questions(DATA / 'results/A2.jsonl')}
    counts = Counter()
    detail = []
    for row in on:
        qid, a = row['question_id'], row['result']
        b = off[qid]
        ids = lambda src: [c['id'] for c in src]
        before, after = ids(a.get('retrieved_sources', [])), ids(a['sources'])
        off_before, off_after = ids(b.get('retrieved_sources', [])), ids(b['sources'])
        counts['slots'] += 1
        counts['pre_gate_candidates'] += len(before)
        counts['post_gate_candidates'] += len(after)
        counts['slots_with_candidates'] += bool(before)
        counts['slots_removing_candidates'] += before != after
        counts['fully_removed_nonempty_slots'] += bool(before) and not after
        counts['pre_gate_rankings_equal_across_arms'] += before == off_before
        counts['displayed_evidence_lists_equal_across_arms'] += after == off_after
        counts['slots_with_chat_usage_both'] += bool(a['usage']) and bool(b['usage'])
        counts['actual_requests_with_equal_evidence'] += bool(a['usage']) and bool(b['usage']) and after == off_after
        if before != after or after != off_after:
            detail.append({'question_id': qid,'pre':before,'post':after,'a2':off_after})
    return {'counts':dict(counts),'changed_rows':detail}


def main(target):
    zip_hash = archived_code()
    from verify_journal_basis import ReadOnlyStore
    from ocs_qa.config import Settings, APP_ROOT
    from ocs_qa.study import canonical_hash
    from ocs_qa.study_run import summarize_scored, verify_freeze
    assert APP_ROOT == LOCAL / 'baseline/project/qa_system'
    lock = read(OUT / 'diagnostic_lock.json')
    for name, expected in lock['items'].items():
        assert stable(read(OUT / name)) == expected
    freeze = DATA / 'freezes/closing-v1'
    settings = Settings(db_path=DATA/'kb.sqlite3', **read(freeze/'manifest.json')['config'])
    store = ReadOnlyStore(settings)
    manifest, frozen = verify_freeze(freeze, store)
    summary = summarize_scored(DATA/'results', DATA/'scoring/grades.jsonl', LOCAL/'recomputed.json')
    assert summary == read(ROOT/'outputs/research/closing-experiment/measured_results.json')
    assert canonical_hash(manifest) == summary['freeze_sha256']
    docs, chunks = store.documents(), store.records()
    assert all(digest(Path(d['path'])) == d['id'] for d in docs)
    recovery = read(ROOT/'outputs/research/closing-experiment/recovery_execution.json')
    output = {'checked_at': datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
              'reviewer':'Codex', 'method':'assistant_source_review', 'external_model_requests':0,
              'archive_sha256':zip_hash, 'freeze_sha256':summary['freeze_sha256'], 'exact_summary_match':True,
              'documents':len(docs), 'chunks':len(chunks),'vectors':sum(r['vector'] is not None for r in chunks),
              'primary_slots':400, 'test_evidence_documents':len({q['requested_standard'] for q in frozen if q['split']=='test' and q['answerable']}),
              'entire_benchmark_evidence_documents':len({q['requested_standard'] for q in frozen if q['answerable']}),
              'run_hashes':summary['run_files_sha256'], 'recovery_receipt_sha256':digest(ROOT/'outputs/research/closing-experiment/recovery_execution.json'),
              'gate':gate_diagnosis(), 'held_aside_sources':diagnose_retrieval(store,read(OUT/'diagnostic_questions.json')['questions'],frozen),
              'edition_probe':diagnose_editions(settings,read(OUT/'edition_cards.json')['sources'])}
    assert recovery
    target.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'exact_summary_match':True, 'gate':output['gate']['counts'],
                      'new_source_ranks':[r['rank'] for r in output['held_aside_sources']['rows']],
                      'edition_probe':output['edition_probe']['summary']},ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=LOCAL/'research-recheck.json')
    main(parser.parse_args().output)
