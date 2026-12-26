"""One student's post-hoc review, isolated from the original grades and frozen files."""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json

from .config import APP_ROOT
from .primary import HISTORICAL, read_json, validate_primary
from .study import (blind_rows, canonical_hash, load_questions, save_review, save_grade,
                    save_passage_label, utc_now, _atomic_jsonl)

DATA = HISTORICAL.parents[1]
LABELS = DATA / "calibration/closing-v2"
LABEL_HASH = "465442a8c2e8f92a1ff77c1cb6c8a19dd6bdff3e9783c4cd64ef2708127d439b"
PILOT = (8, 41, 50, 51, 59)
REPEAT = (3,4,5,7,8,19,21,24,28,35,41,45,50,51,53,59,61,65,72,79)
FIELDS = ("correct", "claim_support", "false_refusal", "justified_refusal", "wrong_edition", "failure_type")
STOPS = {"clarify_context", "missing_edition", "clarify_edition", "insufficient_evidence"}


def unmarked(row):
    return {k: v for k, v in row.items()
            if not k.startswith("review") and k not in {"source_review_note", "modes", "relevant", "proposed_relevant"}}


def checked(condition, message):
    if not condition:
        raise ValueError(message)


def batch_ids(questions, tasks):
    """Greedy balancing uses group, number of output records and claims only."""
    by_q = defaultdict(list)
    for t in tasks:
        by_q[t["question_id"]].append(t)
    pilot = [f"test-{i:03d}" for i in PILOT]
    groups = defaultdict(list)
    for q in questions:
        if q["split"] == "test" and q["question_id"] not in pilot:
            groups[q["group_id"]].append(q["question_id"])

    def cost(ids):
        return sum(5 + sum(2 + len(t['result']['claims']) for t in by_q[qid]) for qid in ids)

    buckets = [[], [], []]
    for k in sorted(groups, key=lambda k: (-cost(groups[k]), k)):
        min(buckets, key=cost).extend(groups[k])
    return {"pilot": pilot, "W18": buckets[0], "W19": buckets[1], "W20": buckets[2],
            "dev": [q["question_id"] for q in questions if q["split"] == "dev"]}


def workload(batches, tasks, labels):
    table = {}
    for key, ids in batches.items():
        part = [t for t in tasks if t["question_id"] in ids]
        table[key] = dict(questions=len(ids), grades=len(part),
                          claims=sum(len(t["result"]["claims"]) for t in part),
                          passages=sum(l["question_id"] in ids for l in labels))
    return table


@dataclass
class Packet:
    freeze: str
    questions: list
    tasks: list
    labels: list
    docs: dict
    batches: dict
    local: Path

    @property
    def table(self):
        return workload(self.batches, self.tasks, self.labels)


def packet():
    """Read only verified inputs. The work queue does not read any original grades."""
    groups, _, receipt = validate_primary(DATA / "results")
    identity = receipt["freeze_sha256"]
    questions = load_questions(HISTORICAL / "questions.jsonl")
    tasks = blind_rows({f"{k}.jsonl": rows for k, rows in groups.items()})
    labels = load_questions(LABELS / "passage_labels.jsonl")
    selected = read_json(LABELS / "selected.json")
    manifest = read_json(HISTORICAL / "manifest.json")
    checked(canonical_hash(selected) == manifest["calibration_sha256"] and
            selected == read_json(HISTORICAL / "calibration.json") and
            canonical_hash(labels) == read_json(LABELS / "selected.selection.json")["reviewed_labels_sha256"]
            == LABEL_HASH, "开发候选标签或校准文件不匹配，已暂停。")
    dev = {q["question_id"] for q in questions if q["split"] == "dev"}
    checked(len(labels) == len({l["label_id"] for l in labels}) == 152
            and all(l["question_id"] in dev for l in labels), "候选段落身份错误。")
    docs = {s["document_id"]: s["document"] for t in tasks for s in t["result"]["sources"]}
    docs.update({l["source"]["document_id"]: l["source"]["document"] for l in labels})
    for doc_id, info in docs.items():
        checked(sha256(Path(info["path"]).read_bytes()).hexdigest() == doc_id, "原文与冻结清单不一致。")
    checked(all(u["document_id"] in docs for q in questions for u in q["evidence_units"]), "缺少题目原件。")
    checked(len(tasks) == len({t["blind_id"] for t in tasks}) == 296 and
            sum(len(t["result"]["claims"]) for t in tasks) == 534, "盲评工作量不符。")
    for task in tasks:
        task["question_snapshot"] = unmarked(task["question_snapshot"])
    return Packet(identity, list(map(unmarked, questions)), tasks, list(map(unmarked, labels)), docs,
                  batch_ids(questions, tasks), APP_ROOT / "runtime/midterm-review/student" / identity)


def repeat_tasks(p):
    """An optional delayed self-check on the pre-existing 20 B3 stress cases."""
    return [t for t in p.tasks if int(t["question_id"].split("-")[-1]) in REPEAT and
            any(x["run_file"] == "B3.jsonl" for x in t["run_slots"])]


def _verify_identity(row, reason):
    checked(row.get("review_method") == "human" and row.get("reviewed_at") and
            str(row.get("reviewer") or "").strip() and str(row.get(reason) or "").strip(),
            "本人复核缺少有效姓名、时间或原文核对理由。")


def progress_rows(path, originals, key, reason):
    if not path.exists():
        checked(not path.with_suffix(".reviews.jsonl").exists(), "缺少工作副本，保留事件文件以便检查。")
        return [dict(row, review_status="unreviewed") for row in originals]
    rows = load_questions(path)
    checked(canonical_hash([unmarked(r) for r in rows]) == canonical_hash(originals),
            "工作副本内容发生变化，不能更改冻结题目或开发候选。")
    events = {e[key]: e for e in load_questions(path.with_suffix(".reviews.jsonl"))}
    for row in rows:
        if row["review_status"] == "unreviewed":
            checked(row[key] not in events and row.get("relevant") is None, "尚未判断的项出现旧标签。")
            continue
        _verify_identity(row, reason)
        if key == "label_id":
            checked(type(row.get("relevant")) is bool and row["review_status"] == "approved", "段落标签无效。")
        checked(events.get(row[key], {}).get("after_sha256") == canonical_hash(row), "找不到匹配的逐项审核事件。")
    return rows


def applicable_fields(question):
    answerable = question["answerable"]
    return {"correct": answerable, "false_refusal": answerable,
            "justified_refusal": not answerable, "wrong_edition": bool(question["requested_edition"])}


def valid_decision(t, g):
    q, res = t["question_snapshot"], t["result"]
    checked(g["question_id"] == t["question_id"] and g["run_slots"] == t["run_slots"], "评分映射与原始回答不符。")
    checked(len(g["claim_support"]) == len(res["claims"]) and all(type(b) is bool for b in g["claim_support"]),
            "需要判断每条主张。")
    checked(all(type(g.get(k)) is bool if applicable else g.get(k) is None
                for k, applicable in applicable_fields(q).items()),
            "评分与题目类型不一致。")
    checked(not g["correct"] or (not g["wrong_edition"] and not g["false_refusal"]
            and res["status"] in ("answered", "partial")), "完整正确与版本或回答状态矛盾。")
    checked(not (g["justified_refusal"] or g["false_refusal"]) or res["status"] in STOPS,
            "接口、格式、引用错误不能计作拒答。")
    checked(not g["wrong_edition"] or res["status"] in ("answered", "partial"), "未回答的槽位不能计为错版作答。")
    checked(bool(g.get("failure_type")), "请填写主要问题。")


def grade_differences(tasks, before, after, *, legacy=False, partial=False):
    """Compare applicable decisions. Leave historical records and diagnostic codes intact."""
    def indexed(rows):
        index = {r["blind_id"]: r for r in rows}
        checked(len(index) == len(rows), "评分比较中存在重复盲号。")
        return index

    source, prior, new = map(indexed, (tasks, before, after))
    checked(source.keys() == prior.keys() and new.keys() <= source.keys() and
            (partial or new.keys() == source.keys()), "评分比较缺项或含未知盲号。")
    outcome, diagnosis, encoding = [], [], []
    for uid, g in new.items():
        t, a = source[uid], prior[uid]
        valid_decision(t, g)
        row = dict(blind_id=uid, question_id=t["question_id"], mapped_slots=len(t["run_slots"]))
        normalized = dict(a)
        for key, applicable in applicable_fields(t["question_snapshot"]).items():
            if legacy and not applicable and a[key] is False and key in ("false_refusal", "wrong_edition"):
                normalized[key] = None
        valid_decision(t, normalized)
        for dest, left, right, keys in (
                (outcome, normalized, g, FIELDS[:-1]),
                (diagnosis, a, g, ("failure_type",)),
                (encoding, a, normalized, ("false_refusal", "wrong_edition"))):
            delta = {k: [left[k], right[k]] for k in keys if left[k] != right[k]}
            if delta:
                dest.append(dict(row, changed=delta))
    return dict(changed_records=outcome, diagnostic_changes=diagnosis, not_applicable_encoding=encoding,
                compared_records=len(new), compared_slots=sum(len(g["run_slots"]) for g in after),
                changed_slots=sum(row["mapped_slots"] for row in outcome))


def grade_rows(path, tasks):
    grades = load_questions(path)
    by_id = {t["blind_id"]: t for t in tasks}
    events = {e["blind_id"]: e for e in load_questions(path.with_suffix(".events.jsonl"))}
    checked(len(grades) == len(events) == len({g["blind_id"] for g in grades}), "评分事件缺失或有重复项。")
    for g in grades:
        _verify_identity(g, "reason")
        blind = g["blind_id"]
        checked(blind in by_id and canonical_hash(g) == canonical_hash(events.get(blind)), "评分身份或事件不符。")
        valid_decision(by_id[blind], g)
    return grades


def event(path, row):
    from .protection import writable
    writable(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(row, ensure_ascii=False) + "\n")


class Review:
    """Do not create 'human' records on opening, refreshing, or cancelling the page."""
    def __init__(self, p):
        self.p, self.root = p, p.local
        self.qfile = self.root / "references.jsonl"
        self.lfile = self.root / "passages.jsonl"
        self.gfile = self.root / "manual.jsonl"
        self.second = self.root / "self-repeat.jsonl"
        self.disputes = self.root / "adjudication.jsonl"
        self.questions = progress_rows(self.qfile, p.questions, "question_id", "review_notes")
        self.labels = progress_rows(self.lfile, p.labels, "label_id", "review_reason")
        self.grades = grade_rows(self.gfile, p.tasks)
        self.repeats = grade_rows(self.second, repeat_tasks(p))
        self.resolved = {}
        for e in load_questions(self.disputes):
            _verify_identity(e, "reason")
            checked(e["freeze"] == p.freeze, "争议记录与研究版本不符。")
            self.resolved[e["question_id"]] = e
        self.ready = {q["question_id"] for q in self.questions if q["review_status"] == "approved" or
                      (q["review_status"] == "needs_revision" and
                       self.resolved.get(q["question_id"], {}).get("reference") == canonical_hash(q))}
        self.pending = {q["question_id"] for q in self.questions if q["review_status"] == "needs_revision"} - self.ready
        self.done = {g["blind_id"] for g in self.grades}
        self.people = {row["reviewer"].strip() for row in [*self.questions, *self.labels, *self.grades,
                       *self.repeats, *self.resolved.values()] if row.get("reviewer")}
        checked(len(self.people) <= 1, "该批次要求同一位学生自查。请检查姓名及记录来源。")
        self.elapsed = load_questions(self.root / "time.jsonl")

    @property
    def complete(self):
        return len(self.ready) == len(self.p.questions) and len(self.done) == len(self.p.tasks) and not self.pending

    def status(self):
        return dict(freeze=self.p.freeze, questions=len(self.ready), unresolved=len(self.pending),
                    retained_disputes=sum(q["review_status"] == "needs_revision" for q in self.questions) - len(self.pending),
                    grades=len(self.done), claims=sum(len(g["claim_support"]) for g in self.grades),
                    slots=sum(len(g["run_slots"]) for g in self.grades),
                    passages=sum(l["review_status"] == "approved" for l in self.labels),
                    delayed_self_check=len(self.repeats), primary_ready=self.complete,
                    minutes_on_saved_items=round(sum(e["seconds"] for e in self.elapsed)/60, 1))

    def record(self, stage, uid, name, reason, value, seconds=0):
        name, reason = name.strip(), reason.strip()
        checked(name and reason, "请先填写本人姓名与判定理由。")
        checked(not self.people or name in self.people, "请使用与本批次一致的本人姓名。")
        checked(isinstance(seconds, (int, float)) and 0 <= seconds < 86400, "用时无效，请重新打开项目。")
        if stage == "reference":
            checked(uid in {q["question_id"] for q in self.questions} and value in ("approved", "needs_revision"),
                    "题号或审核决定无效。")
            if not self.qfile.exists():
                _atomic_jsonl(self.qfile, self.questions)
            row = save_review(self.qfile, uid, reviewer=name, status=value, notes=reason)
        elif stage == "resolve":
            checked(uid in self.pending and value == "retain", "请先记录争议，再单独裁定。")
            q = next(q for q in self.questions if q["question_id"] == uid)
            row = dict(question_id=uid, freeze=self.p.freeze, reference=canonical_hash(q),
                       reviewer=name, review_method="human", reviewed_at=utc_now(), reason=reason,
                       decision="retain_frozen_rubric_with_limitation")
            event(self.disputes, row)
        elif stage == "passage":
            label = next((r for r in self.labels if r["label_id"] == uid), None)
            checked(label and label["question_id"] in self.ready, "请先核对该开发题。")
            if not self.lfile.exists():
                _atomic_jsonl(self.lfile, self.labels)
            row = save_passage_label(self.lfile, uid, reviewer=name, notes=reason, relevant=value)
        else:
            checked(stage in ("grade", "repeat"), "未知复核阶段。")
            if stage == "repeat":
                checked(self.complete, "请先完成首轮。")
            tasks = self.p.tasks if stage == "grade" else repeat_tasks(self.p)
            task = next((t for t in tasks if t["blind_id"] == uid), None)
            checked(task and task["question_id"] in self.ready, "请先核对题目并裁定争议。")
            checked(set(value) == set(FIELDS), "判分字段不完整。")
            valid_decision(task, {**value, "question_id": task["question_id"], "run_slots": task["run_slots"]})
            row = save_grade(self.gfile if stage == "grade" else self.second, task, reviewer=name,
                             reason=reason, **value)
        event(self.root / "time.jsonl", dict(stage=stage, uid=uid, reviewed_at=row["reviewed_at"],
                                             seconds=round(seconds, 1), decision=canonical_hash(row)))
        return row

    def compare(self):
        """Expose differences only once all first-pass decisions are in place."""
        from .study_run import summarize_scored
        from .primary import RECEIPT
        checked(self.complete, "请先完成全部题目裁定及 296 条重评。")
        original = load_questions(DATA / "scoring/grades.jsonl")
        receipt = read_json(RECEIPT)
        checked(canonical_hash(original) == receipt["grades_sha256"], "原始评分身份不符。")
        delta = grade_differences(self.p.tasks, original, self.grades, legacy=True)
        repeated = (grade_differences(self.p.tasks, self.grades, self.repeats, partial=True)
                    if self.repeats else None)
        state = canonical_hash(["student-comparison-v2", self.questions, self.grades,
                                self.labels, self.repeats, self.resolved])
        folder = self.root / "comparisons" / state
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / "scores.json"
        if not target.exists():
            summarize_scored(DATA / "results", self.gfile, target, manual=True)
        scores = read_json(target)
        checked(scores["grades_sha256"] == canonical_hash(self.grades) and scores["freeze_sha256"] == self.p.freeze,
                "重评摘要与当前批次不符。")
        label_changes = None
        if self.status()["passages"] == len(self.labels):
            old = load_questions(LABELS / "passage_labels.jsonl")
            checked(canonical_hash(old) == LABEL_HASH, "开发候选身份变化。")
            label_changes = [b["label_id"] for a, b in zip(old, self.labels) if a["relevant"] != b["relevant"]]

        comparison = dict(status=self.status(), fingerprint=state,
                          method="Single-student retrospective check. Neither independent nor an agreement study.",
                          comparison_rule="Applicable decisions and individual claim support only. Diagnostic codes and legacy false/null encoding are listed separately.",
                          **delta, repeated_self_check=repeated["changed_records"] if repeated else None,
                          repeat_summary=repeated,
                          changed_passage_ids=label_changes,
                          effects={k: {metric: {"initial": receipt["configurations"][k][metric],
                                               "student": group[metric]}
                                       for metric in ["answer_correctness", "citation_support", "wrong_edition_rate",
                                                      "refusal_recall", "false_refusal", "unsupported_answer_incidence"]}
                                   for k, group in scores["configurations"].items()})
        output = folder / "differences.json"
        if not output.exists():
            with output.open("x", encoding="utf-8") as fp:
                json.dump(comparison, fp, ensure_ascii=False, indent=2)
        checked(read_json(output) == comparison, "差异汇总与原始核查记录不一致。")
        return folder


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=("status", "compare", "plan"), nargs="?", default="status")
    action = ap.parse_args().action
    p = packet()
    current = Review(p)
    if action == "compare":
        print(current.compare())
    else:
        print(json.dumps(dict(work=p.table, ids=p.batches) if action == "plan" else current.status(),
                         indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
