"""Disposable test fixtures only. No records are written into the user's evidence folder."""
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import pymupdf as fitz
from preflight import audit, blank
from assemble_submission import assemble


def check():
    at=date(2020,7,1)
    with TemporaryDirectory() as directory:
        root=Path(directory)
        manifest=root/"fixture.json"
        item=blank()

        def verify():
            manifest.write_text(json.dumps(item),encoding="utf8")
            return audit(manifest,at)

        def make_pdf(name,n=1):
            with fitz.open() as doc:
                for i in range(n):
                    page=doc.new_page()
                    page.insert_text((50,70),"TEST FIXTURE ONLY " + name)
                    if name=="cover":
                        page.insert_link({"kind":fitz.LINK_URI,"uri":item["one_drive_url"],
                                          "from":fitz.Rect(50,40,200,80)})
                doc.save(root/(name+".pdf"))
            return name+".pdf"

        assert not verify()["ready_for_file_check"] and verify()["complete_rows"]==0
        item.update(assessor="Test Fixture",access_confirmed_by="Test",access_checked_date="2020-04-01",
                    one_drive_url="https://test.sharepoint.com/nonexistent-fixture",
                    institutional_access_checked=True,cover_approvals_checked=True,declaration_checked=True,
                    human_review_status_disclosed=True,personal_reflection_confirmed=True)
        item.update(cover_pdf=make_pdf("cover"),signed_declaration_pdf=make_pdf("declaration"),
                    technical_report_pdf=make_pdf("report",5))
        for i,row in enumerate(item["review_documents"]):
            meeting=date(2020,1,1)+timedelta(days=7*i)
            row.update(meeting_date=str(meeting),teams_shared_date=str(meeting+timedelta(days=1)),
                       approval_date=str(meeting+timedelta(days=3)),approval_method="fixture",
                       evidence_note="fixture",meeting_and_actions_checked=True,reflection_checked=True,
                       slide_checked=True,pdf=make_pdf("rd"+str(i),2))
        valid=verify()
        assert valid["ready_for_file_check"] and valid["complete_rows"]==10 and not valid["warnings"],valid
        out=root/"test.pdf"
        assembled=assemble(manifest,out)
        assert assembled["pages"]==27 and assembled["review_documents"]==10
        try:
            assemble(manifest,out)
        except FileExistsError:
            pass
        else:
            raise AssertionError("overwrote an existing review file")
        row=item["review_documents"][0]
        saved=dict(row)
        row.update(teams_shared_date="2020-01-08",approval_date="2020-01-09")
        assert len(verify()["warnings"])==1
        row.update(saved)
        for key,value in [("approval_date","2027-01-01"),("approval_date","2019-12-31"),
                          ("pdf",item["review_documents"][1]["pdf"]),("pdf",make_pdf("size",3)),
                          ("approval_method","Pending"),("number",2),("pdf",make_pdf("WORKING TEMPLATE")),
                          ("meeting_and_actions_checked",False)]:
            row[key]=value
            assert not verify()["ready_for_file_check"],key
            row.update(saved)
        item["one_drive_url"] = "https://test.sharepoint.com/unrelated"
        assert not verify()["ready_for_file_check"]
        print("OK: blank, full, ordering, page limits, dates, late warning, repeated files, template, link, checks, protected output")


if __name__=="__main__":
    check()
