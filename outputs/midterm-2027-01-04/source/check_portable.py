"""Run the actual test suite from a fresh, allowlisted source-only zip, without local credentials."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

OUT = Path(__file__).resolve().parents[1]
QA = OUT.parents[1] / 'project/qa_system'
WORK = QA / 'runtime/midterm-ready'
ZIP = OUT/'OCS_QA_source.zip'
selected = ['.env.example','.streamlit/config.toml','app.py','pyproject.toml','README.md',
            'requirements-lock-windows.txt','review_app.py','start_windows.cmd','start_review.cmd','start_windows.ps1']
for folder in ('ocs_qa','tests','tools'):
    selected.extend(p.relative_to(QA).as_posix() for p in (QA/folder).rglob('*')
                    if p.is_file() and p.suffix in ('.py','.txt') and '__pycache__' not in p.parts)
WORK.mkdir(parents=True,exist_ok=True)
with ZipFile(ZIP,'w') as archive:
    def write(name,raw):
        info=ZipInfo(name,(2026,12,26,0,0,0))
        archive.writestr(info,raw,compress_type=ZIP_DEFLATED)
    for name in sorted(selected):
        assert "runtime/" not in name and Path(name).name != ".env" and not name.startswith("/")
        write("project/qa_system/"+name, (QA/name).read_bytes())
    write("START_HERE.md", """# OCS QA 0.2.0

Python 3.12 on Windows. Use PowerShell from this folder.

    Set-Location project/qa_system
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3.12 -m venv .venv-win
    } else {
        & "$HOME\\anaconda3\\python.exe" -m venv .venv-win
    }
    .\\.venv-win\\Scripts\\python.exe -m pip install -r requirements-lock-windows.txt
    .\\.venv-win\\Scripts\\python.exe -m pip check
    .\\.venv-win\\Scripts\\python.exe -I -B -X utf8 -m pytest -q
    .\\.venv-win\\Scripts\\python.exe -I -X utf8 tools/offline_example.py
    .\\start_windows.cmd

The example builds two fictional school booklet editions and exercises a missing year
and a prohibited-action reversal. It works without railway documents or a cloud account.
Import a permitted PDF or DOCX for your own local BM25 tests. Copy .env.example to .env
for optional online generation or embeddings. The archive omits local records, source standards,
credentials and other repository materials. Source-review and playback features require their
own controlled data and cannot regenerate the research from this source archive alone.
The live working tree and historical study have different code identities.
""".encode())
env={k:v for k,v in os.environ.items() if not k.startswith(("OCS_","DEEPSEEK_","EMBEDDING_","PYTHONPATH"))}
with tempfile.TemporaryDirectory(dir=WORK) as tmp:
    with ZipFile(ZIP) as archive:
        assert not archive.testzip()
        import dotenv
        keys=[v.encode("utf-8") for k,v in dotenv.dotenv_values(QA/'.env').items()
              if k.endswith('_API_KEY') and v and len(v)>7]
        for info in archive.infolist():
            blob=archive.read(info.filename)
            assert all(key not in blob for key in keys)
            assert not any(token in info.filename for token in ("runtime/", "kb.sqlite", ".env/", ".."))
        archive.extractall(tmp)
    cwd=Path(tmp)/'project/qa_system'
    # The installed environment supplies third-party dependencies. Force import of the extracted application.
    check='import pathlib,ocs_qa;assert pathlib.Path(ocs_qa.__file__).resolve().parent == pathlib.Path.cwd()/"ocs_qa"; print(ocs_qa.__version__)'
    subprocess.run([sys.executable,"-X","utf8","-c",check],cwd=cwd,env=env,check=True)
    status=subprocess.check_output([sys.executable,"-X","utf8","-m","ocs_qa","status"],cwd=cwd,env=env)
    assert json.loads(status)["documents"]==0
    example=json.loads(subprocess.check_output([sys.executable,"-I","-B","-X","utf8","tools/offline_example.py"],
                                               cwd=cwd,env=env))
    assert example["synthetic"] and example["provider_calls"]==0
    report=WORK/"portable.xml"
    subprocess.run([sys.executable,"-X","utf8","-m","pytest","-q","--tb=short","--junitxml",str(report)],
                   cwd=cwd,env=env,check=True)
    suite=ET.parse(report).getroot().find("testsuite")
    count=int(suite.get("tests"))
    baseline=json.loads((OUT.parent/'midterm-v2/validation/portable.json').read_text('utf8'))['tests']
    assert count>=baseline and not any(int(suite.get(k)) for k in ('failures','errors','skipped'))
    receipt=dict(file=ZIP.name,sha256=sha256(ZIP.read_bytes()).hexdigest(),
                 environment="Extracted application with existing Windows Python dependencies. Empty local DB. No private .env.",
                 tests=count,seconds=float(suite.get("time")),files=sorted(selected),
                 offline_example=example,configured_key_check="passed" if keys else "no configured keys")
    (OUT/"validation/regression.json").write_text(json.dumps(dict(checked_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),passed=count,previous=baseline,added=count-baseline,failed=0,skipped=0,errors=0,seconds=receipt["seconds"],mode="offline, isolated source ZIP, installed Windows dependencies",source_sha256=receipt["sha256"]),indent=2)+"\n",encoding="utf-8")
    (OUT/"validation/portable.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
