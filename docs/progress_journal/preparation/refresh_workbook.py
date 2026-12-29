"""Synchronise the offline reference panels with journal files. Does not touch personal notes."""
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
JOURNAL = BASE.parent
book = BASE / "Journal_Workbook.html"
source = book.read_text(encoding="utf8")
start = source.index("const data=") + len("const data=")
data, consumed = json.JSONDecoder().raw_decode(source[start:])
titles = re.findall(r"^## (.+)$", (JOURNAL/"WEEK_15.md").read_text(encoding="utf8"), re.M)
assert len(titles) == 7 and set(data) == set(map(str, range(15, 25)))
for week, info in data.items():
    path = JOURNAL/f"WEEK_{week}.md" if week in ("15", "16", "17") else BASE/f"Week_{week}.md"
    sections = re.split(r"^## ", path.read_text(encoding="utf8"), flags=re.M)[1:]
    blocks = [part.strip().split("\n", 1) for part in sections]
    assert [block[0] for block in blocks] == titles and all(block[1].strip() for block in blocks)
    info["blocks"] = [[heading, body.strip()] for heading, body in blocks]
payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
updated = source[:start] + payload + source[start+consumed:]
if updated != source:
    book.write_text(updated, encoding="utf8", newline="\n")
print("Reference text synchronised for 10 weeks.")
