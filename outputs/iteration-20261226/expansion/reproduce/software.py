"""Build a source-only ZIP from the audited source allowlist, with no documents or credentials."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REFERENCE = ROOT / "outputs/midterm-2027-01-04/OCS_QA_source.zip"
TARGET = HERE / "OCS_Flash_QA_Source.zip"
ORIGINAL = "e211031c4016e00e61d4b4bbea909a56eed27603d814207587e8203dafe52909"
EXTRA = ["project/qa_system/ocs_qa/flash_archive.py", "project/qa_system/tests/test_flash_archive.py"]
NOTICE = """
## December 26 Flash addition

The live UI starts in local-only mode. When generation is enabled, its default
model is deepseek-flash. The paired view only reads the original local archive
of 80 D0/B3 pairs. A clean copy will report that the archive is unavailable.
It will never send a request to fill the gap. Use the bundled synthetic example
to verify the software. Use the separate public tables to recompute the study.
"""


def sha(value):
    return hashlib.sha256(value).hexdigest()


def build():
    assert sha(REFERENCE.read_bytes()) == ORIGINAL
    with ZipFile(REFERENCE) as source:
        files = {p: source.read(p) for p in source.namelist()}
    assert len(files) == 64
    files["START_HERE.md"] += NOTICE.encode("utf8")
    files.update({name: b"" for name in EXTRA})
    changes = set(EXTRA + ["project/qa_system/app.py", "project/qa_system/README.md"])
    for path, old in list(files.items()):
        if path != "START_HERE.md":
            assert path.startswith("project/qa_system/") and not (ROOT/path).is_symlink()
            data = (ROOT/path).read_bytes()
            assert path in changes or data.replace(b"\r\n",b"\n") == old.replace(b"\r\n",b"\n"), path
            files[path] = data if path in changes else old
        data = files[path]
        assert not re.search(rb"\bsk-[a-zA-Z0-9_-]{18,}", data), path
        if path.endswith(".env.example"):
            assert not any(row.partition("=")[2].strip() for row in data.decode("utf8").splitlines()
                           if "API_KEY=" in row)
        assert not set(Path(path).parts) & {"runtime",".env",".git","__pycache__",".venv-win"}
    with ZipFile(TARGET,"w") as z:
        for name,contents in sorted(files.items()):
            zi = ZipInfo(name, (2026,12,26,0,0,0))
            zi.compress_type = ZIP_DEFLATED
            zi.create_system = 0
            z.writestr(zi,contents)
    with ZipFile(TARGET) as z:
        assert z.testzip() is None and all(z.read(p)==v for p,v in files.items())
    proof = dict(software_sha256=sha(TARGET.read_bytes()),predecessor=ORIGINAL,
                 input_files=len(files),changed_or_added=sorted(changes),start_guide_appended=True,
                 contains_original_standards=False,contains_env=False,generated_credentials=False)
    (HERE/"software.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf8",newline="\n")
    print(proof)


if __name__=="__main__":
    build()
