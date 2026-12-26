"""Retain the first pass and test the later quantity guard on the same saved responses."""
import sys
import json
from collections import Counter
from design import PRIVATE, HERE, ROOT, APP, SOURCE
from supplement import PLAN, SUMMARY, read, hashed, once, Index, require

sys.path.insert(0,str(ROOT/"outputs/midterm-2027-01-04/source"))
from grading_audit import m
from ocs_qa.grounding import validate_response
from ocs_qa.reader import check_for_display
from ocs_qa.study import load_questions

# These judgments reflect assistant inspection on 26 Dec. Never import them as human grades.
NOTES = {
    "G1S": ("responsive", "Correct component and inclusive bound in the named paragraph."),
    "G1I": ("other_device", "Supplies the other device's bound. The earlier object guard already held the draft."),
    "G2S": ("responsive", "States the required manufacturing length and its lower bound."),
    "G2I": ("model_refusal", "The adjacent bending clause was absent and the model declined."),
    "G3S": ("responsive", "Refers to the specified vibration and fatigue condition."),
    "G3I": ("model_refusal", "No thermal-cycle result was present and the model declined."),
    "G4S": ("responsive", "The specimen length and the named measurement method agree with the passage."),
    "G4I": ("wrong_dimension", "The draft gave length when asked for mass. Its missing field acknowledged that gap."),
}


def control_rows():
    db = Index()
    study = read(SUMMARY)
    require(study["plan_sha256"] == hashed(PLAN), "Plan drift")
    for r in read(PLAN)["gate"]:
        key = r["id"]
        file = PRIVATE / "receipts" / f"{key}-chat.json"
        require(hashed(file) == study["raw_sha256"][file.stem], "Wrong raw response")
        row = db.lookup(r["source"],r["doc"])
        sources = [{k:v for k,v in row.items() if k not in ("vector","vector_identity")} | {"source":1}]
        draft = read(file)["response"]
        yield key, r["query"], sources, draft


def main():
    diagnostics = {}
    for key, q, sources, data in control_rows():
        initial = next(x for x in read(SUMMARY)["evidence"] if x["id"] == key)
        before = validate_response(data,sources,q)
        require(before["status"] == initial["display"], "Initial display mismatch")
        after = check_for_display(data,sources,q)
        diagnostics[key] = dict(original=before["status"], revised=after["status"],
                                reason=after.get("error_code"), observation=NOTES[key][0], basis=NOTES[key][1])
    require(diagnostics["G4I"]["reason"] == "requested_dimension", "The wrong dimension was displayed")
    require(all(diagnostics[f"G{i}S"]["revised"] == "answered" for i in range(1,5)), "Sufficient draft withheld")
    _, _, runs = m.load()
    deltas = []
    population = Counter()

    def compare(arm, key, data):
        result = runs[arm if arm in runs else "B3"][key]["result"]
        src, query = result["sources"], result["resolved_query"]
        before = validate_response(data,src,query)
        after = check_for_display(data,src,query)
        population[arm] += 1
        if before["status"] != after["status"]:
            deltas.append([arm, key, before["status"], after["status"], after.get("error_code")])

    for arm, rows in runs.items():
        for key, row in rows.items():
            if row["result"]["status"] in ("answered","partial"):
                compare(arm, key, row["result"])
    for case in read(SOURCE/"paired_result.json")["rows"]:
        k, model = case["id"], case["model"]
        file = APP / "runtime/midterm-20261212/paired" / f"{k}-{model}.json"
        require(hashed(file) == case["record_sha256"], "December draft drift")
        compare(model, k, read(file)["response"])
    record = dict(status="post_hoc_regression_only", reviewer="Codex", review_method="assistant_source_review",
                  reader_sha256=hashed(APP/"ocs_qa/reader.py"), previous=hashed(SUMMARY),
                  controls=diagnostics, prior_population=dict(population), prior_status_changes=deltas)
    original=HERE/"checks/after-display-fix.json"
    first=read(original)
    if first["reader_sha256"] == record["reader_sha256"]:
        require(first==record,"Display check mismatch")
    else:
        # Preserve the initial mass safeguard trial and record this broader check separately.
        record["previous_check_sha256"]=hashed(original)
        later=HERE/"checks/display-extended.json"
        if read(later)["reader_sha256"] == record["reader_sha256"]:
            require(read(later)==record,"Extended check mismatch")
        else:
            record["previous_check_sha256"]=hashed(later)
            record["quantities_sha256"]=hashed(APP/"ocs_qa/quantities.py")
            once(HERE/"checks/display-final.json", record)
    print(population, deltas[:12])


if __name__ == "__main__":
    main()
