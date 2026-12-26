import sqlite3

import pytest

from ocs_qa.config import Settings
from ocs_qa import protection
from ocs_qa.store import Store
from ocs_qa.study import _atomic_jsonl


def test_frozen_store_read_only_and_demo_independent(tmp_path, monkeypatch):
    study = tmp_path / "research"
    monkeypatch.setattr(protection,"RESEARCH",study)
    monkeypatch.setattr(protection,"DEMO",tmp_path / "demo/kb.sqlite3")
    settings=Settings(db_path=study/"kb.sqlite3")
    Store(settings)
    seal=study/"freezes/closing-v1/manifest.json"
    seal.parent.mkdir(parents=True)
    seal.write_text("{}")
    original=settings.db_path.read_bytes()
    with pytest.raises(sqlite3.OperationalError), Store(settings).connect() as db:
        db.execute("DELETE FROM documents")
    with pytest.raises(ValueError,match="封存"):
        _atomic_jsonl(study/"scoring/grades.jsonl",[])
    demo=Store(protection.demo_settings(settings))
    with demo.connect() as db:
        db.execute("INSERT INTO imports(payload) VALUES ('{}')")
    assert Store(protection.demo_settings(settings)).import_reports()==[{}]
    assert settings.db_path.read_bytes()==original


def test_revocation_before_next_batch(tmp_path):
    import json
    store=Store(Settings(db_path=tmp_path/"kb",embedding_model="test"))
    with store.connect() as db:
        for i in ("a","b"):
            data=json.dumps({"id":i,"allow_cloud":True,"text":i,"document_id":i})
            db.execute("INSERT INTO documents VALUES(?,?)",(i,data))
            db.execute("INSERT INTO chunks VALUES(?,?,?)",(i,i,data))
    class Client:
        def embed(self,texts):
            assert texts==["a"]
            store.set_cloud_permission(["b"],False)
            return [[1,2]]
    assert store.embed_pending(Client(),batch_size=1)=={"embedded":1,"blocked_chunks":1}
