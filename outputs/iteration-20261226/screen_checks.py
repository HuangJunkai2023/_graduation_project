"""Apply archived and current validators to the SAME recorded material, offline."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / 'project/qa_system'
sys.path[:0] = [str(APP), str(ROOT / 'outputs/midterm-2027-01-04/source')]
from grading_audit import audit, m
from ocs_qa.grounding import build_prompt, validate_archive_response, validate_response


def read(file):
    return json.loads(file.read_text(encoding='utf-8'))


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def compare():
    receipt = audit()
    _, grades, runs = m.load()
    records = []

    def check(bucket, arm, key, data, result, previous):
        current = validate_response(data, result['sources'], result['resolved_query'])
        records.append(dict(bucket=bucket, arm=arm, key=key, previous=previous,
                            status=current['status'], code=current.get('error_code'),
                            previous_correct=grades[arm, key]['correct'] if bucket == 'November' else None))

    for arm, rows in runs.items():
        for key, row in rows.items():
            result = row['result']
            if result['status'] in ('answered', 'partial'):
                check('November', arm, key, result, result, result['status'])
    paired = ROOT / 'outputs/midterm-v2/research'
    plan = read(paired / 'paired_plan.json')
    for row in read(paired / 'paired_result.json')['rows']:
        key, model = row['id'], row['model']
        path = APP / 'runtime/midterm-20261212/paired' / f'{key}-{model}.json'
        assert digest(path) == row['record_sha256']
        raw, r = read(path), runs['B3'][key]['result']
        prompt = build_prompt(r['question'], r['resolved_query'], r['sources'])
        assert sha256(prompt.encode()).hexdigest() == plan['prompts'][key] == raw['prompt_sha256']
        assert raw['event']['returned_model'] == model
        assert validate_archive_response(raw['response'], r['sources'])['status'] == row['status']
        check('December', model, key, raw['response'], r, row['status'])
    private = APP / 'runtime/iteration-20261226'
    private.mkdir(exist_ok=True)
    (private / 'screen-checks.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')

    def summary(rows):
        return dict(total=len(rows),
                    transitions=dict(sorted(Counter(f"{r['previous']} -> {r['status']}" for r in rows).items())),
                    diagnostics=dict(sorted(Counter(r['code'] for r in rows if r['code']).items())),
                    withheld_previously_correct=sum(r['previous_correct'] is True and bool(r['code']) for r in rows))

    b3 = [r for r in records if r['arm'] == 'B3']
    assert len(b3) == 64
    details = {r['key']: r['code'] for r in b3 if r['code']}
    assert details['test-050'] == 'device_context' and 'test-051' not in details
    dec = [r for r in records if r['bucket'] == 'December']
    assert len(dec) == 140
    second = summary(dec)
    del second['withheld_previously_correct']
    return dict(freeze=receipt['freeze'], meaning='Display rules only. Old grades are provisional. No new generation or grading.',
                november_input='Only surviving displayed answers. Original rejected drafts were not retained.',
                november={k: summary([r for r in records if r['arm'] == k]) for k in runs},
                b3_reasons=details, december=second, december_input='Paired stored model drafts, both models.',
                code={name: digest(APP / 'ocs_qa' / name) for name in ['quantities.py', 'grounding.py']})


if __name__ == '__main__':
    report = compare()
    from supplement import once
    path = HERE / 'checks/display.json'
    first=read(path)
    report["previous_check_sha256"]=digest(path)
    report["counts_identical"]=all(first[k]==report[k] for k in ("november","b3_reasons","december"))
    once(HERE/"checks/display-core-v2.json",report)
    print(report['november']['B3'], report['december'], report['b3_reasons'])
