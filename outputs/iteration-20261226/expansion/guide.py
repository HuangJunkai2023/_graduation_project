"""Build one offline Chinese guide using actual Flash tables and deck captures."""
from base64 import b64encode
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import re

from handouts import questions

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "打开结题手册.html"
PATHS = {
    "SCHOOL": "school",
    "PORTFOLIO": "../portfolio",
    "EARLY": "../tables",
}
PACKAGE_PATHS = {"SCHOOL": "school", "PORTFOLIO": "support/portfolio", "EARLY": "support/earlier"}
MEDIA = {
    "003": ("Midterm", "003.png"),
    "041": ("Viva", "0c524f0e5cf84bad.png"),
}


def payload():
    sets = {"original": {}, "transfer": {}}
    with (ROOT/"tables/slots.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["batch"] not in {"core", "controls", "transfer"}:
                continue
            block = sets["transfer" if row["batch"] == "transfer" else "original"]
            pair = block.setdefault(row["question_id"], {})
            arm = row["arm"]
            if arm in pair or row["rep"] != "1":
                raise ValueError("Expected a single observation per item and arm")
            point = {k: row[k] for k in ("action", "action_target", "category", "grade", "status")}
            for col in ("answerable", "display", "sent_wrong", "unsupported"):
                point[col] = {"True": True, "False": False, "": None}[row[col]]
            for col in ("claims", "supported", "recall", "correct", "generous", "action_ok", "false_refusal"):
                if row[col] and not float(row[col]).is_integer():
                    raise ValueError("Non-binary measure in item grid")
                point[col] = int(float(row[col])) if row[col] else None
            pair[arm] = point
    orig, new = sets.values()
    if (len(orig), len(new)) != (80, 40) or any(
        set(a) != {"B3", "D0", "B1", "B2", "A1", "A2"} for a in orig.values()
    ) or any(set(a) != {"B3", "D0"} for a in new.values()):
        raise ValueError("Guide expects the two complete populations")
    earlier = {}
    keys = ("arm","question_answer_key","claim_list_key","ordered_evidence_key","status","grade_key")
    with (ROOT/"lineage/november.csv").open(encoding="utf-8-sig",newline="") as handle:
        for entry in csv.DictReader(handle):
            earlier.setdefault(entry["question_id"],[]).append([entry[k] for k in keys])
    if len(earlier)!=80 or any(len(t)!=5 for t in earlier.values()):
        raise ValueError("Missing first-attempt groups")
    qa = questions()
    pairs = json.loads((ROOT/"tables/summary.json").read_text(encoding="utf-8"))["paired"]
    if len(qa) != 36 or len(pairs) != 34:
        raise ValueError("Guide scope mismatch")
    return json.dumps(dict(sets=sets, questions=qa, pairs=pairs, earlier=earlier), ensure_ascii=False,
                      separators=(",", ":")).replace("<", r"\u003c")


def generate():
    text = (ROOT/"guide.html.in").read_text(encoding="utf-8").replace("__DATA__", payload())
    for key, path in PATHS.items():
        text = text.replace("__"+key+"__", path)
    for number, (deck, name) in MEDIA.items():
        with ZipFile(ROOT / f"defense/OCS_{deck}_Flash_EN.pptx") as src:
            data = src.read("ppt/media/"+name)
            if not data.startswith(b"\x89PNG\r\n"):
                raise ValueError(name)
            text = text.replace("__SHOT"+number+"__", "data:image/png;base64,"+b64encode(data).decode("ascii"))
    if re.search(r"__[A-Z0-9]+__", text):
        raise ValueError("Unexpanded token")
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(OUT.name, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    generate()
