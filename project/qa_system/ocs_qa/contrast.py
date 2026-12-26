"""Verified offline question pairs. Do not display discarded model drafts or call APIs."""
from hashlib import sha256
import json
from pathlib import Path

from .config import APP_ROOT
from .grounding import build_prompt, validate_response
from .reader import check_for_display

PAIRS = {"G4": "长度与质量", "G1": "两种拨线装置", "G2": "相邻条款", "G3": "试验条件"}


def _verified(file, expected):
    raw = file.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("归档摘要不匹配。")
    return json.loads(raw)


def _candidate(store, target):
    with store.connect() as con:
        row = con.execute("SELECT c.payload,d.payload FROM chunks c JOIN documents d ON d.id=c.document_id "
                          "WHERE c.id=?", (target,)).fetchone()
    if not row:
        raise ValueError("当前资料库没有该段落。")
    return dict(json.loads(row[0]), document=json.loads(row[1]), source=1)


def read_pair(store, key, root=APP_ROOT):
    if key not in PAIRS:
        raise ValueError("未知场景。")
    here = Path(root).parents[1] / "outputs/iteration-20261226/checks"
    private = Path(root) / "runtime/iteration-20261226/supplement-v1"
    summary = json.loads((here / "supplement-results.json").read_bytes())
    plan = _verified(here / "supplement-plan.json", summary["plan_sha256"])
    if summary["run_id"] != plan["run_id"]:
        raise ValueError("版次不符。")
    result = []
    for ident in (key+"S", key+"I"):
        task = next(x for x in plan["gate"] if x["id"] == ident)
        original = next(x for x in summary["evidence"] if x["id"] == ident)
        receipt = _verified(private/"receipts"/(ident+"-chat.json"), summary["raw_sha256"][ident+"-chat"])
        s = _candidate(store, task["source"])
        query = task["query"]
        prompt = build_prompt(query, query, [s])
        if (receipt["key"] != ident or receipt["plan"] != summary["plan_sha256"]
                or receipt["request_ids"] != [original["request_id"]]
                or sha256(prompt.encode()).hexdigest() != original["prompt_sha256"]
                or not original["gate_kept"] or not original["shared_draft"]):
            raise ValueError("归档的段落、输入或请求号不一致。")
        previous = validate_response(receipt["response"], [s], query)
        if previous["status"] != original["display"]:
            raise ValueError("原显示校验规则不一致。")
        shown = check_for_display(receipt["response"], [s], query)
        result.append(dict(id=ident, query=query, status=shown["status"], answer=shown["answer"],
                           previous=previous["status"], reason=shown.get("error_code"), source=s,
                           coverage=original["coverage"], cosine=original["cosine"]))
    if result[0]["source"]["id"] != result[1]["source"]["id"]:
        raise ValueError("没有使用同一候选段。")
    return result


def render_pair(store, st):
    from html import escape
    st.subheader("同一段原文，换个问题还能答吗？")
    st.caption("2026 年 12 月 26 日的固定候选实验 · DeepSeek Flash · 本机回放，无新请求")
    key = st.radio("选择对照", list(PAIRS), format_func=PAIRS.get, horizontal=True, label_visibility="collapsed")
    if st.button("读取对照", key="compare_records"):
        st.session_state.review_pair = key
    if st.session_state.get("review_pair") != key:
        return
    try:
        rows = read_pair(store, key)
    except (KeyError, OSError, ValueError, StopIteration):
        st.warning("找不到已核验的实验回执或本机原文，暂不显示。")
        return
    src = rows[0]["source"]
    st.caption(f"共用证据  ·  {src['document']['standard']}-{src['document']['year']}  ·  {src['location']}")
    with st.expander("查看固定的候选段落", expanded=len(src["text"]) < 140):
        st.text(src["text"])
    for column, row in zip(st.columns(2, gap="large"), rows):
        with column:
            st.markdown("**" + row["id"] + "　" + row["query"] + "**")
            st.caption(f"门控通过　·　词项覆盖 {row['coverage']:.2f}　·　余弦 {row['cosine']:.2f}")
            ok = row["status"] == "answered"
            lbl = ("带引文的回答" if ok else "模型判断依据不足" if row["status"] == "insufficient_evidence"
                   else "展示前暂缓，请核对原件")
            st.html(f'<div class="answer {"" if ok else "stop"}"><div class="lbl">{lbl}</div>'
                    f'<div class="body">{escape(row["answer"])}</div></div>')
            if row["previous"] != row["status"]:
                st.caption("该草稿在补充实验初版通过展示检查。现按补充实验后修订的规则暂缓。")
    st.caption("两题各固定一段原文。相关性门控都放行了。模型拒答和展示检查是另外两步。")
