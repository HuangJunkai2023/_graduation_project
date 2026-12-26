"""Check the intersection of eligible questions, surviving outputs and post-study display holds."""
from collections import Counter
from hashlib import sha256
import csv
import io
import json

from screen_checks import HERE, APP, audit, m, read, validate_response


def count_cases():
    audit_result = audit()
    _, grades, runs = m.load()
    baseline = read(HERE / "checks/display-core-v2.json")
    assert baseline["freeze"] == audit_result["freeze"]
    for name, token in baseline["code"].items():
        assert sha256((APP / "ocs_qa" / name).read_bytes()).hexdigest() == token
    output = io.StringIO(newline="")
    export = csv.writer(output, lineterminator="\n")
    export.writerow(["arm", "test_item", "answerable", "first_status", "replay_eligible",
                     "display_hold", "diagnostic", "provisional_correct_before_hold"])
    summaries = {}
    total = 0
    for arm, slot_map in runs.items():
        assert len(slot_map) == 80
        ids = set(slot_map)
        answerable = {key for key, row in slot_map.items() if row["answerable"]}
        eligible = {key for key,row in slot_map.items() if row["result"]["status"] in ("answered", "partial")}
        assert len(answerable)==64 and len(eligible)==baseline["november"][arm]["total"]
        held = {}
        prior = set()
        transitions = Counter()
        for key,row in sorted(slot_map.items()):
            result = row["result"]
            status = result["status"]
            if key in eligible:
                check = validate_response(result, result["sources"], result["resolved_query"])
                transitions[f"{status} -> {check['status']}"] += 1
                if check.get("error_code"):
                    held[key] = check["error_code"]
                    if grades[arm,key]["correct"] is True:
                        prior.add(key)
                else:
                    assert check["status"] == status
            export.writerow([arm, key, int(key in answerable), status, int(key in eligible),
                             int(key in held) if key in eligible else "NA", held.get(key,""),
                             int(key in prior) if key in held and key in answerable else "NA"])
        current=baseline["november"][arm]
        assert current["transitions"]==dict(transitions)
        assert len(prior)==current["withheld_previously_correct"]
        assert dict(Counter(held.values()))==current["diagnostics"]
        total+=len(eligible)
        summaries[arm]=dict(
            first_attempts=len(ids),answerable=len(answerable),displayed=len(eligible),
            displayed_answerable=len(answerable & eligible),
            displayed_unanswerable=len(eligible-answerable),
            withheld_answerable=len(answerable & set(held)),withheld_unanswerable=len(set(held)-answerable),
            withheld_previously_correct=len(prior), withheld=len(held))
        if arm=='B3':
            assert held == baseline["b3_reasons"]
            assert answerable-eligible == {"test-007","test-059"}
            assert all(slot_map[k]["result"]["status"]=="invalid_citation" for k in answerable-eligible)
            assert eligible-answerable == {"test-079","test-080"}
            assert all(slot_map[k]["result"]["status"]=="partial" for k in eligible-answerable)
            assert set(held)-answerable == {"test-079"}
            assert len(prior)==9 and len(held)==12
            summaries[arm].update(answerable_without_output=sorted(answerable-eligible),
                                  unanswerable_with_partial_output=sorted(eligible-answerable),
                                  unanswerable_held=sorted(set(held)-answerable))
    assert total==312 and len(summaries)==5
    return (dict(freeze=baseline["freeze"], counts=summaries, first_attempts=400, displayed=total,
                 use="Post-study check on surviving full and partial responses. No changes to first attempts or grades."),
            output.getvalue())


if __name__ == "__main__":
    data,rows = count_cases()
    for path,value in [(HERE/'checks/replay-population.json',json.dumps(data,indent=2)+'\n'),
                       (HERE/'tables/display-population.csv',rows)]:
        if path.exists() and path.read_text('utf-8-sig')!=value:
            raise RuntimeError(f"New output version needed for {path.name}")
        if not path.exists():
            path.write_text(value,encoding='utf-8',newline='\n')
    print(data["counts"]["B3"])
