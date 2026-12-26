"""Read-only scoring compatibility test. No reviewer identity or human decisions are generated."""
from collections import Counter, defaultdict
from copy import deepcopy
from types import SimpleNamespace
from pathlib import Path
import json
import sys

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]/'project/qa_system'))
sys.path.insert(0, str(BASE.parent/'midterm-2027-01-04/source'))
from review_report import export as export_report, tables
from ocs_qa.primary import RECEIPT, read_json
from ocs_qa.student import (DATA, applicable_fields, canonical_hash, grade_differences,
                            load_questions, packet, repeat_tasks)


def rejected(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Accepted an invalid comparison")


def metric_counts(tasks, decisions):
    """Count only the eligible rows, expanding shared identifiers back to first attempts."""
    counts = defaultdict(lambda: defaultdict(list))
    for g in decisions:
        task = tasks[g['blind_id']]
        q, r = task['question_snapshot'], task['result']
        exposed = r['status'] in {'answered', 'partial'}
        for slot in g['run_slots']:
            metrics = counts[Path(slot['run_file']).stem]
            metrics['unsupported_answer_incidence'].append(exposed and not all(g['claim_support']))
            if q['answerable']:
                metrics['answer_correctness'].append(g['correct'])
                metrics['false_refusal'].append(g['false_refusal'])
            else:
                metrics['refusal_recall'].append(g['justified_refusal'])
            if q['requested_edition'] and q['edition_stratum'] in {'available', 'missing'}:
                metrics['wrong_edition_rate'].append(g['wrong_edition'])
            if exposed:
                metrics['citation_support'].extend(v for c, v in zip(r['claims'], g['claim_support'], strict=True)
                                                   if c.get('citations'))
    return {mode: {metric: (sum(values), len(values)) for metric, values in group.items()}
            for mode, group in counts.items()}


def main():
    p = packet()
    tasks = {t['blind_id']: t for t in p.tasks}
    grades = load_questions(DATA/'scoring/grades.jsonl')
    receipt = read_json(RECEIPT)
    digest = canonical_hash(grades)
    assert digest == receipt['grades_sha256']
    converted = []
    for g in grades:
        q = tasks[g['blind_id']]['question_snapshot']
        inactive = {k: None for k, applies in applicable_fields(q).items() if not applies}
        converted.append(dict(g, **inactive))
    result = grade_differences(p.tasks, grades, list(reversed(converted)), legacy=True)
    assert result['compared_records'] == 296 and result['compared_slots'] == 400
    assert not result['changed_records'] and not result['changed_slots'] and not result['diagnostic_changes']
    raw = result['not_applicable_encoding']
    fields = Counter(k for row in raw for k in row['changed'])
    slots = sum(row['mapped_slots'] for row in raw)
    assert (len(raw), slots) == (21, 41)
    assert fields == Counter(false_refusal=21, wrong_edition=16)
    assert all(delta == [False, None] for r in raw for delta in r['changed'].values())
    assert metric_counts(tasks, grades) == metric_counts(tasks, converted)
    metrics = metric_counts(tasks, converted)
    assert len(metrics) == 5
    for group, counts in metrics.items():
        assert len(counts) == 6
        for k, pair in counts.items():
            m = receipt['configurations'][group][k]
            assert pair == (m['numerator'], m['denominator']), (group, k)
    subset = {t['blind_id'] for t in repeat_tasks(p)}
    part = [g for g in converted if g['blind_id'] in subset]
    assert len(part) == 20
    assert not grade_differences(p.tasks, converted, part, partial=True)['changed_records']
    rejected(lambda: grade_differences(p.tasks, converted, part))
    rejected(lambda: grade_differences(p.tasks, converted, converted + part))
    rejected(lambda: grade_differences(p.tasks, grades, converted))
    invalid = [dict(g, false_refusal=True) if g['blind_id'] == raw[0]['blind_id'] else g for g in grades]
    rejected(lambda: grade_differences(p.tasks, invalid, converted, legacy=True))
    # In-memory mutations test sensitivity only. No temporary or actual student grades are saved.
    shared = next(g for g in converted if len(g['run_slots']) > 1 and g['claim_support'] and g['correct'])
    def change(**kwargs):
        variant = [dict(g, **kwargs) if g is shared else g for g in converted]
        return grade_differences(p.tasks, converted, variant)
    relabel = change(failure_type='synthetic-code')
    assert not relabel['changed_records'] and len(relabel['diagnostic_changes']) == 1
    for mutation in (dict(correct=False),
                     dict(claim_support=[not shared['claim_support'][0], *shared['claim_support'][1:]])):
        changed = change(**mutation)
        assert len(changed['changed_records']) == 1 and changed['changed_slots'] == len(shared['run_slots'])
        assert changed['changed_records'][0]['changed'].keys() == mutation.keys()
    rejected(lambda: change(claim_support=[]))
    rejected(lambda: change(run_slots=[]))
    assert canonical_hash(grades) == digest == canonical_hash(load_questions(DATA/'scoring/grades.jsonl'))
    # Exercise the numerical renderer on two reads of the *same* initial results.
    # No report is created and incomplete personal review must not reach the export path.
    rejected(lambda: export_report(SimpleNamespace(complete=False)))
    display = tables(receipt, receipt)
    assert len([r for r in display if r.startswith("| RQ")]) == 8
    assert len([r for r in display if r.startswith(("| B", "| A"))]) == 30
    assert any("57/64" in row and "完整正确" in row and "0.00" in row for row in display)
    shifted = deepcopy(receipt)
    shifted["configurations"]["B3"]["answer_correctness"]["denominator"] = 63
    rejected(lambda: tables(receipt, shifted))
    shifted = deepcopy(receipt)
    shifted["analysis"]["paired_comparisons"]["B3_minus_B1"]["answer_correctness"]["absolute_difference"] = 0.9
    rejected(lambda: tables(receipt, shifted))
    summary = dict(purpose="Software check of two encodings of the same provisional scores. No student ratings.",
                   grades_sha256=digest, records=len(grades), slots=result['compared_slots'],
                   claims=sum(len(g['claim_support']) for g in grades),
                   legacy_false_to_null=dict(records=len(raw), slots=slots, fields=fields),
                   score_changes=result['changed_slots'], unchanged_metric_pairs=sum(map(len, metrics.values())),
                   repeated_subset_mapping=len(part), diagnostic_code_separate=True,
                   invalid_comparisons_rejected=6, distinct_decision_mutations_detected=2,
                   student_records_written=0, incomplete_report_blocked=True,
                   display_rows=dict(metrics=30, paired=8), inconsistent_tables_rejected=2)
    target = BASE/'checks/comparison.json'
    target.write_text(json.dumps(summary, indent=2)+'\n', encoding='utf8', newline='\n')
    print(summary)


if __name__ == '__main__':
    main()
