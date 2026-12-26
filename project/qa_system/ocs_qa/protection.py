"""Keep the historical study immutable while the reading room stays writable."""
from contextlib import closing
from dataclasses import replace
from pathlib import Path
import os
import sqlite3
import tempfile

from .config import APP_ROOT

RESEARCH = APP_ROOT / "runtime/research"
DEMO = APP_ROOT / "runtime/demo/kb.sqlite3"


def protected(path):
    """The original research tree becomes read-only after its first formal freeze."""
    path = Path(path).resolve()
    return ((RESEARCH / "freezes/closing-v1/manifest.json").is_file()
            and (path.is_relative_to(RESEARCH.resolve())
                 or (path.is_file() and (RESEARCH / "kb.sqlite3").is_file()
                     and path.samefile(RESEARCH / "kb.sqlite3"))))


def writable(path):
    if protected(path):
        raise ValueError("历史研究目录已封存。请使用演示副本、本人复核或独立实验目录。")


def read_db(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True, timeout=30)


def demo_settings(settings):
    """Seed once via SQLite backup. Never replace a previously edited demo DB."""
    if not protected(settings.db_path):
        return settings
    writable(DEMO)
    if not DEMO.exists():
        DEMO.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=DEMO.parent) as tmp:
            snapshot = Path(tmp) / "seed.sqlite3"
            with closing(read_db(settings.db_path)) as src, closing(sqlite3.connect(snapshot)) as dst:
                src.backup(dst)
                if dst.execute("PRAGMA quick_check").fetchone() != ("ok",):
                    raise ValueError("演示副本完整性检查未通过。")
            try:
                os.link(snapshot, DEMO)  # atomic, including concurrent first starts
            except FileExistsError:
                pass
    writable(DEMO)
    return replace(settings, db_path=DEMO)
