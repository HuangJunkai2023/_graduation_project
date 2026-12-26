"""Click through the actual student forms with an invented school booklet in a disposable folder."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys

from docx import Document
from streamlit.testing.v1 import AppTest

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[1]
SCREEN = BASE.parent/"midterm-2027-01-04/source/manual_review.py"
sys.path.insert(0, str(ROOT/'project/qa_system'))
from ocs_qa import student


def mock_packet(tmp):
    doc = Document()
    doc.add_paragraph("Fictional school club. Use a blue notebook.")
    book = tmp/"fictional.docx"
    doc.save(book)
    digest = sha256(book.read_bytes()).hexdigest()
    question = dict(question_id="test-008", group_id="only-test", split="test",
                    category="term", question="Which colour is the fictional club notebook?",
                    history=[], answerable=True, reference_answer="Blue.", required_facts=["blue"],
                    evidence_units=[dict(document_id=digest, location="段落1", quote="Use a blue notebook.")],
                    unanswerable_reason="", requested_standard="SCHOOL", requested_edition="2020",
                    edition_stratum="available", expected_action="answer")
    task = dict(blind_id="sample-only", question_id="test-008", answerable=True,
                question_snapshot=question, run_slots=[dict(question_id="test-008",run_file="B3.jsonl")],
                result=dict(answer="Blue.", status="answered", sources=[],
                            claims=[dict(text="The notebook is blue.",
                                         citations=[dict(source=1, quote="Use a blue notebook.")])]))
    return student.Packet("fiction", [question], [task], [], {digest:dict(path=str(book), name=book.name)},
                          {"pilot":["test-008"]}, tmp/"temporary")


def one(items, label):
    rows = [w for w in items if w.label.startswith(label)]
    assert len(rows)==1, (label,[str(w.label) for w in items])
    return rows[0]


def exercise(tmp):
    packet = mock_packet(tmp)
    original = student.Review.record
    def sandbox(reviewer, *args, **kwargs):
        assert reviewer.root.resolve() == (tmp/"temporary").resolve()
        assert reviewer.p.freeze == "fiction"
        return original(reviewer, *args, **kwargs)
    with patch.object(student,"packet",return_value=packet), patch.object(student.Review,"record",sandbox):
        ui = AppTest.from_file(str(SCREEN), default_timeout=18).run()
        assert not ui.exception and not packet.local.exists()
        one(ui.sidebar.text_input,"实际复核人姓名").set_value("INVENTED UI TEST")
        one(ui.radio,"题意").set_value("通过")
        one(ui.text_area,"判定依据").set_value("Synthetic booklet, first paragraph, blue.")
        one(ui.button,"保存本项").click().run()
        assert not ui.exception and not ui.error and student.Review(packet).ready=={"test-008"}
        one(ui.sidebar.radio,"复核阶段").set_value("grade").run()
        assert not ui.exception and not one(ui.button,"保存本项").disabled
        one(ui.button,"保存本项").click().run()
        assert ui.error and not student.Review(packet).grades
        one(ui.radio,"回答完整").set_value(True)
        one(ui.radio,"误拒答").set_value(False)
        one(ui.radio,"使用非请求").set_value(False)
        one(ui.radio,"第 1 条主张").set_value(True)
        one(ui.selectbox,"主要问题").set_value("none")
        one(ui.text_area,"判定依据").set_value("Synthetic passage 1 says blue, all details supported.")
        one(ui.button,"保存本项").click().run()
        assert not ui.exception and not ui.error
        reopened = student.Review(packet)
        assert reopened.grades[0]["claim_support"] == [True] and reopened.grades[0]["correct"]
        assert reopened.grades[0]["justified_refusal"] is None
        assert len(reopened.elapsed)==2 and len(reopened.ready)==1 and reopened.people=={"INVENTED UI TEST"}
        one(ui.sidebar.checkbox,"包含已完成项").check().run()
        assert not ui.exception and one(ui.selectbox,"待办记录").value=="sample-only"


if __name__=="__main__":
    with TemporaryDirectory(prefix="fictional-form-") as folder:
        exercise(Path(folder))
    assert not Path(folder).exists()
    receipt=dict(fixture="invented school notebook, one isolated question, no current research inputs",
                 reference_saved=True, empty_form_blocked=True, claim_saved=True,
                 saved_decisions_reloaded=True, disposable_directory_removed=True,
                 real_student_decisions=0, provider_calls=0)
    (BASE/"checks/review-smoke.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf8", newline="\n")
    print(receipt)
