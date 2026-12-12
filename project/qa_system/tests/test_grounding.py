"""User-visible contracts with synthetic text and a simulated model endpoint."""
import json
from dataclasses import replace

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

