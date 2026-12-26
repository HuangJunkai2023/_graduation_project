"""Local OCS reading room. The active turn and the index belong only to this browser session."""
from dataclasses import replace
from html import escape
import streamlit as st
from ocs_qa.config import Settings
from ocs_qa.store import Store
from ocs_qa.protection import demo_settings, DEMO
import sqlite3
from ocs_qa.library_ui import library, session_log
from ocs_qa.pipeline import Pipeline
from ocs_qa.reader import preview
from ocs_qa.replay import load_example, CASES, MODELS
from ocs_qa.contrast import render_pair
from ocs_qa.flash_archive import render_comparison
from ocs_qa.dialogue import scope_labels

st.set_page_config(page_title="接触网标准查阅", page_icon="🚆", layout="wide")
st.html("""<style>
[data-testid="stMainBlockContainer"]{max-width:1280px;padding:3.1rem 3.1rem 1.5rem}
[data-testid="stSidebar"]{background:#f0f5f8;min-width:290px}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:2.5rem}
.stApp [data-testid="stHeader"]{background:transparent}
.stApp .stButton button{border-color:#bfcede;border-radius:8px}
.stApp .stButton button[kind="primary"]{background:#0b526f;color:white}
.top{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:6px 0 0}
.brand{font-size:30px;font-weight:760;color:#12354d;letter-spacing:.02em}
.eyebrow{color:#087b77;font-weight:750;letter-spacing:.12em;font-size:13px}
.stats{font-size:15px;color:#3a5768;line-height:1.85}
.ask{font-size:24px;color:#142f45;font-weight:700;line-height:1.5;margin:0}
.answer{background:#eaf6f3;border-left:5px solid #08766e;padding:17px 22px;border-radius:0 8px 8px 0}
.answer.stop{background:#fff4e2;border-color:#b4661d}
.answer.mute{background:#f0f5fa;border-color:#235986}
.answer .lbl{font-size:14px;font-weight:700;color:#106059;letter-spacing:.035em}
.answer.stop .lbl{color:#955315}
.answer .body{font-size:19px;color:#193448;white-space:pre-wrap;line-height:1.55;margin:5px 0 0}
.flow{display:flex;align-items:baseline;flex-wrap:wrap;gap:14px;color:#38546a;font-size:16px}
.flow b{color:#11716b}
.ref{font-size:18px;font-weight:700;color:#234461;line-height:1.5}
.quote{color:#273f58;background:#f5f8fc;padding:10px 14px;margin-top:9px;line-height:1.6}
@media(max-width:740px){[data-testid="stMainBlockContainer"]{padding:3.3rem 1rem 1rem}.ask{font-size:19px}.brand{font-size:24px}}
</style>""")

state = st.session_state
state.setdefault("history", [])
try:
    base = demo_settings(Settings.load())
except (ValueError, OSError, sqlite3.Error):
    st.error("本机配置无效，请检查项目的 .env。")
    st.stop()

with st.sidebar:
    st.html('<div class="eyebrow">OCS   /   REFERENCE LIBRARY</div>')
    st.subheader("查阅设置")
    if base.db_path == DEMO:
        st.caption("当前为演示副本，原始研究库只读。")
    st.caption(f"Top {base.top_k}　混合权重 {base.vector_weight:.2f}　词项门槛 {base.min_coverage:.2f}　余弦门槛 {base.min_cosine:.2f}")
    retrieval = st.selectbox("检索方式", ["关键词 BM25", "语义 Dense", "混合 Hybrid"])
    mode = retrieval.split()[-1].lower()
    generate = st.toggle("使用 DeepSeek 生成答案", value=False)
    choices = list(dict.fromkeys(["deepseek-flash", base.chat_model, "deepseek-v4-pro"]))
    model = st.selectbox("问答模型", choices, disabled=not generate,
                         help="当前会话默认使用 deepseek-flash。历史回放采用各自的归档模型。")
    if mode == "bm25" and not generate:
        st.caption("纯本地检索，不发送问题和原文。")
    if mode != "bm25":
        st.caption("问题会发送至配置的向量服务。")
    if generate:
        st.caption("仅将问题和已获许可的候选片段发送给 DeepSeek。")
    st.divider()
    st.button("清空本次对话", on_click=lambda: state.update(history=[], opened=None), width="stretch")
    st.caption("用于技术文档学习与查阅。年份只指收录版本。工程应用须另行核实标准效力与适用条件。")

settings = replace(base, chat_model=model)
if "engine" not in state or state.engine.settings != settings:
    state.engine = Pipeline(Store(settings))
store = state.engine.store
docs = store.documents()
chunks, vectors = store.counts()
st.html(f"""<div class="top"><span class="brand">接触网标准查阅</span>
<span class="stats">文档 <b>{len(docs)}</b>　 /　 文本块 <b>{chunks:,}</b>　 /　 向量 <b>{vectors:,}</b></span></div>""")
lookup, flash, playback, contrast, collection, log = st.tabs(
    ["标准问答", "Flash 同题对照", "离线回放", "对照案例", "资料管理", "会话与导出"])
LABELS = {
    "answered": "带引文的回答", "partial": "仅有部分依据", "retrieval_only": "仅检索原文",
    "clarify_context": "需要补充上文", "clarify_edition": "请确认版本", "missing_edition": "未收录指定版本",
    "insufficient_evidence": "依据不足", "invalid_quantity": "量值需核对，已暂缓展示答案",
    "api_error": "服务异常", "invalid_response": "格式异常", "invalid_citation": "引用未通过核对",
    "cloud_permission_required": "等待资料授权",
}
SAMPLES = [
    ("查试验定义", "依据TB/T 2074-2020，“紧固力矩试验”怎样施力并检查什么？"),
    ("核对仪器精度", "依据TB/T 2074-2020，请按2020版说明紧固力矩试验所用扭矩测试仪精度要求。"),
    ("查找指定旧版", "请查 TB/T 2074-2010 的紧固力矩试验要求。"),
]


def query_button(label, q, key):
    st.button(label, key=key, width="stretch",
              on_click=lambda: state.update(next_question=q))


def show_turn(r, turn):
    status, sources = r["status"], r["sources"]
    cited = {}
    for claim in r.get("claims", []):
        for c in claim["citations"]:
            cited.setdefault(c["source"], []).append(c["quote"])
    style = "" if cited else "mute" if status == "retrieval_only" else "stop"
    st.html(f'<div class="ask">{escape(r["question"])}</div>')
    scope = "、".join(scope_labels(r.get("resolved_query", ""))) or "未指定编号"
    flow = [escape(scope)]
    if "retrieved_sources" in r and status not in {"missing_edition", "clarify_edition"}:
        flow += [f"{r['mode'].upper()} 找到 {len(r['retrieved_sources'])} 段",
                 f"门控保留 {len(sources)} 段"]
    flow.append(escape(r.get("returned_model") or r.get("requested_model") or "未调用问答模型"))
    st.html('<div class="flow">' + '　→　'.join(flow) + '</div>')
    st.html(f"""<div class="answer {style}"><div class="lbl">{LABELS.get(status,'查询提示')}</div>
    <div class="body">{escape(r['answer'])}</div></div>""")
    for w in r.get("review_warnings", []):
        st.warning(w)
    for finding in r.get("review_context", []):
        number = finding["source"]
        cited.setdefault(number, []).append(finding["quote"])
        st.caption(f"请核对来源 {number} 的原文及前后条件。以下仅为本地摘录，未展示模型草稿。")
        st.text(finding["before"] + "【" + finding["quote"] + "】" + finding["after"])
    if r.get("clarification_options"):
        choices = r["clarification_options"]
        for i, col in enumerate(st.columns(len(choices))):
            with col:
                query_button("选择 " + choices[i], choices[i], f"scope_{turn}_{i}")
    if sources:
        ordered = sorted(sources, key=lambda s: s["source"] not in cited)
        picked = ordered[0]
        if len(sources) > 1:
            selected = st.selectbox("定位原文", [s["source"] for s in ordered],
                    format_func=lambda n: f"来源 {n}　{next(s['location'] for s in ordered if s['source']==n)}" +
                                         ("　待核对" if n in cited and r.get("review_context") else
                                          "　已引用" if n in cited else "　候选段落"),
                    key=f"select_{turn}_{picked['id']}_{bool(cited)}", label_visibility="collapsed")
            picked = next(s for s in sources if s["source"] == selected)
        doc = picked["document"]
        n = picked["source"]
        quoted = cited.get(n, [])
        place = f"{doc['standard'] or doc['name']} {doc['year']}　·　{picked['location']}"
        st.html(f'<div class="ref">来源 {n}　{escape(place)}</div>' +
                "".join(f'<div class="quote">{escape(q)}</div>' for q in dict.fromkeys(quoted)))
        if picked["page"]:
            a, b, tail = st.columns([1.15, 1.15, 2.8])
            for column, full, name in [(a, False, "放大相关段落"), (b, True, "查看 PDF 原文页")]:
                column.button(name, key=f"pdf_{turn}_{n}_{full}", width="stretch",
                              on_click=lambda f=full: state.update(opened=(turn, n, f)))
            tail.caption("核对量值时，请以原件的符号和上下文为准。")
            opened = state.get("opened")
            if opened and opened[:2] == (turn, n):
                try:
                    img, anchor = preview(picked, r["resolved_query"], quoted=quoted[0] if quoted else "", full=opened[2])
                    st.image(img, caption=f"文件第 {picked['page']} 页" + (f"　定位词「{anchor}」附近" if anchor else "　整页"), width="stretch")
                except (OSError, ValueError, RuntimeError):
                    st.warning("无法核实原件或文件页，请检查来源是否被移动或修改。")
        with st.expander("查看入库文本　·　" + picked["location"], expanded=not picked["page"]):
            st.text(picked["text"])
            st.caption(doc["name"] + "　·　SHA-256 " + doc["id"][:12] + "…")
    with st.expander("本轮检索与校验详情"):
        if r.get("flash_archive"):
            st.caption("归档首次执行的总耗时，含本地检查。左侧当前设置不改变回放。")
        if r.get("replay"):
            st.caption("下方仅计归档的模型请求耗时。")
        st.text(r.get("resolved_query", r["question"]))
        st.caption(f"状态：{status}　·　用时 {r['timings']['total_ms']/1000:.2f} 秒　·　引用比对不能证明语义正确。")
        if r.get("retrieved_sources"):
            retained = {s["id"] for s in sources}
            st.dataframe([{"位置":s["location"],"编号":s["document"]["standard"], "覆盖率":round(s["lexical_coverage"],3),
                           "余弦相似度":s["vector_score"], "通过门控":s["id"] in retained}
                          for s in r["retrieved_sources"]],hide_index=True)


with lookup:
    if not docs:
        st.info("请先在资料管理中导入 PDF 或 DOCX。")
    if not state.history:
        st.html('<div class="eyebrow">从一个问题开始</div><div class="ask">想核对哪一条规定？</div>')
        st.caption("可给出标准编号、年份和想查的对象，或试试下面的问题。")
        for i, col in enumerate(st.columns(3)):
            with col:
                query_button(SAMPLES[i][0], SAMPLES[i][1], "example_" + str(i))
    question = st.chat_input("输入标准号、年份和问题，或继续追问")
    question = state.pop("next_question", None) or question
    if question:
        with st.spinner("正在核对版本、检索原文…"):
            result = state.engine.answer(question,history=state.history,mode=mode,generate=generate)
        state.history.append(result)
        state.opened = None
        st.rerun()
    if state.history:
        show_turn(state.history[-1], len(state.history))
        if len(state.history) > 1:
            with st.expander("查看此前对话"):
                for r in reversed(state.history[:-1]):
                    st.text(r["question"] + "\n" + r["answer"])
                    st.caption("　·　".join(s["location"] for s in r["sources"]))
with flash:
    render_comparison(st, show_turn, LABELS)
with playback:
    st.caption("2026 年 12 月 12 日的配对实验回放。使用归档 Hybrid 证据与当时的校验规则，不发起新请求。")
    left, right = st.columns([1.45, 1])
    case = left.selectbox("回放题目", list(CASES), format_func=lambda k:f"{k}　{CASES[k]}")
    replay_model = right.selectbox("回放模型", MODELS)
    if st.button("读取本机记录", type="primary"):
        state.replay_selection = (case, replay_model)
    if state.get("replay_selection") == (case, replay_model):
        try:
            show_turn(load_example(case, replay_model), "archive_" + case + replay_model)
        except (KeyError, OSError, ValueError, StopIteration):
            st.warning("本机归档不可用或指纹不符，请使用答辩包中的界面实拍。")
with contrast:
    render_pair(store, st)
with collection:
    library(store)
with log:
    session_log(state.history)

