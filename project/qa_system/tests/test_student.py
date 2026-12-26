"""Synthetic decisions in temporary directories, with no student data or model calls."""
import pytest
from ocs_qa.study import _atomic_jsonl, load_questions
from ocs_qa.student import Packet, Review, batch_ids, grade_differences, unmarked, workload


@pytest.fixture()
def review_packet(tmp_path):
    q = dict(question_id="test-008", split="test", category="term", group_id="s", question="测试术语指什么？",
             history=[], answerable=True, reference_answer="术语对应示例对象。", required_facts=["示例对象"],
             evidence_units=[dict(document_id="1" * 64, location="段落1", quote="术语对应示例对象。")],
             unanswerable_reason="", requested_standard="TBT9000", requested_edition="2020",
             edition_stratum="available", expected_action="answer")
    task = dict(blind_id="opaque", question_id=q["question_id"], answerable=True, question_snapshot=q,
                result=dict(status="answered", claims=[{"text":"示例"}]),
                run_slots=[{"question_id":q["question_id"], "run_file":"B3.jsonl"}])
    label = dict(label_id="label", question_id=q["question_id"], source={"id":"source"})
    return Packet("test", [q], [task], [label], {}, {"pilot":[q["question_id"]]}, tmp_path/"review")


def decision(**kw):
    return dict(dict(correct=True, false_refusal=False, justified_refusal=None,
                     wrong_edition=False, claim_support=[True], failure_type="none"), **kw)


def act(p, stage, value, uid="test-008", who="synthetic test"):
    return Review(p).record(stage, uid, who, "Synthetic decision in a temporary directory.", value, 8)


def test_read_only_before_first_decision(review_packet):
    p = review_packet
    r = Review(p)
    assert not p.local.exists() and not r.complete
    with pytest.raises(ValueError, match="裁定"):
        r.compare()
    assert not p.local.exists()
    assert unmarked({"reviewer":"prior", "modes":["A"], "review_notes":"prior", "proposed_relevant":True,
                     "source_review_note":"prior", "relevant":True, "kept":25}) == {"kept":25}


def test_adjudication_separate_from_approval(review_packet):
    p = review_packet
    act(p, "reference", "needs_revision")
    assert Review(p).pending == {"test-008"}
    with pytest.raises(ValueError, match="裁定"):
        act(p, "grade", decision(), "opaque")
    act(p, "resolve", "retain")
    assert Review(p).status()["retained_disputes"] == 1
    act(p, "grade", decision(), "opaque")
    assert Review(p).complete
    act(p, "reference", "needs_revision")
    assert not Review(p).complete
    with pytest.raises(ValueError, match="一致"):
        act(p, "resolve", "retain", who="another name")


def test_save_repeat_and_detect_tampering(review_packet):
    p = review_packet
    act(p, "reference", "approved")
    act(p, "passage", False, "label")
    with pytest.raises(ValueError, match="首轮"):
        act(p, "repeat", decision(), "opaque")
    act(p, "grade", decision(), "opaque")
    act(p, "repeat", decision(), "opaque")
    assert Review(p).status()["passages"] == 1 and Review(p).status()["delayed_self_check"] == 1
    path = p.local / "manual.jsonl"
    rows = load_questions(path)
    second = Review(p).repeats
    assert grade_differences(p.tasks, rows, second)["changed_records"] == []
    relabel = [dict(second[0], failure_type="other")]
    result = grade_differences(p.tasks, rows, relabel)
    assert result["changed_slots"] == 0 and len(result["diagnostic_changes"]) == 1
    changed = grade_differences(p.tasks, rows, [dict(second[0], claim_support=[False])])
    assert changed["changed_slots"] == 1
    assert changed["changed_records"][0]["changed"] == {"claim_support": [[True], [False]]}
    with pytest.raises(ValueError, match="重复盲号"):
        grade_differences(p.tasks, rows, second + second)
    with pytest.raises(ValueError, match="缺项"):
        grade_differences(p.tasks, rows, [])
    rows[0]["correct"] = False
    _atomic_jsonl(path, rows)
    with pytest.raises(ValueError, match="事件"):
        Review(p)


def test_events_do_not_admit_altered_references(review_packet):
    p = review_packet
    act(p, "reference", "approved")
    path = p.local / "references.jsonl"
    data = load_questions(path)
    data[0]["required_facts"] = ["另一个条件"]
    _atomic_jsonl(path, data)
    with pytest.raises(ValueError, match="内容"):
        Review(p)


@pytest.mark.parametrize("changes", [
    {"correct": None}, {"wrong_edition": True}, {"wrong_edition":None}, {"false_refusal":True},
    {"claim_support":[]}, {"claim_support":[None]}, {"justified_refusal": True}, {"failure_type": None}])
def test_contradiction_never_written(review_packet, changes):
    p = review_packet
    act(p, "reference", "approved")
    with pytest.raises(ValueError):
        act(p, "grade", decision(**changes), "opaque")
    assert not Review(p).gfile.exists()


def test_balance_groups_without_grades():
    questions = [dict(question_id=f"test-{n:03d}", split="test", group_id=str(n//2)) for n in range(1,81)]
    tasks = [dict(question_id=q["question_id"], result={"claims":[{},{}]}) for q in questions]
    batches = batch_ids(questions, tasks)
    assert len(set(sum(batches.values(), []))) == 80
    assert sum(x["claims"] for x in workload(batches,tasks,[]).values()) == 160
    assert any("test-002" in ids and "test-003" in ids for ids in batches.values())
