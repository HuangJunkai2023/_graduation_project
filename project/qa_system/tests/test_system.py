import json
from dataclasses import replace
from pathlib import Path
import httpx
import pytest
import pymupdf
from docx import Document
from ocs_qa.config import Settings
from ocs_qa.documents import standards, split_text
from ocs_qa.store import Store
from ocs_qa.api import ModelClient, APIError
from ocs_qa.pipeline import Pipeline, resolve_query
from ocs_qa.evaluation import run_evaluation, retrieval_metrics


TEXT = "接触网零部件表面应光洁，不应有裂纹、疤痕和剥离。检验时应记录表面缺陷的位置。"


@pytest.fixture
def settings(tmp_path):
    return Settings(db_path=tmp_path/"kb.sqlite3",chat_key="test-key",embedding_key="embed-key",
                    embedding_url="https://embedding.example/v1",embedding_model="test-embedding")


def document(tmp_path,name="TB T 2073-2020.docx",text=TEXT):
    path=tmp_path/name
    doc=Document(); doc.add_paragraph(text); doc.save(path)
    return path


@pytest.fixture
def store(settings,tmp_path):
    store=Store(settings)
    assert store.ingest(document(tmp_path),allow_cloud=True)["status"]=="imported"
    return store


class FakeClient:
    def __init__(self, status="answered", quote=TEXT[:20], source=1):
        self.calls=[]; self.status=status; self.quote=quote; self.source=source
    def chat(self,system,prompt):
        self.calls.append(json.loads(prompt))
        return {"status":self.status,"claims":[{"text":"表面应光洁，无裂纹等缺陷。","citations":[{"source":self.source,"quote":self.quote}]}],"missing":""}, {"total_tokens":20}
    def embed(self,texts):
        return [[1.,float("表面" in text)+1.] for text in texts]


@pytest.mark.parametrize("raw,expected",[
    ("TB/T 2073-2020",("TBT2073","2020")),("TB∕T2075—2024",("TBT2075","2024")),
    ("TB-T 3271-2011",("TBT3271","2011")),("GB T 43790-2024",("GBT43790","2024")),
    ("Q∕CR 9523-2025",("QCR9523","2025")),("QCR9523",("QCR9523","")),
    ("GB 146.2-2020",("GB146.2","2020")),("CJJ-T288-2018",("CJJT288","2018")),
])
def test_standard_variants(raw,expected): assert standards(raw)==[expected]


def test_chunk_preserves_long_text():
    text="无标点长文"*1000
    chunks=list(split_text(text,100,20))
    assert all(len(t)<=100 and t==text[s:e] for t,s,e in chunks)
    assert chunks[0][1]==0 and chunks[-1][2]==len(text)
    assert all(a[2]>=b[1] for a,b in zip(chunks,chunks[1:]))


def test_pdf_page_provenance_and_scan_report(settings,tmp_path):
    path=tmp_path/"GB 1234-2020.pdf"
    with pymupdf.open() as pdf:
        pdf.new_page()
        page=pdf.new_page(); page.insert_text((50,50),"A useful technical passage with enough selectable text for extraction.")
        pdf.save(path)
    s=Store(settings); report=s.ingest(path)
    assert report["status"]=="imported" and len(report["warnings"])==1
    assert s.records()[0]["page"]==2 and s.records()[0]["location"]=="PDF第2页"


def test_docx_tables_positions_and_dedup(settings,tmp_path):
    path=tmp_path/"TB10009-2016.docx"; doc=Document()
    doc.add_paragraph("正文第一段。")
    table=doc.add_table(rows=1,cols=2); table.cell(0,0).text="参数"; table.cell(0,1).text="数值与单位"
    doc.add_paragraph("正文第二段。"); doc.save(path)
    s=Store(settings); a=s.ingest(path); b=s.ingest(path)
    assert a["chunks"]==3 and b["status"]=="duplicate"
    assert {r["location"] for r in s.records()}=={"段落1","段落2","表格1第1行"}
    assert all(r["page"] is None for r in s.records())


def test_corrupt_and_legacy_file_isolated(store,tmp_path):
    before=len(store.records())
    p=tmp_path/"bad.pdf"; p.write_bytes(b"broken")
    assert store.ingest(p)["status"]=="error"
    p=tmp_path/"legacy.doc"; p.write_bytes(b"legacy")
    assert store.ingest(p)["status"]=="error"
    assert len(store.records())==before


def test_exact_missing_edition_never_calls_model(store):
    client=FakeClient(); p=Pipeline(store,client)
    r=p.answer("TB/T 2073-2010 表面要求",generate=True)
    assert r["status"]=="missing_edition" and not r["sources"] and not client.calls
    assert r["available_editions"]==["2020"]


@pytest.mark.parametrize("label", [
    "TB/T 2073－2010", "TB／T ２０７３−２０１０", "TB/T 2073 2010", "按2010年TB/T 2073",
    "ＴＢ／Ｔ ２０７３－２０１０","TB/T 2073（２０１０）","TB/T2073:2010",
    "TB/T2073：2010年版","TB/T 2073 2010年","2010年的TB/T 2073","TB/T 2073 年份为2010的",
])
def test_unavailable_year_spelling_stops_before_retrieval_or_generation(store, label):
    p = Pipeline(store, object())  # No embed/chat methods. Neither may be called.
    r = p.answer(label + " 表面要求", mode="hybrid", generate=True)
    assert r["status"] == "missing_edition" and not r["sources"]
    assert standards(r["resolved_query"]) == [("TBT2073", "2010")]


@pytest.mark.parametrize("q", ["请按2010版说明表面要求。", "2010 年版表面缺陷怎么检验？"])
def test_unbound_year_needs_family_and_survives_a_short_reply(store, q):
    p = Pipeline(store, object())
    paused = p.answer(q, mode="hybrid", generate=True)
    assert paused["status"] == "clarify_context" and not paused["sources"]
    still_paused = p.answer("它呢？", history=[paused], mode="hybrid", generate=True)
    assert still_paused["status"] == "clarify_context" and still_paused["pending_question"] == q
    resumed = p.answer("TB/T 2073", history=[still_paused], mode="hybrid", generate=True)
    assert resumed["status"] == "missing_edition"
    assert "表面" in resumed["resolved_query"]


@pytest.mark.parametrize("reply", ["那按2020版或2010版呢？", "那按2010或2020版呢？"])
def test_conflicting_follow_up_years_require_a_choice_in_either_order(store, reply):
    p = Pipeline(store, object())
    history = [{"question": "TB/T 2073-2020 表面要求"}]
    paused = p.answer(reply, history=history, mode="hybrid", generate=True)
    assert paused["status"] == "clarify_edition" and not paused["sources"]
    assert set(paused["clarification_options"]) == {"TBT2073-2010", "TBT2073-2020"}
    assert p.answer("2010版", history=[paused])["status"] == "missing_edition"
    resumed = p.answer("2020版", history=[paused])
    assert resumed["status"] == "retrieval_only" and "表面" in resumed["resolved_query"]


@pytest.mark.parametrize("q", [
    "比较TB/T2073-2010与TB/T2073-2020的表面要求。", "比较TB/T2073的2010版和2020版表面要求。",
])
def test_deliberate_two_edition_comparison_preserves_both_years(store, tmp_path, q):
    p = Pipeline(store, FakeClient())
    assert p.answer(q)["status"] == "missing_edition"
    store.ingest(document(tmp_path, "TBT2073-2010.docx", TEXT + "历史版本。"))
    answer = p.answer(q, evidence_check=False)
    assert {s["document"]["year"] for s in answer["sources"]} == {"2010", "2020"}


@pytest.mark.parametrize("q", ["2026年11月现场发现多少裂纹？", "在2026年实际发生了多少故障？"])
def test_ordinary_dates_do_not_switch_the_previous_edition(q):
    assert resolve_query(q, [{"question":"TB/T2073-2020 表面要求"}]) == (q, None)


def test_multi_year_choice_is_not_silently_treated_as_comparison_or_applied_to_a1():
    q = "请查TB/T2073-2020或TB/T2073-2010的表面要求。"
    assert resolve_query(q, [])[1] == "clarify_edition"
    assert resolve_query(q, [], edition_filter=False) == (q, None)


def test_year_alone_cannot_choose_between_unrelated_standards(store):
    p = Pipeline(store, object())
    prior = [{"question": "比较TB/T2073-2020与GB/T32578-2016。"}]
    paused = p.answer("按2010版表面要求呢？", history=prior, generate=True)
    assert paused["status"] == "clarify_context" and not paused["sources"]
    assert p.answer("它呢？", history=[paused], generate=True)["status"] == "clarify_context"


def test_multiple_editions_request_clarification(store,tmp_path):
    store.ingest(document(tmp_path,"TBT2073-2010.docx",TEXT+"历史版本。"))
    r=Pipeline(store,FakeClient()).answer("TBT2073 表面要求")
    assert r["status"]=="clarify_edition"
    r=Pipeline(store,FakeClient()).answer("TBT2073-2020 表面要求")
    assert all(s["document"]["year"]=="2020" for s in r["sources"])


def test_no_substring_standard_match(store):
    assert Pipeline(store,FakeClient()).answer("TB207 表面要求")["status"]=="missing_edition"


def test_unrelated_question_refuses_and_does_not_call(store):
    client=FakeClient(); r=Pipeline(store,client).answer("如何烹饪意大利番茄酱",generate=True)
    assert r["status"]=="insufficient_evidence" and not client.calls and not r["sources"]


def test_retrieval_only_requires_no_key(store):
    r=Pipeline(store,FakeClient()).answer("TBT2073-2020 表面裂纹")
    assert r["status"]=="retrieval_only" and r["sources"][0]["location"]=="段落1"


def test_generation_checks_quotes_and_sources(store):
    client=FakeClient(); r=Pipeline(store,client).answer("TBT2073-2020 表面裂纹",generate=True)
    assert r["status"]=="answered" and "[来源1]" in r["answer"]
    assert client.calls[0]["evidence"][0]["year"]=="2020"


@pytest.mark.parametrize("client",[FakeClient(source=99),FakeClient(quote="凭空编造的原文内容")])
def test_hallucinated_citation_blocked(store,client):
    r=Pipeline(store,client).answer("表面裂纹要求",generate=True)
    assert r["status"]=="invalid_citation" and not r["claims"]


def test_cloud_permission_blocks_remote(store):
    store.set_cloud_permission([store.documents()[0]["id"]],False)
    client=FakeClient(); r=Pipeline(store,client).answer("表面裂纹要求",generate=True)
    assert r["status"]=="cloud_permission_required" and not client.calls


def test_follow_up_resolution_and_reset():
    history=[{"question":"TB/T2073-2020 零部件表面要求","resolved_query":"TB/T2073-2020 零部件表面要求"}]
    assert "2073-2020" in resolve_query("那检验要求呢",history)[0]
    assert "TBT2073-2010" in resolve_query("那2010年版呢",history)[0]
    assert resolve_query("它的要求呢",[])[1]=="clarify_context"
    assert resolve_query("GB146.2-2020 建筑限界",history)[0]=="GB146.2-2020 建筑限界"


@pytest.mark.parametrize("reply", ["我指的是 TB/T 2073-2020", "前者呢？", "2020年版"])
def test_scope_question_and_short_selection_restore_original_topic(store, tmp_path, reply):
    store.ingest(document(tmp_path,"TB 10075-2000.docx","另一本标准的样例。"+TEXT))
    client = FakeClient()
    pipeline = Pipeline(store, client)
    history = [{"question":"比较TB/T 2073-2020和TB 10075-2000的规定"}]
    pending = "那它对表面缺陷的要求呢？"
    paused = pipeline.answer(pending, history=history, generate=True)
    assert paused["status"] == "clarify_context" and paused["sources"] == [] and not client.calls
    assert paused["clarification_options"] == ["TBT2073-2020","TB10075-2000"]
    still_paused = pipeline.answer("就是它",history=[paused])
    assert still_paused["pending_question"] == pending
    resumed = pipeline.answer(reply,history=[still_paused])
    assert resumed["status"] == "retrieval_only" and pending in resumed["resolved_query"]
    assert {s["document"]["standard"] for s in resumed["sources"]} == {"TBT2073"}


def test_explicit_comparison_and_new_topic_after_clarification(store, tmp_path):
    store.ingest(document(tmp_path,"TB 10075-2000.docx","另一本标准的样例。"+TEXT))
    pipeline = Pipeline(store, FakeClient())
    prior = [{"question":"比较TB/T 2073-2020和TB 10075-2000"}]
    for q in ["两者分别怎样规定表面缺陷？","那两份标准各自怎样描述表面？"]:
        result = pipeline.answer(q,history=prior,evidence_check=False)
        assert {s["document"]["standard"] for s in result["sources"]} == {"TBT2073","TB10075"}
    paused = pipeline.answer("它对表面缺陷有什么要求？",history=prior)
    assert pipeline.answer("该标准分别对表面和外形有什么要求？",history=prior)["status"] == "clarify_context"
    paired = pipeline.answer("两者都查",history=[paused],evidence_check=False)
    assert {s["document"]["standard"] for s in paired["sources"]} == {"TBT2073","TB10075"}
    new_topic = "依据TB 10075-2000，查阅表面光洁度。"
    assert resolve_query(new_topic,[paused]) == (new_topic,None)


def test_scope_choice_preserves_edition_ambiguity_and_explicit_year_change():
    previous = {"status":"clarify_context","clarification_options":["TBT2073-2010","TBT2073-2020"],
                "pending_question":"它怎样规定表面质量？","resolved_query":"它怎样规定表面质量？"}
    assert resolve_query("TB/T2073",[previous])[1] == "clarify_context"
    assert resolve_query("2030版",[previous])[1] == "clarify_context"
    assert resolve_query("后者",[previous]) == ("TBT2073-2020 它怎样规定表面质量？",None)
    assert resolve_query("那2010年版呢？",[{"resolved_query":"TBT2073-2020 表面质量"}])[0].startswith("TBT2073-2010")


def test_embedding_resume_and_model_identity(store):
    client=FakeClient()
    assert store.embed_pending(client)["embedded"]==1
    assert store.embed_pending(client)["embedded"]==0
    for mode in ["dense","hybrid"]:
        assert Pipeline(store,client).answer("表面裂纹要求",mode=mode)["status"]=="retrieval_only"
    changed=Store(replace(store.settings,embedding_model="new-model"))
    r=Pipeline(changed,client).answer("表面裂纹要求",mode="hybrid")
    assert r["status"]=="api_error" and r["error_code"]=="index_not_ready"


def test_no_partial_batch_on_vector_mismatch(store):
    class Broken(FakeClient):
        def embed(self,texts): return []
    with pytest.raises(APIError): store.embed_pending(Broken())
    assert all(r["vector"] is None for r in store.records())


def test_deepseek_wire_contract(settings):
    def respond(request):
        assert str(request.url)=="https://api.deepseek.com/chat/completions"
        assert request.headers["authorization"]=="Bearer test-key"
        data=json.loads(request.content)
        assert data["model"]=="deepseek-flash" and data["response_format"]=={"type":"json_object"}
        assert data["thinking"]=={"type":"disabled"}
        return httpx.Response(200,json={"choices":[{"finish_reason":"stop","message":{"content":'{"status":"insufficient","claims":[]}'}}]})
    client=ModelClient(settings,httpx.MockTransport(respond))
    assert client.chat("JSON system","question")[0]["status"]=="insufficient"


@pytest.mark.parametrize("code",[401,429,500])
def test_api_errors_redacted(settings,code):
    client=ModelClient(settings,httpx.MockTransport(lambda r:httpx.Response(code,text="test-key secret-body")))
    with pytest.raises(APIError) as e: client.chat("s","p")
    assert e.value.code==f"http_{code}" and "test-key" not in str(e.value) and "secret-body" not in str(e.value)


def test_timeout_is_error_not_refusal(settings,store):
    def fail(r): raise httpx.ReadTimeout("secret-url")
    client=ModelClient(settings,httpx.MockTransport(fail))
    r=Pipeline(store,client).answer("表面裂纹要求",generate=True)
    assert r["status"]=="api_error" and r["error_code"]=="timeout"


@pytest.mark.parametrize("body",[{}, {"choices":[{"message":{"content":""}}]}, {"choices":[{"message":{"content":"not json"}}]}])
def test_bad_response(settings,body):
    client=ModelClient(settings,httpx.MockTransport(lambda r:httpx.Response(200,json=body)))
    with pytest.raises(APIError): client.chat("s","p")


def test_embedding_response_reorders_and_validates(settings):
    client=ModelClient(settings,httpx.MockTransport(lambda r:httpx.Response(200,json={"data":[{"index":1,"embedding":[0,1]},{"index":0,"embedding":[1,0]}]})))
    assert client.embed(["a","b"])==[[1,0],[0,1]]
    with pytest.raises(APIError): client.embed(["only one"])


def test_evaluation_matches_quote_not_just_page(store,tmp_path):
    source=store.records()[0]
    gold={"document_id":source["document_id"],"location":source["location"],"quote":TEXT[:20]}
    assert retrieval_metrics([source],[gold])["recall_at_5"]==1
    assert retrieval_metrics([source],[{**gold,"quote":"完全不同的条文内容"}])["recall_at_5"]==0
    dataset=tmp_path/"questions.jsonl"
    dataset.write_text(json.dumps({"question_id":"q1","question":"表面裂纹要求","answerable":True,"evidence_units":[gold]})+"\n")
    output=tmp_path/"results.jsonl"
    summary=run_evaluation(Pipeline(store,FakeClient()),dataset,output)
    assert summary["metrics"]["recall_at_5"]==1 and summary["questions"]==1
    assert json.loads(output.read_text(encoding="utf-8"))["manual_grade"]["answer_correct"] is None
    with pytest.raises(ValueError): run_evaluation(Pipeline(store,FakeClient()),dataset,output)


def test_streamlit_question_flow(store,monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("OCS_DB_PATH",str(store.settings.db_path))
    app=Path(__file__).resolve().parents[1]/"app.py"
    at=AppTest.from_file(str(app),default_timeout=15).run()
    assert not at.exception
    at.chat_input[0].set_value("TB/T 2073-2020 表面裂纹要求").run()
    assert not at.exception
    assert at.session_state["history"][-1]["status"]=="retrieval_only"
    assert any("段落1" in e.label for e in at.expander)
    at.chat_input[0].set_value("那2010年版呢").run()
    assert at.session_state["history"][-1]["status"]=="missing_edition"
    next(b for b in at.button if b.label=="清空本次对话").click().run()
    assert at.session_state["history"]==[]

def test_complete_question_vs_pronoun(store):
    p=Pipeline(store, object())
    r=p.answer("是否需要进行紧固力矩试验？")
    assert r["status"] != "clarify_context"
    assert p.answer("它有什么要求？")["status"]=="clarify_context"
    assert p.answer("是否适用？")["status"]=="clarify_context"


def test_fullwidth_id_keeps_original_text_and_a1_family(store,tmp_path):
    store.ingest(document(tmp_path,"GB T 2222-2020.docx",TEXT+"其它。"))
    question="ＴＢ／Ｔ ２０７３（２０１０） 表面裂纹要求 ±３％、≥６００ ｍｍ"
    r=Pipeline(store,object()).answer(question,edition_filter=False,evidence_check=False)
    assert r["question"]==question and "±３％、≥６００ ｍｍ" in r["resolved_query"]
    assert {s["document"]["standard"] for s in r["sources"]}=={"TBT2073"}


def test_explicit_choice_and_comparison(store):
    p=Pipeline(store,object())
    assert p.answer("TB/T2073（2010）或TB/T2073:2020的表面要求")["status"]=="clarify_edition"
    assert p.answer("对比TB/T2073（2010）与TB/T2073:2020的表面要求")["status"]=="missing_edition"
    assert p.answer("TB/T2073 2026年11月现场裂纹")["status"]!="missing_edition"
    assert p.answer("TB/T2073 2010 mm 表面裂纹")["status"]!="missing_edition"
    assert standards("Ｑ／ＣＲ ９７９．１７：２０２３")==[("QCR979.17","2023")]
