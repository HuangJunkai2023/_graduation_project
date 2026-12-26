"""Reject the most plausible counting mistakes without accessing the private archive."""
import unittest

import verify_lineage as v


class LineageTests(unittest.TestCase):
    def test_actual_counts_from_the_two_public_maps(self):
        a = v.primary(v.load(v.LINK/"november.csv"))
        b = v.later(v.load(v.LINK/"december.csv"))
        self.assertEqual((a["metrics"],a["intervals"],a["unique_claims"]),(300,40,534))
        self.assertEqual((b["slots"],b["unique_content"],b["unique_claims"]),(744,416,284))

    def test_recovery_cannot_replace_first_attempt(self):
        rows=v.load(v.LINK/"november.csv")
        next(r for r in rows if r["status"]=="invalid_citation")["attempt"]="2"
        with self.assertRaisesRegex(ValueError,"First slot"):
            v.memberships(rows)

    def test_same_text_different_evidence_must_remain_distinct(self):
        rows=v.load(v.LINK/"november.csv")
        rows[0]["grade_key"]=rows[2]["grade_key"]
        with self.assertRaisesRegex(ValueError,"Incompatible"):
            v.memberships(rows)

    def test_same_full_input_must_share_a_grade(self):
        rows=v.load(v.LINK/"november.csv")
        rows[3]["grade_key"]="r777"
        with self.assertRaisesRegex(ValueError,"Incompatible"):
            v.memberships(rows)

    def test_missing_or_replaced_evidence_does_not_pass(self):
        rows=v.load(v.LINK/"december.csv")
        r=next(r for r in rows if r["claim_keys"])
        r["claim_keys"]=""
        with self.assertRaisesRegex(ValueError,"Claim mapping"):
            v.later(rows)

    def test_shared_content_cannot_cross_questions(self):
        rows=v.load(v.LINK/"december.csv")
        rows[3]["content_key"]=rows[0]["content_key"]
        with self.assertRaisesRegex(ValueError,"Incompatible"):
            v.later(rows)


if __name__=="__main__":
    unittest.main()
