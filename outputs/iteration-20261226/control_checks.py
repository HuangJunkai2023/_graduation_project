"""Paired regression fixtures for the display decision only. Never combine with measured QA accuracy."""
import ast
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
from design import APP,HERE

sys.path.insert(0,str(APP))
from ocs_qa.grounding import validate_archive_response
from ocs_qa.reader import check_for_display

TESTS=APP/"tests/test_display_evidence.py"


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def rows(name):
    tree=ast.parse(TESTS.read_text(encoding="utf8"))
    function=next(fn for fn in tree.body if isinstance(fn,ast.FunctionDef) and fn.name==name)
    return ast.literal_eval(function.decorator_list[0].args[1])


def probe(key,question,claim,quote,expected):
    response=dict(status="answered",claims=[dict(text=claim,citations=[dict(source=1,quote=quote)])])
    src=[dict(source=1,text=quote)]
    older=validate_archive_response(response,src)
    now=check_for_display(response,src,question)
    return dict(case=key,expected_show=expected,earlier=older["status"],now=now["status"],reason=now.get("error_code"))


def main():
    pairs=[]
    for i,(quote,good,bad) in enumerate(rows("test_paired_cases"),1):
        pairs.extend([probe(f"{i:02d}a","",good,quote,True),probe(f"{i:02d}b","",bad,quote,False)])
    intent=[]
    for i,(question,quote,visible) in enumerate(rows("test_dimension_intent_is_distinct_from_a_device_or_accuracy"),1):
        intent.append(probe(f"intent{i:02d}",question,quote,quote,visible))
    assert len(pairs)==32 and len(intent)==12

    def count(cases):
        return {method:dict(Counter(("expected_show" if row["expected_show"] else "expected_hold")+
                                   ("_shown" if row[method]=="answered" else "_held") for row in cases))
                for method in ("earlier","now")}

    for item in pairs+intent:
        assert (item["now"]=="answered")==item["expected_show"],item
    # Two known errors in d998ef0 and one remaining counterexample with a different predicate.
    limits=[
        probe("qualitative_change","是否允许出现裂纹？","允许出现裂纹。","试件表面不得出现裂纹。",False),
        probe("unparsed_grams","试件多重？","试件的质量为40 g。","试件的质量为40 g。",True),
        probe("paraphrased_rule","是否允许出现裂纹？","裂纹是可以接受的。","试件表面不得出现裂纹。",False)]
    assert limits[0]["reason"]=="requirement_reversal" and limits[1]["now"]=="answered"
    report=dict(purpose="Synthetic regression fixtures designed during implementation. Not held out. Neither totals nor rates are estimates for railway practice.",
                tests=digest(TESTS),reader=digest(APP/"ocs_qa/reader.py"),
                earlier="validate_archive_response from the December replay",now="check_for_display",
                quantity=count(pairs),intent=count(intent),limits=limits,examples=pairs+intent)
    print(report["quantity"],report["intent"],limits)
    from supplement import once
    report["baseline"]=digest(HERE/"checks/display-fixtures.json")
    report["quantities"]=digest(APP/"ocs_qa/quantities.py")
    once(HERE/"checks/display-fixtures-v2.json",report)


if __name__=="__main__":
    main()
