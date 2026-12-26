"""Synthetic cases in disposable paths only."""
import json
import pytest

from ocs_qa.review_extra import inspect, record

ITEMS={"a":{"response":{"claims":[{}]}}, "b":{"response":{"claims":[]}}}
VOTE=dict(sufficient=False,addresses_question=False,supported=True,appropriate_stop=None)
STOP=dict(sufficient=False,addresses_question=None,supported=None,appropriate_stop=True)


def test_open_is_read_only_and_events_are_versioned(tmp_path):
    path=tmp_path/"extra.jsonl"
    assert inspect(ITEMS,{},path)==({}, "", set()) and not path.exists()
    record(ITEMS,set(),"a","fixture","reason",VOTE,"",path)
    rows,revision,people=inspect(ITEMS,set(),path)
    assert len(rows)==1 and people=={"fixture"} and rows["a"]["judgement"]==VOTE
    with pytest.raises(ValueError):
        record(ITEMS,people,"a","fixture","reason",VOTE,"",path)
    with pytest.raises(ValueError):
        record(ITEMS,people,"a","someone","reason",VOTE,revision,path)
    record(ITEMS,people,"b","fixture","reason",STOP,revision,path)
    rows,revision,_=inspect(ITEMS,people,path)
    assert len(rows)==2
    record(ITEMS,people,"a","fixture","revision",dict(VOTE,sufficient=True),revision,path)
    assert inspect(ITEMS,people,path)[0]["a"]["reason"]=="revision"
    lines=path.read_text("utf-8").splitlines()
    assert len(lines)==3
    path.write_text("\n".join(lines[1:]),encoding="utf8")
    with pytest.raises(ValueError,match="连续"):
        inspect(ITEMS,people,path)


@pytest.mark.parametrize("case,reason,vote",[
    ("unbound","test",VOTE),("a"," ",VOTE),("b","test",VOTE),("a","test",STOP),
    ("a","test",dict(VOTE,supported=None)),("b","test",dict(STOP,sufficient=True)),
    ("a","test",dict(VOTE,other=True)),("b","test",dict(STOP,appropriate_stop=1))])
def test_bad_extra_vote_never_becomes_a_record(tmp_path,case,reason,vote):
    path=tmp_path/"extra.jsonl"
    with pytest.raises(ValueError):
        record(ITEMS,set(),case,"fixture",reason,vote,"",path)
    assert not path.exists()


def test_record_identity(tmp_path):
    path=tmp_path/"extra.jsonl"
    record(ITEMS,{"fixture"},"b","fixture","source",STOP,"",path)
    obj=json.loads(path.read_text("utf8"))
    obj.update(study="another-run")
    path.write_text(json.dumps(obj),encoding="utf8")
    with pytest.raises(ValueError):
        inspect(ITEMS,set(),path)
