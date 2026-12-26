"""Offline regression tests. No API keys or generation needed."""
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch
from pathlib import Path
import json

import trial
from experiment import (ARMS, MODEL, BATCHES, HERE, FREEZE, load_questions, direct_payload,
                        canonical_hash, layout, once, read, RUN)


class Cases(TestCase):
    def test_direct_receives_user_text_only(self):
        item = dict(question="它呢", history=[dict(question="先看某标准", resolved_query="hidden")],
                    reference_answer="secret", requested_edition="2000")
        sys, prompt = direct_payload(item)
        self.assertEqual(json.loads(prompt),dict(history=["先看某标准"], question="它呢"))
        self.assertTrue(all(s not in sys+prompt for s in ["hidden","secret","2000","evidence"]))

    def test_arm_switches(self):
        self.assertEqual(MODEL,"deepseek-flash")
        self.assertEqual(ARMS["A1"],("hybrid",False,True))
        self.assertEqual(ARMS["A2"],("hybrid",True,False))
        self.assertEqual([ARMS[k] for k in ("B1","B2","B3")],[(m,True,True) for m in ("bm25","dense","hybrid")])

    def test_content_needs_no_citation(self):
        ok = trial.direct_check(dict(status="answered",claims=["事实"]))
        self.assertEqual(ok["claims"],[{"text":"事实","citations":[]}])
        self.assertEqual(trial.direct_check(dict(status="answered",claims=[]))["status"],"invalid_response")
        self.assertEqual(trial.direct_check(dict(status="clarify",claims=[],missing="哪个？"))["status"],
                         "clarify_context")

    def test_schedule(self):
        items = [r for r in load_questions(FREEZE/"questions.jsonl") if r["split"]=="test"]
        for cat,n in dict(clause=12,paraphrase=8,multi=4,follow_up=8,unanswerable=8,
                          device=2,adjacent=2,units=2,condition=2).items():
            for i in range(n):
                items.append(dict(category=cat,question_id=cat+str(i),split="diagnostic" if n==2 else "transfer"))
        ids,jobs = layout(items)
        self.assertEqual((ids,jobs),layout(items))
        self.assertEqual(len(set(ids)),20)
        self.assertEqual(len(jobs),744)
        self.assertEqual(len({j["id"] for j in jobs}),744)
        self.assertEqual(sum(1 for j in jobs if j["rep"]==1 and j["question_id"] in ids and
                             j["arm"] in ("B3","D0")),40)
        self.assertFalse(any(j["question_id"].startswith("dev-") for j in jobs))
        with self.assertRaises(ValueError):
            layout(items[:-1])

    def test_no_overwrite_or_implicit_retry(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            lock = p/"lock.json"
            once(lock,{"test":1})
            with self.assertRaises(ValueError):
                once(lock,{"test":2})
            with patch.object(trial,"STORE",p), patch.object(trial,"LOCK",lock):
                j = dict(batch="core",id="test-001.D0.1",arm="D0",rep=1,question_id="test-001")
                plan = {"jobs":[j]}
                self.assertEqual(trial.pending(plan,"core",1),[j])
                once(trial.result_path(j),dict(**j,run=trial.hashed(lock),attempt=1,display={"status":"api_error"}))
                self.assertFalse(trial.pending(plan,"core",1))
                self.assertEqual(trial.pending(plan,"core",2),[j])
                self.assertNotEqual(trial.result_path(j),trial.result_path(j,2))
                (p/"requests").mkdir()
                (p/"requests"/"foo.chat.1.started").touch()
                with self.assertRaises(ValueError):
                    trial.call(None,"foo","chat",1,"input",lambda client: self.fail())

    def test_foil_assignment(self):
        db = SimpleNamespace(records=lambda:[{"id":c} for c in "ab"], settings=object())
        vec = SimpleNamespace(embed=lambda q: [[0]])
        with patch.object(trial,"source_for",lambda r,q,v:r), patch.object(trial,"pass_gate",lambda s,t:False):
            item = dict(question_id="d01",question="??",source_ids=["a","b"])
            for arm, order in {"gold":[0],"mixed":[0,1],"foil":[1]}.items():
                r = trial.probe(db,item,arm,vec)
                self.assertEqual(r["assigned"],order)
                self.assertFalse(any(r["gate_pass"]))
                self.assertEqual(len(r["sources"]),len(order))
            self.assertEqual(trial.probe(db,dict(item,question_id="d02"),"mixed",vec)["assigned"],[1,0])


if __name__=="__main__":
    main()
