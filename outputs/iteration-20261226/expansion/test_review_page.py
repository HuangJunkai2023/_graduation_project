"""Read-only UI tests. Never submit a judgment or enter a name in the student's form."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[3]
APP=ROOT/"outputs/midterm-2027-01-04/source/manual_review.py"
REVIEW=ROOT/"project/qa_system/runtime/comparison-v1/review"


def choice(items,name):
    return next(i for i in items if i.label==name)


def snapshot():
    return sorted((p.relative_to(REVIEW).as_posix(),p.stat().st_mtime_ns,p.stat().st_size)
        for name in ("student","student-results") for p in (REVIEW/name).rglob("*.json"))


@unittest.skipUnless((REVIEW/"tasks.json").is_file(),"Student application requires the controlled task queue")
class ReviewPage(unittest.TestCase):
    def test_no_save_on_entry_and_export_unavailable_without_decisions(self):
        before=snapshot()
        ui=AppTest.from_file(str(APP),default_timeout=50).run()
        self.assertFalse(ui.exception)
        choice(ui.sidebar.toggle,"Flash 补充实验复核").set_value(True).run()
        self.assertFalse(ui.exception)
        self.assertFalse(ui.error)
        choice(ui.sidebar.checkbox,"补充实验进度与导出").check().run()
        self.assertFalse(ui.exception)
        self.assertFalse(ui.error)
        if not before:
            self.assertTrue(choice(ui.button,"导出本人 Flash 结果").disabled)
        self.assertEqual(before,snapshot())

    def test_batch_switches_remain_masked_and_never_write_reviews(self):
        before=snapshot()
        ui=AppTest.from_file(str(APP),default_timeout=45).run()
        choice(ui.sidebar.toggle,"Flash 补充实验复核").set_value(True).run()
        choice(ui.sidebar.radio,"补充复核阶段").set_value("content").run()
        self.assertFalse(ui.exception)
        if not before:
            self.assertTrue(choice(ui.button,"保存此项").disabled)
            choice(ui.sidebar.checkbox,"只看跨批次共用引文的待判回答").check().run()
            self.assertFalse(ui.exception)
            self.assertTrue(any("34 条" in message.value for message in ui.info))
        choice(ui.sidebar.radio,"补充复核阶段").set_value("citations").run()
        self.assertFalse(ui.exception)
        self.assertFalse(ui.error)
        if not before:
            self.assertFalse(any(i.label=="保存此项" for i in ui.button))
        choice(ui.sidebar.selectbox,"补充批次").set_value("transfer").run()
        self.assertFalse(ui.exception)
        self.assertFalse(ui.error)
        self.assertEqual(before,snapshot())
