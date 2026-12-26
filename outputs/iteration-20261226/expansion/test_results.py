"""Independent reconciliation of public rows and conditional estimands."""
from collections import Counter, defaultdict
import csv
import math
import unittest

from results import TABLES, paired, overview, load, read, np, HERE


def data(name):
    with (TABLES/(name+".csv")).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


class FinalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=data("slots")
        cls.summary=read(TABLES/"summary.json")

    def test_coverage_and_cost(self):
        self.assertEqual(len(self.rows),len({r["slot"] for r in self.rows}))
        self.assertEqual(len(self.rows),744)
        s=self.summary["cost"]
        self.assertEqual(s["requests"],s["http200"])
        self.assertEqual(s["chats"]+s["vectors"],s["requests"])
        self.assertEqual(s["chats"],sum(r["called"]=="True" for r in self.rows))
        self.assertEqual(s["tokens"],sum(int(r["input_tokens"])+int(r["output_tokens"]) for r in self.rows))
        self.assertAlmostEqual(s["est_cny"],(s["cache_hit"]*.02+s["cache_miss"]+4*s["out_tokens"])/1e6)
        self.assertEqual(set(s["models"]),{"deepseek-flash","BAAI/bge-m3"})

    def test_action_and_claim_denominators(self):
        for r in self.rows:
            if r["arm"]=="D0":
                self.assertFalse(r["recall"] or r["claims"] or r["wrong_source"])
            if r["held"]=="True":
                self.assertNotIn("1",(r["correct"],r["action_ok"],r["false_refusal"]))
            if r["answerable"]=="True":
                self.assertEqual(r["correct"],"1" if r["grade"]=="C" else "0")
            else:
                self.assertFalse(r["correct"])
        for r in self.summary["overview"]:
            self.assertEqual(r["answerable"]+r["refusal_n"]+r["clarify_n"],r["n"])
            self.assertEqual(r["displayed_a"]+r["false_refusal"]+r["held_a"],r["answerable"])
            self.assertLessEqual(r["correct"],r["displayed_a"])
            self.assertEqual(r["wrong_cited"] is None,r["arm"]=="D0")

    def test_cluster_intervals(self):
        # A separate implementation reassembles duplicated cluster members.
        plan=load()
        groups={r["question_id"]:r["group_id"] for r in plan["items"]}
        for pop,n in (("original",64),("transfer",32)):
            p=next(r for r in self.summary["paired"] if r["reference"]=="D0" and
                   r["endpoint"]=="strict_complete" and r["population"]==pop)
            by_arm=defaultdict(dict)
            for x in self.rows:
                if x["batch"]==("core" if pop=="original" else "transfer") and x["correct"]:
                    by_arm[x["arm"]][x["question_id"]]=int(x["correct"])
            bins=defaultdict(list)
            for k,v in by_arm["B3"].items():
                bins[groups[k]].append(v-by_arm["D0"][k])
            self.assertEqual(n,len(by_arm["D0"]))
            self.assertEqual(p["wins"]+p["losses"]+p["both"]+p["neither"],n)
            self.assertAlmostEqual(p["diff_pp"],100*(p["wins"]-p["losses"])/n)
            rng=np.random.default_rng(3801)
            draws=[]
            for _ in range(2000):
                keys=rng.choice(sorted(bins),size=len(bins),replace=True)
                scores=[v for k in keys for v in bins[k]]
                draws.append(100*sum(scores)/len(scores))
            self.assertAlmostEqual(p["lo_pp"],np.quantile(draws,.025))
            self.assertAlmostEqual(p["hi_pp"],np.quantile(draws,.975))

    def test_no_cross_grouping(self):
        a=[dict(question_id="x",cluster="y",correct=1)]
        b=[dict(question_id="z",cluster="y",correct=0)]
        with self.assertRaises(ValueError):
            paired(a,b,"correct")
        with self.assertRaises(ValueError):
            paired(a,a+a,"correct")

    def test_controls_and_stress(self):
        e=data("fixed_evidence")
        self.assertEqual(Counter(r["condition"] for r in e),dict(mixed=16,foil=8,gold=8))
        self.assertEqual(sum(r["source"]=="1" and r["condition"]=="mixed" and
                             r["role"]=="target" for r in e),4)
        m=data("mechanisms")
        for arm in ["A1","A2"]:
            self.assertEqual(len([x for x in m if x["reference"]==arm]),80)
        self.assertEqual(len(data("repeat")),40)
        for r in self.summary["stability"]:
            self.assertEqual(sum(r["rounds"]),r["correct_5"])
            self.assertGreaterEqual(r["display_pairs"],r["numeric_pairs"])
            self.assertGreaterEqual(r["same_values_units"],r["same_bounds"])

if __name__=="__main__":
    unittest.main()
