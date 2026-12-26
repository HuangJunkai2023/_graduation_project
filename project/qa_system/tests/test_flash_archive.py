"""Public seams: the visible defaults, saved pair identity and the display/hold boundary.
These tests never send model requests or use private corpus material.
"""
from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_default_desktop_is_local_and_generation_starts_on_flash(monkeypatch, tmp_path):
    monkeypatch.setenv("OCS_DB_PATH", str(tmp_path / "isolated.sqlite3"))
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-v4-pro")
    app = Path(__file__).resolve().parents[1] / "app.py"
    ui = AppTest.from_file(str(app), default_timeout=20).run()
    assert not ui.exception
    assert ui.toggle[0].value is False
    assert next(s for s in ui.selectbox if s.label=="检索方式").value == "关键词 BM25"
    ui.toggle[0].set_value(True).run()
    assert not ui.exception
    assert next(s for s in ui.selectbox if s.label=="问答模型").value == "deepseek-flash"


def test_pair_tab_waits_for_explicit_selection_and_preserves_local_mode(monkeypatch, tmp_path):
    monkeypatch.setenv("OCS_DB_PATH", str(tmp_path / "isolated.sqlite3"))
    app = Path(__file__).resolve().parents[1] / "app.py"
    ui = AppTest.from_file(str(app), default_timeout=20).run()
    assert not ui.exception
    assert "Flash 同题对照" in [tab.label for tab in ui.tabs]
    assert next(s for s in ui.selectbox if s.label == "对照题号").value == "test-003"
    assert any(b.label == "查看两份回答" for b in ui.button)
    assert not any("归档文件缺失" in t.value for t in ui.warning)
    assert ui.session_state["history"] == [] and not ui.toggle[0].value


def test_no_silent_network_fallback_for_an_unknown_or_missing_archive(tmp_path):
    import pytest
    from ocs_qa.flash_archive import read_flash_pair
    with pytest.raises(ValueError):
        read_flash_pair("../not-an-item", tmp_path)
    with pytest.raises(FileNotFoundError):
        read_flash_pair("test-003", tmp_path)
    assert not list(tmp_path.iterdir())
