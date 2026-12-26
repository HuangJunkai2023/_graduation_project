"""Generate a private Chinese reading copy only after a complete single-student review."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'project/qa_system'))
from ocs_qa.primary import RECEIPT, read_json
from ocs_qa.student import DATA, Review, canonical_hash, checked, packet
from ocs_qa.study_run import summarize_scored

METRIC = {
    "answer_correctness": "完整正确",
    "citation_support": "引用支持",
    "wrong_edition_rate": "错版作答",
    "refusal_recall": "合理拒答或澄清",
    "false_refusal": "误拒答",
    "unsupported_answer_incidence": "无依据作答",
}
PAIRS = (
    ("RQ1", "B1", "recall_at_5"), ("RQ1", "B2", "recall_at_5"),
    ("RQ1", "B1", "answer_correctness"), ("RQ1", "B2", "answer_correctness"),
    ("RQ2", "A1", "wrong_edition_rate"), ("RQ3", "A2", "unsupported_answer_incidence"),
    ("RQ3", "A2", "refusal_recall"), ("RQ3", "A2", "false_refusal"),
)


def pct_delta(value):
    if value is None:
        return "不适用"
    return f"{100*value:+.2f}" if abs(value) >= .00005 else "0.00"


def ratio(item):
    n, d = item["numerator"], item["denominator"]
    checked(0 <= n <= d and (item["value"] == n/d if d else item["value"] is None),
            "评分分子与分母不一致。")
    return f"{n}/{d}（{n/d:.1%}）" if d else "无适用项"


def tables(initial, updated):
    lines = ["## 哪些成绩变了", "",
             "百分比按各自分母计算。差值为复核减初评，单位是百分点。错版、误拒答、无依据作答越低越好。",
             "", "| 配置 | 指标 | 初评 | 复核 | 差值 |", "|---|---|---:|---:|---:|"]
    for mode in ("B3","B1","B2","A1","A2"):
        for key, title in METRIC.items():
            a,b = (r["configurations"][mode][key] for r in (initial, updated))
            checked(a["denominator"] == b["denominator"], "首次运行或评分分母发生变化。")
            delta = pct_delta(b["value"]-a["value"] if a["denominator"] else None)
            lines.append(f"| {mode} | {title} | {ratio(a)} | {ratio(b)} | {delta} |")
    lines += ["", "## 三项研究问题", "",
              "以下为配置差值，均用 B3 减去对照组，单位为百分点。前五命中由原始检索位置计算，改判不会改变命中。",
              "区间按 50 个题组配对重采样 2,000 次，随机种子 3801。区间只反映该题库中题组抽样的不确定性。",
              "", "| 问题 | 配对 | 指标 | 初评差 | 复核差 | 复核后 95% 区间 | 有效重采样 |",
              "|---|---|---|---:|---:|---:|---:|"]
    for rq,other,key in PAIRS:
        a,b = (r["analysis"]["paired_comparisons"][f"B3_minus_{other}"][key] for r in (initial,updated))
        left,right = (updated["configurations"][arm][key]["value"] for arm in ("B3", other))
        checked(abs((left-right)-b["absolute_difference"]) < 1e-10, "配对差与配置表不一致。")
        if key == "recall_at_5":
            checked(a == b, "冻结检索结果发生变化。")
        bounds = b["ci_95"]
        interval = " 至 ".join(map(pct_delta,bounds)) if bounds else "不适用"
        lines.append(f"| {rq} | B3 − {other} | {METRIC.get(key, '前五命中')} | "
                     f"{pct_delta(a['absolute_difference'])} | {pct_delta(b['absolute_difference'])} | "
                     f"{interval} | {b['valid_replicates']} |")
    return lines


def export(review):
    checked(review.complete, "未完成全部题目、争议及盲评，不能生成复核摘要。")
    folder = review.compare()
    original = read_json(RECEIPT)
    current = read_json(folder/"scores.json")
    delta = read_json(folder/"differences.json")
    checked(current["status"] == "student_posthoc_review" and current["review_methods"] == {"human":296}
            and current["grades_sha256"] == canonical_hash(review.grades)
            and current["freeze_sha256"] == original["freeze_sha256"] == review.p.freeze
            and current["run_files_sha256"] == original["run_files_sha256"]
            and delta["fingerprint"] == folder.name and delta["status"] == review.status()
            and delta["compared_slots"] == 400 and delta["compared_records"] == 296,
            "来源、盲号或快照身份不符。")
    # Cross-check even if scores.json was computed by an earlier session.
    with TemporaryDirectory(dir=folder) as tmp:
        recomputed = summarize_scored(DATA/"results", review.gfile, Path(tmp)/"control.json", manual=True)
        checked(recomputed == current, "本人评分重新汇总后与已有结果不一致，已停止。")
    analysis = current["analysis"]
    checked([analysis[k] for k in ("groups","questions","seed","replicates","resampling_unit")]
            == [50,80,3801,2000,"group_id"], "重采样设置发生变化。")
    st = delta["status"]
    changed = delta["changed_records"]
    questions = sorted({r["question_id"] for r in changed})
    check = delta["changed_passage_ids"]
    passages = f"其中 {len(check)} 项判断变化" if check is not None else "尚未完成，不能推算改判总量"
    repeat = delta["repeat_summary"]
    self_note = (f"延后自查完成 {repeat['compared_records']}/20 条，其中 {len(repeat['changed_records'])} 条判定变化。"
                 if repeat else "尚无延后自查记录。")
    lines = ["# 本人复核摘要", "",
             "本表记录单人事后复核。制题与初评由同一助手参与，本人接触过原结果。没有第二位独立读者。",
             "初评与本次复核共用同一批首次运行。恢复响应、补充问法和固定段落诊断另计。", "",
             f"100 题均已核对或裁定，其中 {st['retained_disputes']} 题有争议，保留局限后按原规则评分。",
             f"共评 296 条回答、534 条主张，覆盖 400 个首次槽位。{len(changed)} 条评分发生变化，"
             f"涉及 {len(questions)} 道题及 {delta['changed_slots']} 个槽位。",
             f"另有 {len(delta['diagnostic_changes'])} 条问题分类变化、"
             f"{len(delta['not_applicable_encoding'])} 条不适用字段格式差异。三类可重叠，不相加。",
             f"开发段落已核 {st['passages']}/152，{passages}。不重新调参。{self_note}", "",
             "涉及实际改判的题号为 " + ("、".join(questions) if questions else "无") + "。", "",
             *tables(original, current), "",
             "## 定稿前核对", "",
             "1. 逐项对照 differences.json 与本人保存的原文依据。单人重看不能估计独立评分一致率。",
             "2. 以 scores.json 的分类分母核对图表、成功与失败案例、口头讲稿及录音。保留初评，写清两套判断的差异。",
             "3. 若两组错版率均为零，需说明可搜索版本覆盖，不能据此证明过滤有效。门控少调用模型也不能证明回答更可靠。",
             "", f"冻结标识 `{review.p.freeze}`", "", f"复核批次 `{folder.name}`", ""]
    body = "\n".join(lines)
    target = folder/"本人复核摘要.md"
    if target.exists():
        checked(target.read_text(encoding="utf8") == body, "已有复核摘要不同，已保留原文件。")
    else:
        with target.open("x",encoding="utf8",newline="\n") as fp:
            fp.write(body)
    return target


if __name__ == "__main__":
    print(export(Review(packet())))
