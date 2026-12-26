"""Only in-memory fixtures. Never manufacture or store a user's real decisions."""
from datetime import datetime, timezone
import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path

from student_outcomes import rebuild, status
from flash_review import bundle, pools, dependencies, ready, choices, saved, valid
from experiment import canonical_hash, once


class StudentExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data,cls.info,_,cls.jobs=bundle()
        cls.prior={j["question_id"] for j in cls.jobs if j["batch"]=="core"}

    def examples(self):
        empty={}
        for stage in ("references","content","citations"):
            for uid,item in self.data[stage].items():
                q=uid if stage=="references" else item["q"]
                choice=choices(stage,item,self.info[q])[0]
                empty[stage,uid]=dict(uid=uid,kind=stage,method="human",reviewer="FIXTURE ONLY",
                     time=datetime.now(timezone.utc).isoformat(),reason="unit test only",
                     decision=choice,binding=canonical_hash([self.data["records"],stage,uid,item]))
        return empty

    def test_shared_work_not_counted_twice(self):
        q=pools(self.data,self.jobs,"core")
        r={("content",i):True for i in q["content"]}
        missing=dependencies(self.data,q,r)
        self.assertEqual(len(missing),34)
        self.assertEqual(sum(not ready("citations",uid,self.data,r) for uid in q["citations"]),33)
        r.update({("content",uid):True for uid in missing})
        self.assertTrue(all(ready("citations",uid,self.data,r) for uid in q["citations"]))
        self.assertFalse(dependencies(self.data,q,r))

    def test_no_automatic_endorsement(self):
        marks=self.examples()
        first=next(k for k in marks if k[0]=="references")
        for bad in ({}, {k:v for k,v in marks.items() if k!=first},
                    {**marks,first:dict(marks[first],decision="需要修订")}):
            with self.assertRaises(ValueError):
                rebuild(self.data,self.info,self.jobs,bad,self.prior,set())
        with self.assertRaises(ValueError):
            rebuild(self.data,self.info,self.jobs,marks,set(),set())
        with self.assertRaises(ValueError):
            rebuild(self.data,self.info,self.jobs,marks,self.prior,{"OTHER"})
        with self.assertRaises(ValueError):
            valid(dict(marks[first],binding="invalid"),self.data,self.info)

    def test_all_first_slots_join_without_old_grades(self):
        R=rebuild(self.data,self.info,self.jobs,self.examples(),self.prior,set())
        self.assertEqual(R["strict_B3_minus_D0"]["core"]["n"],64)
        self.assertEqual(R["strict_B3_minus_D0"]["transfer"]["n"],32)
        self.assertEqual(sum(x["n"] for x in R["totals"]),744)
        self.assertTrue(all(r["claims"] is None for r in R["rows"] if r["arm"]=="D0"))
        self.assertTrue(all(r["correct"] is None for r in R["rows"] if r["arm"]=="foil"))

    def test_claim_requires_all_linked_work(self):
        with TemporaryDirectory() as folder:
            task=next(v for (k,_),v in self.examples().items() if k=="citations")
            once(Path(folder)/"citations"/(task["uid"]+".json"),task)
            with self.assertRaisesRegex(ValueError,"顺序"):
                saved(self.data,self.info,Path(folder))
