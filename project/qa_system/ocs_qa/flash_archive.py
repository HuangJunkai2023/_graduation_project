"""Read only the Dec 26 answers shown to a user. Never execute or retry a request."""
from hashlib import sha256
import json
from pathlib import Path
from .config import APP_ROOT

# Published in outputs/iteration-20261226/expansion/receipts/core.json. The aggregate
# commits to all 160 first records and each record to its exact input snapshot.
CORE = "56a58b8770214b80b946eb76d0cb43a0dd240f12d758cf5ddfb33266a6362234"
RUN = "0c34ee3b8c6ea2bb2f9ae1bf7e7a7e584983fa163a96740b0392085124f7e6a8"
QUESTIONS = tuple(f"test-{i:03d}" for i in range(1, 81))
ARCHIVE = APP_ROOT / "runtime/comparison-v1"


def _digest(value):
    normalized = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(normalized.encode("utf-8")).hexdigest()


def read_flash_pair(key, directory=ARCHIVE):
    """Load both displayed first attempts or fail closed. No grades or raw drafts."""
    if key not in QUESTIONS:
        raise ValueError("没有这道归档题。")
    directory = Path(directory)
    hashes, selected = {}, {}
    for name in QUESTIONS:
        for arm in ("D0", "B3"):
            slot = f"{name}.{arm}.1"
            record = json.loads((directory / "first" / (slot + ".json")).read_bytes())
            hashes[slot] = _digest(record)
            if name == key:
                selected[arm] = record
    if _digest(hashes) != CORE:
        raise ValueError("首次回答记录与归档指纹不一致。")
    stages = {}
    for arm, row in selected.items():
        stage = json.loads((directory / "inputs" / f"{key}.{arm}.json").read_bytes())
        if (_digest(stage) != row["stage_sha256"] or row["run"] != RUN or
                row["question_id"] != key or row["arm"] != arm or row["attempt"] != 1):
            raise ValueError("归档问题与输入不匹配。")
        stages[arm] = stage
    user = json.loads(stages["D0"]["prompt"][1])
    retrieval = stages["B3"]["retrieved"]
    if user["question"] != retrieval["question"]:
        raise ValueError("两次回答的问题不一致。")
    row = selected["B3"]
    event = row["event"]
    system = {k: retrieval[k] for k in ("question", "resolved_query", "mode", "sources",
              "retrieved_sources") if k in retrieval}
    system.update(row["display"], returned_model=event["returned_model"] if event else None,
                  timings=row["timing"], flash_archive=True)
    return dict(question=user["question"], history=user["history"],
                direct=selected["D0"]["display"], system=system)


def render_comparison(st, show_turn, labels):
    from html import escape

    st.caption("12 月 26 日离线回放　·　原测试集 80 题　·　显示组别，无评分。请先完成遮蔽复核，避免影响判断。")
    examples = {"test-003": "试验定义", "test-041": "仪器精度", "test-050": "装置边界",
                "test-055": "带上文的追问", "test-065": "缺少指定版", "test-069": "现场数据",
                "test-077": "缺少上文"}
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    key = left.selectbox("对照题号", QUESTIONS, index=2, key="flash_key",
                         format_func=lambda k: (k + "　" + examples.get(k, "")).rstrip())
    if right.button("查看两份回答", type="primary", width="stretch"):
        st.session_state.flash_selected = key
    if st.session_state.get("flash_selected") != key:
        return
    try:
        pair = read_flash_pair(key)
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        st.warning("归档文件缺失或与冻结记录不符。已停止回放，未重新调用模型。")
        return
    direct, system = pair["direct"], pair["system"]
    for text in pair["history"]:
        st.caption("上文　" + text)
    st.html('<div class="ask">' + escape(pair["question"]) + '</div>')
    st.caption("首次回答回放　·　deepseek-flash　·　资料、提示和校验不同。左侧回答没有原文依据，不能当作标准要求。")
    lhs, rhs = st.columns(2, gap="medium")
    with lhs:
        direct_label = {"answered":"已作答", "partial":"部分作答", "clarify_context":"请求澄清",
                        "insufficient_evidence":"拒答"}.get(direct["status"],"未展示")
        st.html(f'<div class="answer mute"><div class="lbl">直接提问 D0　/　{direct_label}，未提供原文</div>'
                f'<div class="body">{escape(direct["answer"])}</div></div>')
    with rhs:
        label = labels.get(system["status"], "查阅提示")
        style = "" if system["claims"] else "stop"
        st.html(f'<div class="answer {style}"><div class="lbl">完整系统 B3　/　{escape(label)}</div>'
                f'<div class="body">{escape(system["answer"])}</div></div>')
        st.caption("归档时已调用 Flash，本次回放不联网" if system["returned_model"] else "归档时在本地停止，未调用生成模型")
    if system["sources"]:
        with st.expander("核对 B3 引文与原件", expanded=False):
            show_turn(system, "flash_" + key)
    st.caption("此处保留当时用户可见的输出。未展示被拦截的草稿。引文匹配不能证明语义正确。")
