"""Student review only. Do not import AI grades, modify the freeze or send documents."""
import sys
from pathlib import Path
from hashlib import sha256
import re
import streamlit as st
import pymupdf
from docx import Document

HERE=Path(__file__).resolve().parent
import threading
import time

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]/'project/qa_system'))
from ocs_qa.student import Review, packet, repeat_tasks
from ocs_qa.study import canonical_hash
from review_report import export as export_report


PROBLEMS = {
    "none": "没有发现问题", "incomplete_answer": "必要事实不全", "incomplete": "其他不完整情况",
    "invalid_citation": "引用无效", "unsupported_claim": "主张缺少所引原文支持",
    "retrieval_miss": "未检出所需材料", "answer_mismatch": "答非所问",
    "clarification_miss": "缺少必要澄清", "clarification_failure": "澄清内容不恰当",
    "wrong_edition": "使用非请求版本", "false_refusal": "误拒答或不必要澄清", "other": "其他问题",
}


@st.cache_resource
def material():
    return packet(), threading.RLock()


def panel(units,docs,uid):
    if not units:
        st.info('没有列出的证据。对缺版、歧义或库外问题，请检查原问题和语料范围。')
        return
    names=[f"{s.get('source',i+1)} · {docs[s['document_id']]['name']} · {s['location']}" for i,s in enumerate(units)]
    n=st.selectbox('原文位置',range(len(units)),format_func=lambda i:names[i],key='src'+uid)
    s=units[n]
    path=Path(docs[s['document_id']]['path'])
    st.code(str(path), language=None, wrap_lines=True)
    with st.expander('查看对应抽取文本'):
        st.text(s.get('text') or s.get('quote'))
    if sha256(path.read_bytes()).hexdigest()!=s['document_id']:
        st.error('原文指纹已变化，暂停本项。')
        st.stop()
    loc=s['location']
    if path.suffix.lower()=='.pdf':
        index=int(re.fullmatch('PDF第([0-9]+)页',loc)[1])-1
        with pymupdf.open(path) as pdf:
            page=pdf[index]
            st.image(page.get_pixmap(matrix=pymupdf.Matrix(2,2)).tobytes('png'),width='stretch')
    else:
        doc=Document(path)
        nums=[int(x) for x in re.findall('[0-9]+',loc)]
        if loc.startswith('段落'):
            st.text(doc.paragraphs[nums[0]-1].text)
        else:
            st.table([[c.text for c in doc.tables[nums[0]-1].rows[nums[1]-1].cells]])
        st.caption('请打开上方 DOCX 核对上下文与原始格式。')


BATCH = {"pilot": "先练 5 题", "W18": "第 18 周 · 24 题", "W19": "第 19 周 · 25 题",
         "W20": "第 20 周 · 26 题", "dev": "开发集 · 20 题", "all": "全部记录"}
STAGE = {"reference": "核对题目", "grade": "逐项评分", "resolve": "处理争议",
         "passage": "核对开发段落", "repeat": "延后自查", "result": "进度与差异"}


def ask(label):
    return st.radio(label, [True, False], format_func=lambda x: "是" if x else "否", index=None, horizontal=True)


def main():
    st.set_page_config(page_title="本人原文复核", layout="wide")
    p, lock = material()
    with lock:
        current = Review(p)
    status = current.status()
    st.title("本人原文复核")
    st.caption("仅在本机保存。隐藏系统配置和原评分。本人事后核查不等于第二位读者独立验证。")
    if "saved_review" in st.session_state:
        st.success(st.session_state.pop("saved_review"))
    name = st.sidebar.text_input("实际复核人姓名")
    flash = HERE.parents[1]/"iteration-20261226"/"expansion"
    local = HERE.parents[2]/"project/qa_system/runtime/comparison-v1/review/tasks.json"
    if local.is_file() and (flash/"receipts/queue.json").is_file() and (flash/"flash_review.py").is_file():
        if st.sidebar.toggle("Flash 补充实验复核", key="flash_mode"):
            if str(flash) not in sys.path:
                sys.path.insert(0,str(flash))
            from flash_review import render as render_flash
            try:
                render_flash(st,lock,current.people,name,panel)
            except (ValueError,KeyError,OSError) as exc:
                st.error(f"请核对补充实验材料。{exc}")
            return
    batch = st.sidebar.selectbox("批次", list(BATCH), format_func=BATCH.get)
    ids = p.batches[batch] if batch != 'all' else [q["question_id"] for q in p.questions]
    choices = ["reference"] + (["passage"] if batch == "dev" else ["grade"]) + ["resolve", "result"]
    if batch == "all":
        choices += ["passage", "repeat"]
        choices += ["extra"]
    mode = st.sidebar.radio("复核阶段", choices, format_func=lambda x:"补充 8 题" if x=="extra" else STAGE[x])
    st.sidebar.progress(len(current.ready) / 100, text=f"原文已处理 {len(current.ready)}/100")
    st.sidebar.progress(len(current.done) / 296, text=f"已评分 {len(current.done)}/296 · 主张 {status['claims']}/534")
    st.sidebar.progress(status["passages"] / 152, text=f"开发段落 {status['passages']}/152")
    st.sidebar.caption(f"待裁定 {len(current.pending)} 题 · 本批已处理 {len(current.ready & set(ids))}/{len(ids)} 题")
    st.sidebar.caption("先核对本批原题，再逐条判分。开发候选标签单列，不会重新选择参数。")
    include_done = st.sidebar.checkbox("包含已完成项")
    if mode=="extra":
        from ocs_qa.review_extra import render
        try:
            render(st,lock,current.people,name,include_done,panel,ask)
        except (ValueError, KeyError, OSError) as exc:
            st.error(f"补充核查未保存。{exc}")
        return
    if mode == "result":
        st.subheader("全部批次")
        st.table([{"批次": BATCH[b], "题目": w["questions"], "已处理": len(current.ready & set(p.batches[b])),
                   "评分总量": w["grades"], "已评分": sum(g["question_id"] in p.batches[b] for g in current.grades),
                   "主张": w["claims"], "开发段落": w["passages"]} for b, w in p.table.items()])
        st.write(f"已映射 {status['slots']}/400 个首次槽位。留有争议但按原口径评定 {status['retained_disputes']} 题。")
        st.caption(f"已保存项目页面停留时间合计 {status['minutes_on_saved_items']} 分钟，含可能的离开时间。")
        if not current.complete:
            st.info("100 道原题全部核对或裁定、296 条重评全部完成后，才能单独生成差异、分数和中文复核摘要。")
        else:
            if len(current.repeats) < 20:
                st.info("如计划延后自查，建议先在全部记录完成 20 条复看再查看差异。")
            if st.button("另存本次汇总、差异和中文复核摘要"):
                try:
                    with lock:
                        target = export_report(Review(p))
                    st.success("已保存至本机，同批评分的分子、分母与区间已重新核对。")
                    st.code(str(target))
                    st.markdown(target.read_text(encoding="utf8"))
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    st.error(f"未能生成完整复核摘要。{exc}")
        return

    if mode == "reference":
        by_id = {q["question_id"]: q for q in current.questions}
        pool = {i: by_id[i] for i in ids if include_done or i not in current.ready | current.pending}
    elif mode == "resolve":
        pool = {q["question_id"]: q for q in current.questions
                if q["question_id"] in ids and q["question_id"] in current.pending}
    elif mode == "passage":
        pool = {a["label_id"]: a for a in current.labels if a["question_id"] in ids and
                (include_done or a["review_status"] != "approved")}
    else:
        if mode == "repeat" and not current.complete:
            st.info("请先完成全部原文核查和首轮评分。延后复看仅记录本人判断的一致性。")
            return
        done = current.done if mode == "grade" else {g["blind_id"] for g in current.repeats}
        tasks = p.tasks if mode == "grade" else repeat_tasks(p)
        pool = {t["blind_id"]: t for t in tasks if t["question_id"] in ids and (include_done or t["blind_id"] not in done)}
    if not pool:
        st.info("该阶段当前没有待办。可换批次、处理争议或查看已完成项。")
        return

    if mode in ("grade", "passage"):
        pool = dict(sorted(pool.items(), key=lambda pair: pair[1]["question_id"] not in current.ready))
        filter_id = st.selectbox("按题号筛选", ["全部"] + sorted({row["question_id"] for row in pool.values()}))
        if filter_id != "全部":
            pool = {k: row for k, row in pool.items() if row["question_id"] == filter_id}
    uid = st.selectbox("待办记录", list(pool), format_func=lambda i: pool[i]["question_id"] +
                       (" · " + i[:10] if mode not in ("reference", "resolve") else ""),
                       key=f"pick_{batch}_{mode}")
    item = pool[uid]
    qid = item["question_id"]
    q = next(q for q in current.questions if q["question_id"] == qid)
    ready = qid in current.ready or mode in ("reference", "resolve")
    tag = f"{mode}_{uid}"
    if st.session_state.get("on_item") != tag:
        st.session_state.update(on_item=tag, began=time.monotonic())
    seconds = round(time.monotonic() - st.session_state.began)
    st.subheader(q["question"])
    st.caption(f"{qid} · 本阶段列表 {len(pool)} 项 · 保存时自动记录页面停留时间")
    for prior in q.get("history", []):
        st.text(prior.get("question", str(prior)) if isinstance(prior, dict) else str(prior))
    if not ready:
        st.warning("请先核对这道题的原文并处理争议，再保存判分。")
    left, right = st.columns([1, 1.13])
    with right:
        units = list(q["evidence_units"])
        if mode in ("grade", "repeat"):
            units = item["result"]["sources"] + units
        if mode == "passage":
            units = [item["source"]]
        panel(units, p.docs, tag)

    with left:
        st.markdown("**冻结参考与必要事实**")
        st.text(q["reference_answer"] or q["unanswerable_reason"])
        for fact in q["required_facts"]:
            if fact != q["reference_answer"]:
                st.text(fact)
        if mode == "resolve":
            st.warning("原争议将保留。只有确认能按原口径评分时才裁定，否则请保持待处理。")
            st.text(q["review_notes"])
        if mode == "passage":
            st.markdown("**待核对的单个段落**")
            st.text(item["source"]["text"])
        if mode in ("grade", "repeat"):
            res = item["result"]
            st.markdown("**系统回答**")
            st.text(res.get("answer") or "没有展示答案")
            st.caption("状态 " + res["status"] + "。逐项核对原件。格式、引用、接口失败均不算合理拒答。")
        with st.form("decision_" + tag, clear_on_submit=False):
            if mode == "reference":
                status_q = st.radio("题意、答案、条件及可回答性是否成立？", ["通过", "需要修订"], index=None)
                value = {"通过": "approved", "需要修订": "needs_revision"}.get(status_q)
            elif mode == "resolve":
                value = "retain" if st.checkbox("记录局限，仍按冻结必要事实评分") else None
            elif mode == "passage":
                value = ask("这段原文直接支持至少一项所需事实或足以支持指定回答吗？")
            else:
                ans = q["answerable"]
                value = dict(correct=ask("回答完整、正确，满足对象、单位及全部必要条件？") if ans else None,
                             false_refusal=ask("误拒答或不必要澄清？") if ans else None,
                             justified_refusal=None if ans else ask("拒答或澄清合理？"),
                             wrong_edition=ask("使用非请求版本作答？") if q["requested_edition"] else None,
                             claim_support=[])
                for i, c in enumerate(res["claims"], 1):
                    st.text(c["text"])
                    for ref in c["citations"]:
                        st.text(f"来源 {ref['source']} · {ref['quote']}")
                    value["claim_support"].append(ask(f"第 {i} 条主张获所引原文完整支持？"))
                value["failure_type"] = st.selectbox(
                    "主要问题（用于分析原因，单独更改分类不会算作改判）", list(PROBLEMS),
                    format_func=lambda key: f"{PROBLEMS[key]} · {key}", index=None)
            why = st.text_area("判定依据，写出原文位置、条件、数字与单位或不可答理由")
            save = st.form_submit_button("保存本项", disabled=not ready)
        if save:
            if value is None:
                st.error("请明确选择判定。")
                return
            try:
                with lock:
                    fresh = Review(p)
                    if canonical_hash(fresh.status()) != canonical_hash(current.status()):
                        raise ValueError("其他窗口已更新进度，请刷新后重新核对。")
                    fresh.record(mode, uid, name, why, value, seconds)
                st.session_state.saved_review = f"{qid} 已保存。该项本次页面停留 {seconds} 秒。"
                st.session_state.pop("on_item", None)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


if __name__ == "__main__":
    main()
