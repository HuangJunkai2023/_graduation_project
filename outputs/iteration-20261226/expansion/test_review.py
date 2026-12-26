"""No writes to any real annotation file."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

from ledger import verify_retrieval, cny
from flash_review import bundle, pools, record, saved, ready, choices
from adjudication import state, check_label, CODES, tasks
from experiment import read


class QualityTests(TestCase):
    def test_rank_and_gate_exact(self):
        arch = dict(sources=[dict(id="a",score=.3,text="T",lexical_coverage=.2,vector_score=.5),
                             dict(id="b",score=.29,text="Y")],status="retrieval_only")
        other = deepcopy(arch)
        other["sources"][0]["score"]+=2e-14
        count = Counter()
        verify_retrieval(other,arch,count)
        self.assertEqual(count["score"],1)
        for key, value in [("text","t"),("lexical_coverage",.2-1e-15),("score",.301)]:
            corrupted = deepcopy(arch)
            corrupted["sources"][0][key] = value
            with self.assertRaises(ValueError):
                verify_retrieval(corrupted,arch,Counter())
        other["sources"].reverse()
        with self.assertRaises(ValueError):
            verify_retrieval(other,arch,Counter())

    def test_accounting(self):
        e = dict(endpoint="/chat/completions",created_at="2026-12-26T10:00:00+00:00",usage={
                 "prompt_tokens":100, "prompt_cache_hit_tokens":60,"prompt_cache_miss_tokens":40,
                 "completion_tokens":15,"total_tokens":115})
        self.assertAlmostEqual(cny(e),101.2/1e6)
        self.assertAlmostEqual(cny(e,cold=True),160/1e6)
        e["usage"]["total_tokens"]+=1
        with self.assertRaises(ValueError):
            cny(e)

    def test_binding_and_two_stage(self):
        data,info,docs,jobs = bundle()
        work = pools(data,jobs,"core")
        self.assertEqual(sum(work["content"].values()),160)
        self.assertEqual(len(work["references"]),40)
        self.assertEqual(sum(pools(data,jobs,"all")["content"].values()),744)
        self.assertEqual(len(docs),25)
        with TemporaryDirectory() as td:
            home = Path(td)
            key = next(iter(work["citations"]))
            self.assertFalse(ready("citations",key,data,{}))
            self.assertTrue(all("arm" not in row and "event" not in row and "code" not in row
                                for row in data["content"].values()))
            q = "m01"
            job = next(k for k in data["content"] if data["content"][k]["q"]==q)
            self.assertFalse(ready("content",job,data,{}))
            with self.assertRaises(ValueError):
                record(data,info,"references",q,"","通过","unit test",set(),home)
            record(data,info,"references",q,"TEST","通过","temporary fixture",set(),home)
            self.assertTrue(ready("content",job,data,saved(data,info,home)))
            with self.assertRaises(ValueError):
                record(data,info,"references",q,"TEST","通过","duplicate",set(),home)
            for r in data["links"].values():
                if key in r["citations"] and ("content",r["content"]) not in saved(data,info,home):
                    uid = r["content"]
                    row = data["content"][uid]
                    option = choices("content",row,info[row["q"]])[0]
                    record(data,info,"content",uid,"TEST",option,"temporary fixture",set(),home)
            self.assertTrue(ready("citations",key,data,saved(data,info,home)))
            with self.assertRaises(ValueError):
                record(data,info,"citations",key,"OTHER","充分支持","fixture",set(),home)
            record(data,info,"citations",key,"TEST","充分支持","fixture",set(),home)

    def test_no_reward_for_hold(self):
        row = dict(code="R",reviewer="TEST",time="test",reason="temporary",method="test")
        self.assertEqual(state("invalid_quantity"),"hold")
        with self.assertRaises(ValueError):
            check_label(row,dict(answerable=False,expected_action="refuse"),
                        dict(status="invalid_quantity"),"content")


if __name__=="__main__":
    main()
