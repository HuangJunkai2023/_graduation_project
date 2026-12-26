from unittest import TestCase
from robustness import analyse, read_table, MAP, T, verify


class SourceConcentration(TestCase):
    def test_reference_documents_and_sensitivity(self):
        report=verify(private=True)
        self.assertEqual(len(report["core"]["by_document"]),5)
        self.assertEqual(len(report["transfer"]["by_document"]),8)
        for block,n,complete,strict in [("core",64,52,48),("transfer",32,28,27)]:
            group=report[block]
            self.assertEqual(group["full"]["B3"],complete)
            self.assertEqual(group["full"]["B3_with_full_support"],strict)
            for tag,remainder in group["omitting_one_document"].items():
                self.assertEqual(remainder["n"]+group["by_document"][tag]["n"],n)

    def test_reject_duplicated_targets_and_arms(self):
        slots=read_table(T/"slots.csv")
        groups=read_table(MAP)
        with self.assertRaises(ValueError):
            analyse(slots,groups[:-1]+[groups[0]])
        with self.assertRaises(ValueError):
            analyse([r for r in slots if r["arm"]!="D0"],groups)
