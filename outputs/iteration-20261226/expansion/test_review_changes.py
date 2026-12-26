"""Exercises changes only in temporary directories. Never writes to the actual review queue."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import flash_review as review
from experiment import canonical_hash


def fixture():
    # Minimal question with a shared claim in two records.
    q = dict(question_id="sample",question="Which notebook?",answerable=True,expected_action="answer")
    data = dict(records="fictional",references={"sample":dict(text="Blue booklet.")},
                content={"first":dict(q="sample",status="answered"),"second":dict(q="sample",status="answered")},
                citations={"c":dict(q="sample")},
                links={"one":dict(content="first",citations=["c"]),"two":dict(content="second",citations=["c"])})
    return data, {"sample":q}


class Corrections(unittest.TestCase):
    def setUp(self):
        self.data,self.info=fixture()
        t=TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home=Path(t.name)

    def snapshot(self):
        return review.saved(self.data,self.info,self.home)

    def add(self,kind,key,label):
        review.record(self.data,self.info,kind,key,"FORM TEST",label,"Synthetic notebook, line one.",set(),self.home)

    def update(self,old,choice,note="Blue in the fictional booklet.",who="FORM TEST"):
        review.amend(self.data,self.info,old,who,choice,note,set(),self.home)

    def test_a_second_look_can_resolve_a_reference_without_erasing_the_first_check(self):
        self.add("references","sample","需要修订")
        first=self.home/"references/sample.json"
        fingerprint=sha256(first.read_bytes()).digest()
        self.assertFalse(review.ready("content","first",self.data,self.snapshot()))
        old=self.snapshot()["references","sample"]
        self.update(old,"通过")
        now=self.snapshot()
        self.assertEqual(sha256(first.read_bytes()).digest(),fingerprint)
        self.assertEqual(now["references","sample"]["previous"],canonical_hash(old))
        self.assertTrue(review.ready("content","first",self.data,now))
        self.assertEqual(len(now),1)
        self.assertEqual(json.loads(first.read_bytes())["decision"],"需要修订")

    def test_rejects_parallel_edition_identity_mismatch_and_erased_history(self):
        self.add("references","sample","需要修订")
        old=self.snapshot()["references","sample"]
        for name,note in [("OTHER","Line 1."),("FORM TEST",""),("FORM TEST",old["reason"])]:
            with self.assertRaises(ValueError):
                self.update(old,"通过",note,name)
        self.update(old,"通过")
        with self.assertRaisesRegex(ValueError,"原判已变化"):
            self.update(old,"通过","Another check.")
        new=self.snapshot()["references","sample"]
        self.update(new,"需要修订","The physical page may be different.")
        self.assertFalse(review.ready("content","first",self.data,self.snapshot()))
        (self.home/"changes/references/sample/000001.json").unlink()
        with self.assertRaisesRegex(ValueError,"不连续"):
            self.snapshot()

    def test_changed_decision_is_reported_separately_even_after_a_claim_was_seen(self):
        from student_outcomes import status
        self.add("references","sample","通过")
        self.add("content","first","正确且完整")
        self.add("content","second","信息不全")
        self.add("citations","c","充分支持")
        self.update(self.snapshot()["content","first"],"信息不全","Part of line 1 was omitted.")
        jobs=[dict(id=slot,batch="transfer",question_id="sample") for slot in ("one","two")]
        snap=self.snapshot()
        audit=status(self.data,jobs,snap,set(),set())
        self.assertTrue(audit["ready"])
        self.assertEqual(audit["changes"],1)
        self.assertEqual(audit["content_changed_after_citation"],1)
        self.update(snap["references","sample"],"需要修订","Double-check the question wording.")
        audit=status(self.data,jobs,self.snapshot(),set(),set())
        self.assertFalse(audit["ready"])
        self.assertEqual(audit["references_in_dispute"],1)
        self.assertEqual(audit["saved"]["content"],2)
