"""Coordinate dialogue, retrieval, gate and generation without sharing user state."""
import time

from .api import ModelClient, APIError
from .dialogue import resolve_query, scope_labels, separate_years
from .documents import STANDARD, standards
from .grounding import SYSTEM, compact, build_prompt
from .reader import check_for_display
from .retrieval import Retriever

MESSAGES = {
    "empty_question": "请输入需要查询的问题。", "empty_kb": "知识库为空，请先导入 PDF 或 DOCX。",
    "insufficient_evidence": "当前检索证据不足，无法据此给出规范答案。请补充标准号、年份或具体主题。",
    "clarify_context": "当前没有可用的上文，请补充所指的标准、版本或部件。",
    "clarify_edition": "问题中的版本线索不一致，请确认需要查询的标准年份。",
}


class Pipeline:
    def __init__(self, store, client=None):
        self.store, self.settings = store, store.settings
        self.client = client or ModelClient(self.settings)

        self._index = None
        self._revision = None

    @property
    def retriever(self):
        revision = self.store.revision() if hasattr(self.store, "revision") else None
        if self._index is None or self._revision != revision:
            self._index = Retriever(self.store, self.client)
            self._revision = revision
        return self._index

    def answer(self, question, *, history=None, mode="bm25", generate=False,
               edition_filter=True, evidence_check=True, top_k=None, include_drafts=False):
        start = time.perf_counter(); timings = {"retrieval_ms":0., "generation_ms":0.}
        history = (history or [])[-5:]
        result = {"question":question, "mode":mode, "generation_enabled":generate,
                  "edition_filter":edition_filter, "evidence_check":evidence_check, "sources":[], "claims":[], "usage":{}}

        def finish(status, answer, **extra):
            result.update(status=status, answer=answer, **extra)
            result["timings"]={**timings,"total_ms":round((time.perf_counter()-start)*1000,2)}
            return result

        if not question.strip(): return finish("empty_question",MESSAGES["empty_question"])
        if len(question)>4000: return finish("invalid_question","问题过长，请控制在 4000 个字符以内。")
        query, context_error = resolve_query(question,history,edition_filter=edition_filter)
        result["resolved_query"] = query
        if context_error == "clarify_edition":
            choices = scope_labels(query)
            if len(choices) > 1 and len({family for family, _ in standards(query)}) == 1:
                return finish(context_error, MESSAGES[context_error], clarification_options=choices,
                              pending_question=STANDARD.sub("", query).strip())
        if context_error == "clarify_context" and history:
            last = history[-1]
            choices = last.get("clarification_options") or scope_labels(last.get("resolved_query", last.get("question", "")))
            if len(choices) > 1:
                return finish(context_error, "上文涉及" + "、".join(choices) + "。请指定标准或版本，也可以选择分别查询。",
                              clarification_options=choices, pending_question=query)
        if context_error == "clarify_context" and separate_years(query):
            return finish(context_error, "年份无法确定对应的标准，请补充标准编号。", pending_question=query)
        if context_error: return finish(context_error,MESSAGES[context_error])
        phase = time.perf_counter()
        try:
            retrieved = self.retriever.search(query,mode,top_k,edition_filter,include_drafts)
        except APIError as exc:
            timings["retrieval_ms"]=round((time.perf_counter()-phase)*1000,2)
            return finish("api_error",str(exc),error_code=exc.code)
        timings["retrieval_ms"]=round((time.perf_counter()-phase)*1000,2)
        result["sources"] = retrieved["sources"]
        result["retrieved_sources"] = retrieved["sources"]
        status = retrieved["status"]
        if status in ("missing_edition","clarify_edition"):
            available = "、".join(retrieved["available_editions"]) or "无"
            message = f"知识库没有请求的 {retrieved['requested']}，未改用其他版本。已收录年份：{available}。" if status=="missing_edition" else f"{retrieved['requested']} 收录了多个年份（{available}），请指定需要查询的年份。"
            choices = {}
            if status == "clarify_edition" and len(standards(query)) == 1:
                choices = {"clarification_options": [f"{retrieved['requested']}-{y}"
                           for y in retrieved["available_editions"] if y.isdigit()],
                           "pending_question": STANDARD.sub("", query).strip()}
            return finish(status, message, available_editions=retrieved["available_editions"], **choices)
        if status != "retrieved": return finish(status,MESSAGES.get(status,"未找到可用证据。"))
        if evidence_check:
            qualified = [s for s in result["sources"] if s["lexical_coverage"]>=self.settings.min_coverage or (s["vector_score"] is not None and s["vector_score"]>=self.settings.min_cosine)]
            if not qualified:
                result["sources"] = []
                return finish("insufficient_evidence",MESSAGES["insufficient_evidence"])
            # Citation numbers always correspond to the evidence actually sent.
            result["sources"]=[{**s,"source":i} for i,s in enumerate(qualified,1)]
        if not generate:
            return finish("retrieval_only","已找到以下原文片段。本次仅检索，未调用大模型生成答案。")
        # The mutable permission flag must be read again, even on a warm lexical index.
        allowed = {d["id"] for d in self.store.documents() if d.get("allow_cloud")}
        if any(not s["document"]["allow_cloud"] or s["document_id"] not in allowed for s in result["sources"]):
            return finish("cloud_permission_required","所选来源尚未标记允许在线处理。请在知识库中确认这些资料可发送至模型服务，或使用仅检索模式。")
        prompt = build_prompt(question, query, result["sources"])
        result["requested_model"] = self.settings.chat_model
        phase = time.perf_counter()
        try:
            data, usage = self.client.chat(SYSTEM, prompt)
        except APIError as exc:
            timings["generation_ms"] = round((time.perf_counter()-phase)*1000, 2)
            return finish("api_error", str(exc), error_code=exc.code)
        timings["generation_ms"] = round((time.perf_counter()-phase)*1000, 2)
        meta = getattr(self.client, "last_request_metadata", None) or {}
        result["returned_model"] = meta.get("returned_model")
        result["usage"] = usage
        return finish(**check_for_display(data, result["sources"], query))
