"""Library management and reproducible, privacy-aware session exports."""
import hashlib
import json
from pathlib import Path
import streamlit as st

from .api import ModelClient, APIError
from .config import APP_ROOT


def library(store):
    settings = store.settings
    docs = store.documents()
    st.caption("当前资料库中的修改立即生效。历史实验有独立快照。")
    st.subheader("导入资料")
    uploaded=st.file_uploader("PDF / DOCX，单文件最大 100 MB",type=["pdf","docx"],accept_multiple_files=True)
    override=st.text_input("手工标准号（可选，仅对单文件导入生效）",placeholder="TB/T 2073-2020")
    allow=st.checkbox("所选资料允许向配置的模型服务发送文本",value=False)
    if st.button("解析并导入",disabled=not uploaded):
        if override and len(uploaded)!=1: st.error("手工标准号只支持一次导入一个文件。")
        else:
            reports=[]
            with st.spinner("本地解析中…"):
                for upload in uploaded:
                    raw=upload.getvalue()
                    if len(raw)>100*1024*1024:
                        reports.append({"name":upload.name,"status":"error","message":"文件超过 100 MB"}); continue
                    path=APP_ROOT/"runtime/uploads"/hashlib.sha256(raw).hexdigest()/Path(upload.name).name
                    path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw)
                    reports.append(store.ingest(path,display_name=upload.name,allow_cloud=allow,standard_override=override or None))
            st.session_state.last_import=reports
            st.rerun()
    if "last_import" in st.session_state: st.json(st.session_state.last_import,expanded=False)
    if docs:
        st.dataframe([{"文件":d["name"],"标准":d["standard"],"年份":d["year"],"允许在线处理":d["allow_cloud"],"稿本标记":d["publication_status"],"解析提示":len(d["warnings"])} for d in docs],hide_index=True)
        byid={d["id"]:d for d in docs}
        chosen=st.multiselect("选择需要管理的文档",list(byid),format_func=lambda key:byid[key]["name"])
        a,b=st.columns(2)
        if a.button("允许所选文档在线处理",disabled=not chosen):
            store.set_cloud_permission(chosen,True); st.rerun()
        if b.button("撤销所选文档在线处理",disabled=not chosen):
            store.set_cloud_permission(chosen,False); st.rerun()
        st.caption("只在你有权向模型服务发送这些资料时开启。单纯本地检索不需要开启。")
        if st.button("补建允许在线处理文档的向量"):
            try:
                with st.spinner("调用 Embedding 服务，完成的批次会保存…"):
                    result=store.embed_pending(ModelClient(settings))
                st.success(f"新增 {result['embedded']} 个向量；{result['blocked_chunks']} 个片段未获准在线处理。")
            except APIError as exc: st.error(str(exc))
        with st.expander("移除知识库文档"):
            confirm=st.checkbox("确认仅从知识库移除所选文档，原始文件保留")
            if st.button("移除所选文档",disabled=not chosen or not confirm):
                for key in chosen: store.remove(key)
                st.rerun()
    with st.expander("最近导入记录（含跳过和失败）"): st.json(store.import_reports(),expanded=False)

QUOTE_LIMIT = 80
TURN_QUOTE_LIMIT = 240


def export_turn(turn):
    """Limit verbatim excerpts across all claims while preserving source and quote fingerprints."""
    remaining = TURN_QUOTE_LIMIT
    claims = []
    for claim in turn.get("claims", []):
        citations = []
        for citation in claim["citations"]:
            quote = citation["quote"]
            excerpt = quote[:min(remaining, QUOTE_LIMIT)]
            remaining -= len(excerpt)
            citations.append({"source": citation["source"], "quote": excerpt,
                              "quote_truncated": len(excerpt) < len(quote), "quote_length": len(quote),
                              "quote_sha256": hashlib.sha256(quote.encode("utf-8")).hexdigest()})
        claims.append({"text": claim["text"], "citations": citations})
    return {k: v for k, v in turn.items() if k not in {"retrieved_sources", "sources", "claims", "review_context"}} | {
        "claims": claims,
        "sources": [{k:s[k] for k in ("source","id","document_id","location","score")}
                    for s in turn["sources"]]}


def session_log(history):
    st.subheader("本次会话")
    st.caption(f"导出保留问题、答案和来源指纹。引文每条最多 {QUOTE_LIMIT} 字符，每轮合计最多 "
               f"{TURN_QUOTE_LIMIT} 字符，附原引文长度、截断标记和 SHA-256。请在分享前检查内容及使用许可。")
    data = "\n".join(json.dumps(export_turn(t), ensure_ascii=False) for t in history)
    st.download_button("导出本次会话 JSONL", data, file_name="ocs_session.jsonl",
                       mime="application/jsonl", disabled=not data)
    if history:
        st.dataframe([{"问题":t["question"], "状态":t["status"], "检索":t["mode"],
                       "返回模型":t.get("returned_model") or "未返回", **t["timings"]} for t in history], hide_index=True)
    st.caption("会话日志供个案核查。冻结实验与中期配对结果请分别查阅研究目录。")
