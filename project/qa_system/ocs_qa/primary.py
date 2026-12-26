"""Validate original first attempts without requiring today's code to equal the archived code."""
from hashlib import sha256
from pathlib import Path
import json
from .config import APP_ROOT
from .study import canonical_hash, load_questions
from .evaluation import retrieval_metrics

ARMS = {
    "B1": ("bm25", True, True), "B2": ("dense", True, True),
    "B3": ("hybrid", True, True), "A1": ("hybrid", False, True), "A2": ("hybrid", True, False)
}
HISTORICAL = APP_ROOT / "runtime/research/freezes/closing-v1"
RECEIPT = APP_ROOT.parents[1] / "outputs/research/closing-experiment/measured_results.json"
METADATA = ("split", "category", "answerable", "reference_answer", "required_facts",
            "requested_standard", "requested_edition", "edition_stratum", "expected_action")


def read_json(path):
    if not path.is_file():
        raise ValueError(f"缺少冻结材料或可信回执：{path.name}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate_primary(run_dir, freeze=None, receipt=None):
    """Use a separately retained receipt, never generate trust from the rows under test."""
    if (freeze is None) != (receipt is None):
        raise ValueError("请同时指定冻结目录及独立留存的首次回执。")
    freeze = Path(freeze or HISTORICAL)
    lock = read_json(Path(receipt or RECEIPT))
    manifest = read_json(freeze / "manifest.json")
    identity = canonical_hash(manifest)
    questions = load_questions(freeze / "questions.jsonl")
    if identity != lock.get("freeze_sha256") or canonical_hash(questions) != manifest.get("dataset_sha256"):
        raise ValueError("冻结题集或回执身份不一致。")
    tests = {q["question_id"]: q for q in questions if q["split"] == "test"}
    if (len(questions) != 100 or len({q["question_id"] for q in questions}) != 100 or
            len(tests) != 80 or sum(q["answerable"] for q in tests.values()) != 64 or
            set(manifest["configurations"]) != set(ARMS) or manifest["config"]["top_k"] != 5):
        raise ValueError("冻结题目、配额或配置不符合正式实验设计。")
    expected_hashes = lock.get("run_files_sha256", {})
    groups, hashes = {}, {}
    for arm, flags in ARMS.items():
        path = Path(run_dir) / f"{arm}.jsonl"
        config = dict(zip(("mode", "edition_filter", "evidence_check"), flags))
        if canonical_hash(manifest["configurations"][arm]) != canonical_hash(config):
            raise ValueError(f"{arm} 冻结开关有误。")
        raw = path.read_bytes()
        rows = [json.loads(line) for line in raw.decode("utf-8-sig").splitlines() if line.strip()]
        if len(rows) != 80 or {r.get("question_id") for r in rows} != set(tests):
            raise ValueError(f"{arm} 缺少、重复或混入非测试题。")
        for row in rows:
            qid = row["question_id"]
            prefix = f"{arm} / {qid}："
            if (type(row.get("attempt_id")) is not int or row.get("attempt_id") != 1
                    or row.get("configuration") != arm or row.get("freeze_sha256") != identity):
                raise ValueError(prefix + "首次尝试编号、配置名或冻结身份不符。")
            q, res = tests[qid], row["result"]
            if (q != row.get("question_snapshot") or canonical_hash(q) != canonical_hash(row["question_snapshot"])
                    or any(k not in row or row[k] != q[k] for k in METADATA)):
                raise ValueError(prefix + "题目或冻结版本不一致。")
            early_interruption = res.get("status") == "interrupted_error" and res.get("error_code") == "interrupted_outcome_unknown"
            if not early_interruption and (res.get("question") != q["question"] or
                    res.get("generation_enabled") is not True or
                    any(res.get(k) != v or type(res.get(k)) is not type(v) for k,v in config.items())):
                raise ValueError(prefix + "问题、检索模式或消融开关与冻结配置不符。")
            ranking = res.get("retrieved_sources")
            if ranking is None:
                # Pre-retrieval clarification (077/078) and recorded interruptions have no ranking.
                if (res.get("sources") or res.get("claims") or res.get("usage") or
                    not (early_interruption or res.get("status") in ("clarify_context","clarify_edition","api_error"))):
                    raise ValueError(prefix + "缺少门控前候选列表。")
                ranking = []
            if not isinstance(ranking, list) or len(ranking) > 5:
                raise ValueError(prefix + "门控前候选数量异常。")
            measured = retrieval_metrics(ranking, q["evidence_units"])
            if measured != row.get("metrics"):
                raise ValueError(prefix + "门控前复算的 Recall@5 或 MRR@5 与记录不一致。")
            row["metrics"] = measured
        hashes[path.name] = sha256(raw).hexdigest()
        if hashes[path.name] != expected_hashes.get(path.name):
            raise ValueError(f"{path.name} 与独立留存的首次结果摘要不一致。")
        groups[arm] = rows
    return groups, hashes, lock
