"""User-visible contracts with synthetic text and a simulated model endpoint."""
import json

import httpx
import pytest
from docx import Document
from ocs_qa.api import ModelClient
from ocs_qa.config import Settings
from ocs_qa.pipeline import Pipeline
from ocs_qa.store import Store

TEXT = "试验仪器的精度应优于±3%，其余条件按试验程序记录。"


def example(tmp_path, text=TEXT, statement="仪器精度应优于±3%。", status="answered", missing="", **kw):
    settings = Settings(db_path=tmp_path / "test.sqlite3", chat_model="deepseek-v4-pro", chat_key="sim")
    db = Store(settings)
    doc = Document()
    doc.add_paragraph(text)
    file = tmp_path / "TB T 9000-2020.docx"
    doc.save(file)
    db.ingest(file, allow_cloud=True)
    def respond(request):
        assert json.loads(request.content)["model"] == "deepseek-v4-pro"
        message = {"status": status, "missing": missing, "claims": [
            {"text": statement, "citations": [{"source": 1, "quote": text}]}], **kw}
        return httpx.Response(200, json={"model": "deepseek-v4-pro", "choices": [
            {"finish_reason": "stop", "message": {"content": json.dumps(message)}}]})
    return Pipeline(db, ModelClient(settings, httpx.MockTransport(respond)))


def ask(p):
    return p.answer("TB/T 9000-2020 试验仪器的精度", generate=True)


def test_rejects_new_quantity_even_with_real_quote(tmp_path):
    r = ask(example(tmp_path, statement="仪器精度应优于±30%。"))
    assert r["status"] == "invalid_quantity" and "30%" not in r["answer"] and not r["claims"]


def test_cached_index_cannot_bypass_cloud_revocation(tmp_path):
    p = example(tmp_path)
    assert ask(p)["returned_model"] == "deepseek-v4-pro"
    other_session = Store(p.settings)
    other_session.set_cloud_permission([d["id"] for d in other_session.documents()], False)
    assert ask(p)["status"] == "cloud_permission_required"


def test_bare_year_after_ambiguity_keeps_the_topic(tmp_path):
    p = example(tmp_path)
    doc = Document()
    doc.add_paragraph(TEXT + "历史版本。")
    file = tmp_path / "TB T 9000-2010.docx"
    doc.save(file)
    p.store.ingest(file)
    pending = p.answer("TB/T 9000 试验仪器的精度要求")
    assert pending["status"] == "clarify_edition"
    resumed = p.answer("2010版", history=[pending])
    assert "试验仪器" in resumed["resolved_query"]
    assert {s["document"]["year"] for s in resumed["sources"]} == {"2010"}


@pytest.mark.parametrize("source,claim,expected", [
    ("滑移值为 1. 5 mm。","滑移值为1.5 mm。","answered"),
    ("速度不高于 10 km/ h。","速度不高于10 km/h。","answered"),
    ("时间应在 10 m in 内。","时间应在10 min内。","answered"),
    ("时间应在 10 m in 内。","时间应在10 m内。","invalid_quantity"),
    ("精度优千士3%。","精度优于±3%。","invalid_quantity"),
    ("仪器精度优于±3%。","精度优于3 N·m。","invalid_quantity"),
    ("精度优于±3%。","仪器精度优于±3%。","answered"),
])
def test_reader_checks_quantities_even_with_extraction_noise(tmp_path,source,claim,expected):
    p = example(tmp_path, text="试验仪器的精度说明。" + source, statement=claim)
    r = ask(p)
    assert r["status"] == expected
    if expected == "answered":
        assert r["claims"][0]["citations"][0]["quote"].endswith(source)


def test_no_inference_for_an_unresolved_reference_to_an_earlier_edition(tmp_path):
    r = example(tmp_path).answer("按上面那一版，允许的公差是多少？",generate=True)
    assert r["status"] == "clarify_context" and "requested_model" not in r


def test_zoom_prefers_specific_instrument_over_a_generic_repeat(tmp_path):
    from hashlib import sha256
    from ocs_qa.reader import preview
    import pymupdf
    path = tmp_path / "example.pdf"
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((55, 68), "紧固力矩", fontname="china-s")
        page.insert_text((55, 510), "扭矩测试仪精度", fontname="china-s")
        doc.save(path)
    src = {"document":{"id":sha256(path.read_bytes()).hexdigest(), "path":str(path)}, "page":1,
           "text":"紧固力矩。测量扭矩测试仪精度。"}
    img, anchor = preview(src, "紧固力矩试验的扭矩测试仪精度如何？")
    assert img.startswith(b"\x89PNG") and anchor == "扭矩测试仪精度"
    path.write_bytes(b"modified")
    with pytest.raises(ValueError):
        preview(src, "紧固力矩")


def test_invalid_numeric_claim_cannot_smuggle_a_second_malformed_claim(tmp_path):
    from ocs_qa.reader import check_for_display
    bad = {"text":"30%", "citations":[{"source":1, "quote":TEXT}]}
    assert not check_for_display({"status":"answered","claims":[bad, {}]},[{"source":1,"text":TEXT}])["claims"]


def test_unregistered_or_unavailable_record_never_generates_a_replacement(tmp_path):
    from ocs_qa.replay import load_example
    with pytest.raises(ValueError):
        load_example("test-999","deepseek-v4-pro",tmp_path)
    with pytest.raises(FileNotFoundError):
        load_example("test-003","deepseek-v4-pro",tmp_path)


def test_session_export_does_not_expose_local_paths_or_passages(tmp_path):
    from ocs_qa.library_ui import export_turn
    e = export_turn(example(tmp_path).answer("TB/T9000-2020 仪器精度"))
    assert e["sources"] and e["sources"][0]["location"] == "段落1"
    assert "document" not in e["sources"][0] and "text" not in e["sources"][0]
    assert "retrieved_sources" not in e and str(tmp_path) not in str(e)


def test_session_export_shortens_long_quotes_without_changing_display(tmp_path):
    from hashlib import sha256
    from ocs_qa.library_ui import export_turn
    source = TEXT + "仅供本机检查。" * 60 + "此处不应导出"
    turn = ask(example(tmp_path, text=source))
    exported = export_turn(turn)
    citation = exported["claims"][0]["citations"][0]
    assert citation == {"source": 1, "quote": source[:80], "quote_truncated": True,
                        "quote_length": len(source), "quote_sha256": sha256(source.encode()).hexdigest()}
    assert "此处不应导出" not in json.dumps(exported, ensure_ascii=False)
    assert turn["claims"][0]["citations"][0]["quote"] == source


def test_session_export_bounds_all_quotes_per_turn_and_keeps_short_citations():
    from ocs_qa.library_ui import export_turn
    claims = [{"text":"合成回答", "citations":[{"source":1, "quote":TEXT}]} for _ in range(20)]
    exported = export_turn({"sources":[], "claims":claims})
    cites = [claim["citations"][0] for claim in exported["claims"]]
    assert cites[0]["quote"] == TEXT and not cites[0]["quote_truncated"]
    assert sum(len(c["quote"]) for c in cites) == 240
    assert all(c["source"] == 1 and c["quote_sha256"] for c in cites)
    assert cites[-1]["quote"] == "" and cites[-1]["quote_truncated"]
