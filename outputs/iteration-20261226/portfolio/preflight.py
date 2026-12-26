"""Local Portfolio evidence checklist. Never guesses a date, signature or Teams approval."""
from pathlib import Path
from datetime import date, timedelta
from hashlib import sha256
import argparse
import json
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIVATE = ROOT / "project/qa_system/runtime/submission"
sys.path.insert(0, str(ROOT / "outputs/closing/portfolio"))


def blank():
    rows = [dict(number=i, meeting_date="", teams_shared_date="", approval_date="",
                 approval_method="", evidence_note="", pdf="",
                 meeting_and_actions_checked=False, slide_checked=False, reflection_checked=False)
            for i in range(1, 11)]
    return dict(assessor="", one_drive_url="", access_confirmed_by="", access_checked_date="",
                cover_pdf="", signed_declaration_pdf="", technical_report_pdf="", supplement_pdf="",
                declaration_checked=False, cover_approvals_checked=False,
                institutional_access_checked=False, human_review_status_disclosed=False,
                personal_reflection_confirmed=False, review_documents=rows)


def audit(manifest, now=None):
    from pypdf import PdfReader
    today = now or date.today()
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    issues, warnings = [], []
    hashes = set()

    def text(row, key, prefix=""):
        value = row.get(key)
        if not isinstance(value, str) or value.strip().lower() in {
                "", "-", "tbd", "pending", "unknown", "to confirm", "待定", "待核实"}:
            issues.append(prefix + key)
            return ""
        return value.strip()

    def check_date(row, key, prefix=""):
        value = text(row, key, prefix)
        if value:
            try:
                when = date.fromisoformat(value)
                if when > today:
                    raise ValueError
                return when
            except ValueError:
                issues.append(prefix+key+" invalid or future")
        return None

    def pdf(row, key, limit, prefix=""):
        value = text(row, key, prefix)
        if not value:
            return
        path = (manifest.parent/value).resolve()
        if not path.is_file() or path.suffix.lower() != ".pdf":
            issues.append(prefix+key+" missing PDF")
            return
        fingerprint = sha256(path.read_bytes()).hexdigest()
        if fingerprint in hashes:
            issues.append(prefix+key+" repeated file")
        hashes.add(fingerprint)
        try:
            reader = PdfReader(path)
            if not reader.pages or limit and len(reader.pages) > limit:
                issues.append(prefix+key+" page count")
            if key == "pdf" and any("WORKING TEMPLATE" in (p.extract_text() or "") for p in reader.pages):
                issues.append(prefix+"blank template")
            if key == "cover_pdf":
                cover = " ".join(reader.pages[0].extract_text().lower().split())
                if " ".join(data["assessor"].lower().split()) not in cover:
                    issues.append("assessor absent from cover")
                links = [(ref.get_object().get("/A") or {}).get("/URI")
                         for ref in reader.pages[0].get("/Annots", [])]
                if data.get("one_drive_url") not in links:
                    issues.append("video link absent from cover")
        except Exception as exc:
            issues.append(prefix+key+" cannot inspect ("+type(exc).__name__+")")

    for key in ("assessor", "access_confirmed_by"):
        text(data,key)
    url = text(data,"one_drive_url")
    if url:
        u = urlsplit(url)
        host = (u.hostname or "").lower()
        if u.scheme != "https" or not (host.endswith(".sharepoint.com") or host in {"1drv.ms","onedrive.live.com"}):
            issues.append("OneDrive address")
    check_date(data,"access_checked_date")
    for key, value in blank().items():
        if value is False and data.get(key) is not True:
            issues.append(key)
    for key, limit in (("cover_pdf",1),("signed_declaration_pdf",1),("technical_report_pdf",7)):
        pdf(data,key,limit)
    if data.get("supplement_pdf"):
        pdf(data,"supplement_pdf",None)
    rows = data.get("review_documents",[])
    if not isinstance(rows,list) or [r.get("number") for r in rows] != list(range(1,11)):
        return dict(ready_for_file_check=False,complete_rows=0,issues=issues+["Need ten rows in order"],warnings=warnings)
    dates = []
    for i,row in enumerate(rows,1):
        prefix=f"RD{i:02d} "
        dates.append(check_date(row,"meeting_date",prefix))
        if i>1 and all(dates[-2:]) and dates[-2]>dates[-1]:
            issues.append(prefix+"out of sequence")
    for i,row in enumerate(rows,1):
        prefix=f"RD{i:02d} "
        meeting=dates[i-1]
        shared=check_date(row,"teams_shared_date",prefix)
        approval=check_date(row,"approval_date",prefix)
        if shared and meeting and shared < meeting:
            issues.append(prefix+"shared before meeting")
        if approval and shared and approval < shared:
            issues.append(prefix+"approved before sharing")
        if i<10 and dates[i] and shared and shared > dates[i]-timedelta(days=1):
            warnings.append(prefix+"late Teams handover, retain actual dates and discuss with supervisor")
        for key in ("approval_method","evidence_note"):
            text(row,key,prefix)
        for key in ("meeting_and_actions_checked","slide_checked","reflection_checked"):
            if row.get(key) is not True:
                issues.append(prefix+key)
        pdf(row,"pdf",2,prefix)
    return dict(ready_for_file_check=not issues, complete_rows=sum(
        not any(x.startswith(f"RD{i:02d} ") for x in issues) for i in range(1,11)),
        issues=issues, warnings=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init","check","assemble"])
    parser.add_argument("--manifest",type=Path,default=PRIVATE/"manifest.json")
    parser.add_argument("--out",type=Path,default=PRIVATE/"OCS_for_final_readthrough.pdf")
    args = parser.parse_args()
    target=args.manifest.resolve()
    if args.action=="init":
        if not target.is_relative_to(PRIVATE.resolve()):
            raise SystemExit("Store this record under the ignored submission directory.")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8") as f:
            json.dump(blank(),f,ensure_ascii=False,indent=2)
        print(target)
        return
    result=audit(target)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if not result["ready_for_file_check"]:
        raise SystemExit(1)
    if args.action=="assemble":
        from assemble_submission import assemble
        if not args.out.resolve().is_relative_to(PRIVATE.resolve()):
            raise SystemExit("Use the ignored submission directory for the review copy.")
        print(assemble(target,args.out))


if __name__=="__main__":
    main()
