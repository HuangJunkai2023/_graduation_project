"""Assemble a private, explicitly allowlisted review bundle. Never collect the runtime folder."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory
from shutil import copyfile
import json
import os
import re

from guide import PATHS, PACKAGE_PATHS, OUT as START
from verify_package import QA, RESEARCH, MANIFEST, archive, check_set, require, safe

E = Path(__file__).resolve().parent
DAY = E.parent
ROOT = E.parents[2]
M = DAY.parent/"midterm-2027-01-04"
STEM = "5.2023115799_黄俊凯_中期检查报告"
ZIP = E/"OCS_Flash_结题审阅包.zip"
WORK = ROOT/"project/qa_system/runtime/iteration-20261226"
PROOF = E/"reproduce"
RESEARCH_INFO = """# Research code reference

This archive contains the study, analysis, evaluation and review sources.
The companion QA source archive provides project/qa_system and the Python
dependencies. Together they contain all 20 frozen design inputs under their
original relative paths. Their hashes are in the public design.json.

Use the two public verifiers next to the review guide to check the published
numbers. Their input tables are included there. No API request is needed.
The files in this nested archive are for source inspection with the companion
tree. Restoring the full research workflow additionally needs the original,
access-controlled source files, execution records and study snapshots.
No original standards, transcripts, developer secrets or grading keys are
distributed. Running the model again is a new experiment and can incur cost.
The output labels in the tables describe preliminary software-assisted judgements.
"""
TABLES = ("breakdown.csv fixed_evidence.csv mechanisms.csv paired.csv reference_groups.csv "
          "repeat.csv robustness.json slots.csv summary.json")
OLDER = ("display-population.csv editions.csv evidence.csv failed-first-attempts.csv intervals.csv "
         "latency.csv pooled-and-category.csv provisional-errors.csv rankings.csv")
PAPERS = ("OCS_Final_Report_Flash_EN","OCS_Submission_Flash_Review_Draft")
SLIDES = ("OCS_Midterm_Flash_EN","OCS_Viva_Flash_EN")
HANDOUTS = ("OCS_Midterm_Flash_CN_EN","OCS_Viva_Flash_CN_EN","OCS_Viva_Flash_QA_CN_EN")
SCRIPTS = ("experiment.py trial.py ledger.py results.py adjudication.py student_outcomes.py flash_review.py "
           "verify_public.py verify_lineage.py export_lineage.py robustness.py PROTOCOL.md SCORING.md "
           "items.csv design.json test_results.py test_archive.py test_robustness.py test_review.py "
           "test_review_changes.py test_review_page.py test_student_outcomes.py test_trial.py test_lineage.py "
           "local_check.py portal_check.py guide.py guide.html.in handouts.py")
CODES = ("design.py supplement.py analyse.py replay_population.py portfolio/preflight.py "
         "portfolio/test_preflight.py repro/verify_snapshots.py")
NOTES = ("README.md PROTOCOL.md SCORING.md 收尾与本人复核.md items.csv design.json "
         "verify_public.py verify_lineage.py robustness.py verify_package.py")
FILENAMES = {
    "":NOTES,
    "tables":TABLES,
    "lineage":"README.md exports.json november.csv december.csv",
    "receipts":"all.json controls.json core.json provisional.json queue.json repeat.json stress.json transfer.json",
    "figures":"answer_rates.svg five_rounds.svg paired_intervals.svg",
    "defense":"handout_checks.json package_checks.json presentation_checks.json 评委复审.md",
    "completion":"paper_checks.json Report_overview.png",
    "school":f"{STEM}.docx {STEM}.pdf checks.json overview.png 填表与中文对照.md",
    "report":"Flash_Defense_CN.html Flash_Defense_CN.pdf Flash_Supplement_EN.html Flash_Supplement_EN.pdf layout.json",
    "demo":("OCS_Flash_Demo_CN.srt OCS_Flash_Demo_EN.srt OCS_Flash_Demo_CN_EN_Script.md "
            "OCS_Flash_Demo_EN_Visual_Draft.mp4 README.md scenes-1.jpg scenes-2.jpg 录音与跟读.html 合并本人录音.cmd mix.py"),
    "demo/checks":"player.json slide-match.json video-build.json video.json",
    "reproduce":("clean-install.json local-ui.json software.json OCS_Flash_QA_Source.zip "
                 "OCS_Flash_Analysis_Source.zip guide.json frozen-identity.json"),
}


def content(path):
    require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(ROOT),path.name)
    data=path.read_bytes()
    if path==M/"validation/grading_audit.json":
        # The first worksheet was issued with Windows newlines, even on LF checkouts.
        return data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")
    if path.suffix.lower()==".cmd":
        return data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")
    return data


def sha(b):
    return sha256(b).hexdigest()


def encode(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode("utf8")


def zbytes(files):
    check_set(files)
    buf=BytesIO()
    with ZipFile(buf,"w") as z:
        for key in sorted(files):
            entry=ZipInfo(key,(2026,12,26,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            z.writestr(entry,files[key],compress_type=ZIP_DEFLATED,compresslevel=6)
    return buf.getvalue()


def source():
    data={"RESEARCH.md":RESEARCH_INFO.encode()}
    files=[E/name for name in SCRIPTS.split()]+[DAY/name for name in CODES.split()]
    files += [M/"source"/n for n in ("manual_review.py","review_report.py","grading_audit.py")]
    files += [M.parent/"midterm-v2/source/midterm_checks.py",DAY/"viva/OCS_Viva_QA_CN_EN.md"]
    for f in files:
        data[f.relative_to(ROOT).as_posix()]=content(f)
    for short in ("november.csv","december.csv","exports.json"):
        p=E/"lineage"/short
        data[p.relative_to(ROOT).as_posix()]=content(p)
    for k in (TABLES.split()+FILENAMES["receipts"].split()):
        p=E/("tables" if k in TABLES.split() else "receipts")/k
        data[p.relative_to(ROOT).as_posix()]=content(p)
    for k in OLDER.split():
        p=DAY/"tables"/k
        data[p.relative_to(ROOT).as_posix()]=content(p)
    return data


def projection():
    if not (ROOT/"project/qa_system/runtime/comparison-v1/freeze.json").is_file():
        # Repacking an archived review copy does not need the closed study data.
        # This is the original linkage receipt. It cannot recreate the private freeze.
        return json.loads(content(PROOF/"frozen-identity.json"))
    from experiment import load,LOCK,canonical_hash,hashed
    plan=load()
    return dict(public_design=hashed(E/"design.json"),private_file=hashed(LOCK),
                canonical_private=canonical_hash(plan),
                description="Checked the public projection against the local freeze. Private manifest and question text omitted.")


def collect(analysis,signature):
    files={}
    for folder,names in FILENAMES.items():
        for n in names.split():
            k=(Path(folder)/n).as_posix()
            if k==RESEARCH:
                files[k]=analysis
            elif k=="reproduce/frozen-identity.json":
                files[k]=signature
            else:
                files[k]=content(E/k)
    for folder,stems,suffixes in [
            ("completion",PAPERS,(".pdf",".docx")),
            ("defense",SLIDES,(".pptx",".pdf","-preview.png")),
            ("defense",HANDOUTS,(".pdf",".md"))]:
        for stem in stems:
            for suffix in suffixes:
                name=folder+"/"+stem+suffix
                files[name]=content(E/name)
    for suffix in (".docx",".pdf"):
        name="Review_Document_Working_Template"+suffix
        files["support/portfolio/"+name]=content(DAY/"portfolio"/name)
    for name in OLDER.split():
        files["support/earlier/"+name]=content(DAY/"tables"/name)
    files["support/grading_audit.json"]=content(M/"validation/grading_audit.json")
    files["support/restoration.json"]=content(DAY/"checks/restoration.json")
    html=content(START)
    guide=json.loads(files["reproduce/guide.json"])
    require(guide["sha256"]==sha(html),"Guide changed since browser check")
    for k,p in PATHS.items():
        html=html.replace(('href="'+p+'/').encode(),('href="'+PACKAGE_PATHS[k]+'/').encode())
    guide["repository_html"]=guide["sha256"]
    guide["sha256"]=sha(html)
    guide["change"]="Relative links retargeted to the local support directory."
    files[START.name]=html
    files["reproduce/guide.json"]=encode(guide)
    return files


def scan(files):
    """Never include secrets in errors or release logs. Check Office ZIP contents too."""
    import zipfile
    markers = re.compile(rb"(?i)\bsk-[a-z0-9_-]{16,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
    def walk(label,raw,depth=0):
        require(depth<6,"Archive nesting")
        require(not markers.search(raw), "Credential-like content in "+label)
        if label.endswith(".env.example"):
            require(not re.search(rb"(?m)^[A-Z0-9_]*API_KEY[ \t]*=[ \t]*[^\s#]",raw.replace(b"\r",b"")),
                    "Nonempty credential example")
        if raw[:2]==b"PK" and zipfile.is_zipfile(BytesIO(raw)):
            with ZipFile(BytesIO(raw)) as z:
                for name in z.namelist():
                    if name.endswith("/"):
                        continue
                    safe(name)
                    walk(label+"/"+name,z.read(name),depth+1)
        elif label.endswith((".html",".md",".csv",".json",".svg",".srt")):
            require(not re.search(rb"(?i)(?:file:///|[a-z]:[\\/])(?:users|_graduation_project)[\\/]",raw),
                    "Machine-specific link in "+label)
    for name,raw in files.items():
        walk(name,raw)


def build():
    WORK.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=WORK,prefix="prepare-flash-release-") as tmp:
        code=source()
        sig=encode(projection())
        contents=collect(zbytes(code),sig)
        scan(contents)
        lines="".join(f"{sha(contents[name])}  {name}\n" for name in sorted(contents))
        contents[MANIFEST]=lines.encode("utf8")
        staged=Path(tmp)/ZIP.name
        staged.write_bytes(zbytes(contents))
        report=archive(staged)
        # Only publish after both the allowlist and the identity tests have passed.
        outpath=E/RESEARCH
        for path,raw in ((outpath,contents[RESEARCH]),(PROOF/"frozen-identity.json",sig),
                         (PROOF/"package-manifest.sha256",contents[MANIFEST])):
            if not path.is_file() or path.read_bytes()!=raw:
                path.write_bytes(raw)
        if ZIP.exists() and sha(ZIP.read_bytes())!=sha(staged.read_bytes()):
            previous=WORK/("OCS-review-"+sha(ZIP.read_bytes())+".zip")
            if not previous.exists():
                copyfile(ZIP,previous)
        os.replace(staged,ZIP)
        print(ZIP.name,ZIP.stat().st_size,sha(ZIP.read_bytes()),report)


if __name__=="__main__":
    build()
