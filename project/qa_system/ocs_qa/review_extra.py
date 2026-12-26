"""Optional post-hoc student check of the eight single-passage drafts. No primary metrics."""
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from .config import APP_ROOT
from .contrast import PAIRS, _verified, read_pair
from .store import Store
from .student import checked, event
from .study import canonical_hash, load_questions, utc_now

RECEIPT="80325733630f49a797fb51393a91af051b494b04b31e9efdaa68928b1e888759"
FIELDS=("sufficient", "addresses_question", "supported", "appropriate_stop")
FOLDER=APP_ROOT / "runtime/iteration-20261226"
EVENTS=FOLDER / "review-extra/decisions.jsonl"


def drafts():
    """Do not expose gate results, intended labels or original display verdicts as grading cues."""
    summary=_verified(APP_ROOT.parents[1]/"outputs/iteration-20261226/checks/supplement-results.json",RECEIPT)
    store=Store(SimpleNamespace(db_path=APP_ROOT/"runtime/research/kb.sqlite3"))
    items={}
    for pair in PAIRS:
        for row in read_pair(store,pair):
            part=row["id"]+"-chat"
            raw=_verified(FOLDER/"supplement-v1/receipts"/(part+".json"),summary["raw_sha256"][part])
            s=row["source"]
            checked(sha256(Path(s["document"]["path"]).read_bytes()).hexdigest()==s["document_id"],
                    "补充案例的原件发生了变化。")
            token=canonical_hash([RECEIPT,summary["raw_sha256"][part],s["id"],row["query"]])
            items[token]=dict(query=row["query"], passage=s, response=raw["response"])
    checked(len(items)==8, "补充案例数量不符。")
    return dict(sorted(items.items()))


def validate(entry,items,people):
    checked(entry.get("study")==RECEIPT and entry.get("key") in items, "复核与实验输入不匹配。")
    checked(entry.get("review_method")=="human" and entry.get("reviewed_at") and
            entry.get("reviewer","").strip() and entry.get("reason","").strip(), "请填写姓名和具体核查依据。")
    checked(not people or entry["reviewer"] in people,"请使用同一位学生的姓名。")
    decisions=entry["judgement"]
    has_claims=bool(items[entry["key"]]["response"]["claims"])
    checked(set(decisions)==set(FIELDS), "记录字段不完整。")
    for field in FIELDS:
        applicable=field=="sufficient" or (field=="appropriate_stop") != has_claims
        checked(type(decisions[field]) is bool if applicable else decisions[field] is None,
                "请判断全部适用问题。")
    if not has_claims:
        checked(decisions["appropriate_stop"]!=decisions["sufficient"],"请检查证据充分性与拒答判断的一致性。")


def inspect(items,primary_people,path=EVENTS):
    people=set(primary_people)
    latest={}
    chain=""
    for entry in load_questions(path):
        validate(entry,items,people)
        checked(entry["previous"]==chain, "复核记录前后不连续。")
        chain=canonical_hash(entry)
        latest[entry["key"]]=entry
        people.add(entry["reviewer"])
    return latest,chain,people


def record(items,primary_people,key,name,reason,decisions,revision,path=EVENTS):
    _,tail,people=inspect(items,primary_people,path)
    checked(revision==tail, "记录已被其他窗口更新，请刷新。")
    entry=dict(study=RECEIPT, key=key, reviewer=name.strip(), reason=reason.strip(),
               judgement=decisions, previous=tail, review_method="human", reviewed_at=utc_now())
    validate(entry,items,people)
    event(path,entry)
    return entry


def render(st,lock,people,name,include_done,panel,ask):
    st.subheader("补充实验 · 单段原文核查")
    st.caption("判断范围只限本次给出的段落。可查原页核对符号，不能借相邻段补足缺失信息。此处不会修改原实验评分。")
    with lock:
        items=drafts()
        latest,revision,_=inspect(items,people)
    st.progress(len(latest)/8,text=f"已核查 {len(latest)}/8")
    keys=[k for k in items if include_done or k not in latest]
    if not keys:
        st.success("补充复核已完成。决定与改判记录已保存在本机独立目录。")
        return
    key=st.selectbox("补充记录",keys,format_func=lambda k:k[:10],key="review-extra-id")
    item=items[key]
    s=item["passage"]
    st.write(item["query"])
    left,right=st.columns([1,1.05])
    with right:
        st.markdown("**本题唯一候选段**")
        st.text(s["text"])
        panel([s],{s["document_id"]:s["document"]},"extra_"+key)
    with left:
        st.warning("以下是未经校验的模型原始草稿，只供本地判分。")
        response=item["response"]
        for c in response["claims"]:
            st.text(c["text"])
            for ref in c["citations"]:
                st.text("所引文字 · "+ref["quote"])
        if not response["claims"]:
            st.text("模型未提供答案。")
        if response.get("missing"):
            st.text("模型报告的缺项 · "+response["missing"])
        with st.form("supplement-"+key):
            has_claims=bool(response["claims"])
            value=dict(sufficient=ask("仅这段文字足够回答原问题？"),
                       addresses_question=ask("草稿回答了问题所问的对象、条件和量？") if has_claims else None,
                       supported=ask("草稿中的断言均由这段文字支持？") if has_claims else None,
                       appropriate_stop=None if has_claims else ask("仅看该段，拒答合理？"))
            reason=st.text_area("记录出处、判断理由和疑点")
            if st.form_submit_button("保存补充判断"):
                with lock:
                    record(items,people,key,name,reason,value,revision)
                st.session_state.saved_review="补充判断已另存。主实验评分未变。"
                st.rerun()
