"""Reduce local receipts to public evidence, without paths, keys, source passages or account IDs."""
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET
import json, shutil
from PIL import Image
HERE=Path(__file__).resolve().parent
QA=HERE.parents[2]/"project/qa_system"
WORK=QA/"runtime/midterm-20261212"
OUT=HERE.parent/"validation"
B=WORK/"browser"

def read(p):return json.loads(p.read_text(encoding="utf8"))
def save(name, data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")

tests=ET.parse(WORK/"regression.xml").getroot().find("testsuite")
assert all(tests.get(k)=="0" for k in ("failures","errors","skipped"))
actual=read(B/"live.json")
offline=read(B/"offline.json")
assert actual["passed"] and offline["passed"] and "扭矩测试仪精度" in offline["focus"]
ev=[json.loads(l) for l in (QA/"runtime/research/api_usage.jsonl").read_text(encoding="utf8").splitlines()]
calls=[e for e in ev if e["created_at"].startswith("2026-12-12T08:30:") and e["returned_model"]=="deepseek-v4-pro"]
assert len(calls)==2
save("software.json",{"full_regression":{"passed":int(tests.get("tests")), "seconds":float(tests.get("time")), "timestamp":tests.get("timestamp")},
                      "browser_offline":offline, "live_calls":len(calls), "live_tokens":sum(e["usage"]["total_tokens"] for e in calls),
                      "live_before_offline_tab":actual, "revision":"9dcd70e",
                      "notes":"Two extra Pro calls in live UI. Matched experiment separately logged. Final UI fixes checked offline against both recorded examples."})
save("demo_entry.json",dict(corpus_counts=offline["counts"],first_pdf_file_page=offline["first_pdf_file_page"],
     original_page_opened=offline["original_page_opened"],detail=offline["detail"],url="http://127.0.0.1:8501"))
for name in ["archive003","archive041","missing-result","choice-result","none-result"]:
    shutil.copy2(B/(name+".png"), HERE/"assets"/(name+".png"))
with Image.open(B/"choice.png") as im:
    im.crop((516,366,2095,748)).save(HERE/"assets/choice.png")
print(tests.get("tests"),offline["detail"])
