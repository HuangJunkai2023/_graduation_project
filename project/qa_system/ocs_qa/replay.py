"""Display a local, verified example from the matched-input audit without calling a model."""
from hashlib import sha256
import json
from pathlib import Path
from .config import APP_ROOT
from .grounding import build_prompt, validate_archive_response

CASES = {"test-003": "紧固力矩试验", "test-041": "仪器精度", "test-069": "现场故障次数"}
MODELS = ("deepseek-v4-pro", "deepseek-flash")


def load_example(case, model, root=APP_ROOT):
    if case not in CASES or model not in MODELS:
        raise ValueError("未登记的回放样例。")
    study = Path(root).parents[1] / "outputs/midterm-v2/research"
    summary = json.loads((study/"paired_result.json").read_text(encoding="utf8"))
    plan = json.loads((study/"paired_plan.json").read_text(encoding="utf8"))
    record = next(x for x in summary["rows"] if x["id"] == case and x["model"] == model)
    data = Path(root)/"runtime"
    raw = (data/"midterm-20261212/paired"/f"{case}-{model}.json").read_bytes()
    b3 = (data/"research/results/B3.jsonl").read_bytes()
    if sha256(raw).hexdigest() != record["record_sha256"] or sha256(b3).hexdigest() != plan["input"]:
        raise ValueError("回放文件与锁定记录不一致。")
    saved = json.loads(raw)
    row = next(r for r in map(json.loads,b3.splitlines()) if r["question_id"] == case)["result"]
    prompt = build_prompt(row["question"], row["resolved_query"], row["sources"])
    checked = validate_archive_response(saved["response"], row["sources"])
    if (saved["prompt_sha256"] != sha256(prompt.encode()).hexdigest()
            or saved["prompt_sha256"] != plan["prompts"][case]
            or saved["event"]["returned_model"] != model or checked["status"] != record["status"]):
        raise ValueError("无法复算此例的输入或引用状态。")
    return {k:row[k] for k in ("question","resolved_query","sources","retrieved_sources","mode")} | checked | {
        "returned_model": model, "replay": True, "timings":{"total_ms":saved["event"]["elapsed_ms"]}}

