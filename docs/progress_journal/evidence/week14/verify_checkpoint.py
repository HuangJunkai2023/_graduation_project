"""Check frozen study integrity and the Week 14–15 behaviours without model calls."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace
from xml.etree import ElementTree

from ocs_qa.config import Settings
from ocs_qa.pipeline import Pipeline
from ocs_qa.study import canonical_hash
from ocs_qa.study_run import verify_freeze

from sys import path as import_path

EVIDENCE = Path(__file__).resolve().parents[1]
import_path.insert(0, str(EVIDENCE / 'week11'))
from verify_journal_basis import ReadOnlyStore, RESEARCH, ROOT


class LocalOnlyClient:
    def embed(self, _):
        raise AssertionError('Unexpected embedding request')

    def chat(self, *_):
        raise AssertionError('Unexpected generation request')


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def edition_checks(settings, store):
    editions = defaultdict(set)
    for document in store.documents():
        if document['standard'] and document['year']:
            editions[document['standard']].add(document['year'])
    paired_families = sum(len(years) > 1 for years in editions.values())
    assert paired_families == 0
    pipeline = Pipeline(store, LocalOnlyClient())
    prior = 'TB/T2073-2020 表面质量要求'
    cases = [
        ('available_2020', prior, [], 'retrieval_only'),
        ('unavailable_2010', 'TB/T2073-2010 表面质量要求', [], 'missing_edition'),
        ('conflicting_year_cues', 'TB/T2073-2020 表面质量要求，引用2010年版', [], 'clarify_edition'),
        ('follow_up_changes_year', '那2010年版呢？', [{'resolved_query': prior}], 'missing_edition'),
    ]
    results = {}
    for name, question, history, expected in cases:
        result = pipeline.answer(question, history=history)
        assert result['status'] == expected
        results[name] = {'status': result['status'], 'passages': len(result['sources'])}
        if expected == 'retrieval_only':
            assert result['sources']
            assert {(s['document']['standard'], s['document']['year'])
                    for s in result['sources']} == {('TBT2073', '2020')}
        elif expected == 'missing_edition':
            assert not result['sources'] and result['available_editions'] == ['2020']
    assert settings.top_k == 5
    return {'multi_year_admitted_families': paired_families, 'bm25_cases': results}


def gate_checks(settings):
    sources = [
        {'source': 1, 'id': 'coverage_boundary', 'lexical_coverage': .20, 'vector_score': .10},
        {'source': 2, 'id': 'raw_cosine_boundary', 'lexical_coverage': .00, 'vector_score': .50},
        {'source': 3, 'id': 'below_both', 'lexical_coverage': .19, 'vector_score': .49,
         'dense_normalized': 1.0},
    ]
    pipeline = Pipeline(SimpleNamespace(settings=settings), LocalOnlyClient())
    pipeline.retriever = SimpleNamespace(search=lambda *args: {'status': 'retrieved', 'sources': sources})
    on = pipeline.answer('Fixture query', mode='hybrid')
    off = pipeline.answer('Fixture query', mode='hybrid', evidence_check=False)
    assert on['status'] == off['status'] == 'retrieval_only'
    assert [s['id'] for s in on['retrieved_sources']] == [s['id'] for s in sources]
    assert [s['id'] for s in on['sources']] == ['coverage_boundary', 'raw_cosine_boundary']
    assert [s['id'] for s in off['sources']] == [s['id'] for s in sources]
    return {'synthetic_signals': sources, 'gate_on': [s['id'] for s in on['sources']],
            'gate_off': [s['id'] for s in off['sources']]}


def passed_cases(tests, names):
    results = {case.get('name'): case for case in tests}
    assert all(name in results and len(results[name]) == 0 for name in names)
    return names


def main():
    freeze = RESEARCH / 'freezes/closing-v1'
    settings = Settings(db_path=RESEARCH / 'kb.sqlite3', **load(freeze / 'manifest.json')['config'])
    store = ReadOnlyStore(settings)
    manifest, questions = verify_freeze(freeze, store)
    measured = load(RESEARCH / 'measured_results.json')
    assert canonical_hash(manifest) == measured['freeze_sha256']
    assert measured == load(ROOT / 'outputs/research/closing-experiment/measured_results.json')
    primary = {}
    for name, saved_hash in measured['run_files_sha256'].items():
        path = RESEARCH / 'results' / name
        assert digest(path) == saved_hash
        primary[path.stem] = len(path.read_text(encoding='utf-8').splitlines())
    assert primary == dict.fromkeys(('B1', 'B2', 'B3', 'A1', 'A2'), 80)

    report = ROOT / 'outputs/closing/source/generated'
    for row in load(report / 'Final_Report_QA.json')['artifacts']:
        assert digest(report / (row['artifact'] + '.pdf')) == row['pdf_sha256']
    viva = ROOT / 'outputs/closing/viva'
    for name, saved_hash in load(viva / 'validation/final_validation.json')['artifact_sha256'].items():
        # README and script files may have CRLF in older Windows working trees.
        path = viva / name
        content = path.read_bytes()
        possible_bytes = [content]
        if path.suffix == '.md':
            possible_bytes += [content.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')]
        assert any(sha256(value).hexdigest() == saved_hash for value in possible_bytes)
    video = ROOT / 'outputs/closing/video'
    receipt = load(video / 'qa/synthetic-preview/validation.json')
    assert digest(video / receipt['video']) == receipt['video_sha256']

    junit = RESEARCH.parent / 'journal-20261208/pytest.xml'
    tests = list(ElementTree.parse(junit).iter('testcase'))
    assert len(tests) == 109 and all(len(case) == 0 for case in tests)
    editions = edition_checks(settings, store)
    editions['passed_functional_tests'] = passed_cases(tests, [
        'test_a1_retains_family_but_disables_year_missing_ambiguity',
        'test_conflicting_bare_edition_clarifies_but_a1_keeps_its_ablation',
        'test_multiple_editions_request_clarification', 'test_follow_up_resolution_and_reset',
        'test_docx_tables_positions_and_dedup',
    ])
    gates = gate_checks(settings)
    gates['passed_functional_tests'] = passed_cases(tests, [
        'test_gate_uses_distinct_exact_tokens_and_empty_is_zero',
        'test_unrelated_question_refuses_and_does_not_call', 'test_generation_checks_quotes_and_sources',
        'test_hallucinated_citation_blocked[client0]', 'test_hallucinated_citation_blocked[client1]',
        'test_a2_still_blocks_invalid_citations', 'test_timeout_is_error_not_refusal',
    ])
    records = store.records()
    result = {
        'checked_at': datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
        'verification_actor': 'Codex',
        'checked_git': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'api_requests': 0, 'tests_passed': len(tests),
        'freeze_sha256': measured['freeze_sha256'], 'freeze_created_at': manifest['created_at'],
        'documents': len(store.documents()), 'chunks': len(records),
        'vectors': sum(row['vector'] is not None for row in records),
        'benchmark': {split: sum(row['split'] == split for row in questions) for split in ('dev', 'test')},
        'verified_primary_slots_by_configuration': primary,
        'report_viva_and_preview_hashes_match': True,
        'edition_functional_checks': editions,
        'gate_advance_preparation_checks': gates,
        'archived_rq2': {label: measured['configurations'][label]['wrong_edition_rate']
                         for label in ('B3', 'A1')},
        'archived_rq3': {label: {metric: measured['configurations'][label][metric] for metric in
                                ('unsupported_answer_incidence', 'refusal_recall', 'false_refusal')}
                         for label in ('B3', 'A2')},
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
