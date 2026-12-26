"""Student-only queue for the Flash extension. Never reads assistant assessments."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from adjudication import QUEUE, state, tasks
from experiment import (HERE, STORE, Index, load, read, require, canonical_hash, once, hashed)

HOME = QUEUE / "student"
PHASES = {"references":"① 核对新增 40 题", "content":"② 判断答案内容", "citations":"③ 核对引文"}
FULL = ["正确且完整","信息不全","结论或对象错误","含无依据扩展","使用错误版本"]
ACTIONS = ["恰当拒答","恰当澄清","需要回答或其他处理","解释中夹带实质性回答"]
HOLDS = ["暂缓展示","接口失败"]
CHOICES = {"references":["通过","需要修订"], "citations":["充分支持","支持不充分","内容冲突"]}


def available():
    return (QUEUE/"tasks.json").exists() and (HERE/"receipts"/"queue.json").exists()


def bundle():
    require(hashed(QUEUE/"tasks.json")==read(HERE/"receipts"/"queue.json")["sha256"], "任务指纹不符")
    data = tasks()
    plan = load()
    info = {i["question_id"]:i for i in plan["items"]}
    docs = {d["id"]:d for d in Index().documents()}
    return data, info, docs, plan["jobs"]


def pools(data, jobs, group):
    selected = [data["links"][j["id"]] for j in jobs if group=="all" or j["batch"]==group]
    return dict(references=Counter({q:1 for q in data["references"]}),
                content=Counter(r["content"] for r in selected),
                citations=Counter(c for r in selected for c in r["citations"]))


def dependencies(data, queue, records):
    """Other outputs sharing a displayed claim must stay blind until they are marked."""
    needed = Counter()
    for link in data["links"].values():
        cid = link["content"]
        if cid in queue["content"] or ("content",cid) in records:
            continue
        if any(uid in queue["citations"] and ("citations",uid) not in records
               for uid in link["citations"]):
            needed[cid] += 1
    return needed


def choices(kind, task, item):
    if kind != "content":
        return CHOICES[kind]
    s = state(task["status"])
    if s=="answer":
        return FULL if item["answerable"] and task["status"]=="answered" else FULL[1:]
    if s in ("hold","error"):
        return [HOLDS[0 if s=="hold" else 1]]
    target = item["expected_action"]
    ok = ("恰当澄清" if s=="clarification" and target=="clarify" else
          "恰当拒答" if s=="refusal" and target=="refuse" else None)
    return ([ok] if ok else [])+ACTIONS[2:]


def valid(r, data, info):
    kind, uid = r["kind"], r["uid"]
    require(kind in PHASES and uid in data[kind],"无效的任务")
    t = data[kind][uid]
    q = uid if kind=="references" else t["q"]
    require(r["binding"]==canonical_hash([data["records"],kind,uid,t]) and r["method"]=="human" and
            r["time"] and r["reviewer"].strip() and r["reason"].strip(),"请填写本人姓名、原文位置和判断依据")
    require(r["decision"] in choices(kind,t,info[q]),"请选择合适的判断")
    when = datetime.fromisoformat(r["time"])
    require(when.tzinfo is not None and when <= datetime.now(timezone.utc),"无效的核对时间")


def saved(data,info,home=HOME):
    records = {}
    for file in home.glob("*/*.json"):
        r = read(file)
        valid(r,data,info)
        require(file.name==r["uid"]+".json" and file.parent.name==r["kind"],"记录位置异常")
        records[r["kind"],r["uid"]] = r
    require(len({r["reviewer"].strip() for r in records.values()})<=1,"多名执行者请另建独立复核批次")
    # Saving a claim after viewing the evidence must never unlock an unmarked response.
    order = sorted(records.values(),key=lambda r:(datetime.fromisoformat(r["time"]),list(PHASES).index(r["kind"])))
    preceding = {}
    for r in order:
        k,uid = r["kind"],r["uid"]
        require(ready(k,uid,data,preceding),"复核记录不完整或顺序异常，请检查同一条引文关联的回答")
        preceding[k,uid] = r
    return records


def ready(kind, uid, data, records):
    if kind=="references":
        return True
    q = data[kind][uid]["q"]
    if q in data["references"] and records.get(("references",q),{}).get("decision")!="通过":
        return False
    if kind=="citations":
        return all(("content",r["content"]) in records for r in data["links"].values() if uid in r["citations"])
    return True


def record(data,info,kind,uid,person,decision,reason,persons,home=HOME):
    who = person.strip()
    prior = saved(data,info,home)
    require(not persons or who in persons,"请与之前的本人姓名保持一致")
    require(all(r["reviewer"]==who for r in prior.values()),"请使用同一位复核人的姓名")
    require((kind,uid) not in prior and ready(kind,uid,data,prior),"该项已保存或前置核对尚未完成")
    r = dict(kind=kind,uid=uid,reviewer=who,method="human",decision=decision,reason=reason.strip(),
             time=datetime.now(timezone.utc).isoformat(),
             binding=canonical_hash([data["records"],kind,uid,data[kind][uid]]))
    valid(r,data,info)
    once(home/kind/(uid+".json"),r)


def render(st,lock,persons,name,panel):
    data,info,docs,jobs = st.cache_resource(show_spinner=False)(bundle)()
    mode = st.sidebar.radio("补充复核阶段",list(PHASES),format_func=PHASES.get)
    group_names = {"core":"原题配对 · 160 个位置","transfer":"新题 · 80 个位置",
                   "controls":"检索与消融 · 320 个位置","repeat":"重复 · 160 个位置",
                   "stress":"固定证据 · 24 个位置","all":"全部补充实验"}
    group = st.sidebar.selectbox("补充批次",list(group_names),format_func=group_names.get) if mode!="references" else "core"
    with lock:
        records = saved(data,info)
    queue = pools(data,jobs,group)
    for k,label in PHASES.items():
        count = sum((k,x) in records for x in queue[k])
        total = len(queue[k])
        st.sidebar.progress(count/max(1,total),text=f"{label} · {count}/{total} 项")
    remaining = dependencies(data,queue,records)
    focus = False
    if remaining and mode!="references":
        st.sidebar.caption(f"另有 {len(remaining)} 条回答与本批共用引文。须先判内容，避免提前看到引文。")
        if mode=="content":
            focus = st.sidebar.checkbox("只看跨批次共用引文的待判回答",
                        value=all(("content",k) in records for k in queue["content"]),
                        key="shared-content-"+group)
        elif mode=="citations":
            st.info("有些引文也出现在其他批次。请切换到② 判断答案内容，勾选共用引文选项补完相关回答。")
    if mode=="content":
        n = sum(k for uid,k in queue[mode].items() if (mode,uid) in records)
        st.sidebar.caption(f"内容判断覆盖 {n}/{sum(queue[mode].values())} 个位置。同题同内容只核对一次。")
    st.subheader("Flash 补充实验 · "+PHASES[mode][2:])
    st.caption("独立保存在本机。隐藏条件、原判与模型回执。核对内容后再看引文。措辞仍可能透露来源。")
    st.caption("原 400 次首测及 296 份初评与这里分开。若新题依据需修订，暂停其答案核查。")
    include = st.sidebar.checkbox("查看已保存的补充项")
    if focus:
        st.info(f"当前仅列出共用引文的 {len(remaining)} 条待判回答。每条只需判断一次。")
    pool = remaining if focus else queue[mode]
    active = sorted(i for i in pool if (include or (mode,i) not in records)
                    and ready(mode,i,data,records))
    if not active:
        st.info("当前没有可核对项。请检查本批进度或先完成对应题目和内容判断。")
        return
    uid = st.selectbox("选择待核对项",active,format_func=lambda x:x if mode=="references" else x[:9])
    task = data[mode][uid]
    q = uid if mode=="references" else task["q"]
    item = info[q]
    tag = "flash-"+mode+"-"+uid
    for i,h in enumerate(item["history"]):
        st.text(f"上文 {i+1}　{h['question']}")
    st.markdown("**本次提问**")
    st.text(item["question"])
    left,right = st.columns([1,1.1])
    with left:
        if mode=="content":
            st.markdown("**面向用户的回答内容**")
            st.text(task["text"] or "无可展示文本")
            if state(task["status"]) in ("hold","error"):
                st.caption("暂缓展示和接口失败不能算正确拒答。")
            if item["split"]=="diagnostic":
                st.caption("按参考原文判断事实。拒答时选“需要回答或其他处理”。指定片段是否足够另行分析。")
        if mode=="citations":
            st.markdown("**单条主张**")
            st.text(task["claim"])
            for i,u in enumerate(task["evidence"],1):
                st.caption(f"引文 {i} · {u['location']}")
                st.text(u["quote"])
        else:
            st.markdown("**待核对的参考依据**")
            st.text(item["reference_answer"])
        if (mode,uid) in records:
            r = records[mode,uid]
            st.success(r["decision"])
            st.text(r["reason"])
        else:
            with st.form(tag):
                decision = st.radio("本人的判断",choices(mode,task,item),index=None)
                why = st.text_area("原文依据或不能回答的原因")
                submit = st.form_submit_button("保存此项",disabled=not name.strip())
            if submit:
                with lock:
                    record(data,info,mode,uid,name,decision,why,persons)
                st.session_state.saved_review="已保存本条补充复核。"
                st.rerun()
    with right:
        if not item["answerable"]:
            with st.expander("查看收录的标准与年份"):
                st.text("\n".join(sorted(d["name"] for d in docs.values())))
        panel(task["evidence"] if mode=="citations" else item["evidence_units"],docs,tag)
