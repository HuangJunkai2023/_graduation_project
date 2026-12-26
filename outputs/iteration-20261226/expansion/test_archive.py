"""Exercise the read-only application boundary against the sealed local Flash pairs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
import sys
import unittest

APP = Path(__file__).resolve().parents[3] / "project/qa_system"
sys.path.insert(0, str(APP))
from ocs_qa.flash_archive import read_flash_pair

PRIV = APP / "runtime/comparison-v1"


@unittest.skipUnless((PRIV / "first").is_dir(), "Requires the local sealed Flash run")
class ArchiveTests(unittest.TestCase):
    def test_shown_content_matches_the_first_run_and_excludes_rejected_drafts(self):
        p = read_flash_pair("test-003")
        self.assertIn("保持规定时间", p["direct"]["answer"])
        self.assertEqual(p["system"]["status"], "answered")
        self.assertEqual(p["system"]["sources"][0]["page"], 6)
        self.assertEqual(len(p["system"]["claims"]), 2)
        held = read_flash_pair("test-041")["system"]
        self.assertEqual(held["status"], "invalid_quantity")
        self.assertNotIn("raw", held)
        self.assertFalse(held["claims"])
        self.assertEqual(held["review_context"][0]["source"], 1)
        self.assertEqual(held["sources"][0]["page"], 10)

    def test_all_pairs_keep_history_and_distinguish_no_call_from_a_refusal(self):
        pairs = [read_flash_pair(f"test-{n:03d}") for n in range(1,81)]
        self.assertEqual([i for i,p in enumerate(pairs,1) if p["history"]], [*range(53,65),79])
        self.assertEqual(pairs[78]["system"]["status"], "clarify_context")
        self.assertEqual(sum(p["system"]["returned_model"] == "deepseek-flash" for p in pairs), 68)
        self.assertEqual(pairs[64]["system"]["status"], "missing_edition")
        self.assertIsNone(pairs[64]["system"]["returned_model"])
        self.assertEqual(pairs[68]["system"]["status"], "insufficient_evidence")
        self.assertEqual(pairs[68]["system"]["returned_model"], "deepseek-flash")
        self.assertTrue(all(p["system"]["question"] == p["question"] for p in pairs))

    def test_swapped_answers_missing_file_and_substituted_input_never_reach_screen(self):
        with TemporaryDirectory() as scratch:
            dest = Path(scratch)
            (dest / "first").mkdir()
            (dest / "inputs").mkdir()
            with self.assertRaises(FileNotFoundError):
                read_flash_pair("test-003", dest)
            for arm in ("D0", "B3"):
                for row in (PRIV / "first").glob(f"test-*.{arm}.1.json"):
                    copyfile(row, dest / "first" / row.name)
                name = f"test-003.{arm}.json"
                copyfile(PRIV / "inputs" / name, dest / "inputs" / name)
            self.assertEqual(read_flash_pair("test-003", dest)["system"]["status"], "answered")
            record = dest / "first/test-003.B3.1.json"
            copyfile(dest / "first/test-041.B3.1.json", record)
            with self.assertRaises(ValueError):
                read_flash_pair("test-003", dest)
            copyfile(PRIV / "first" / record.name, record)
            copyfile(PRIV / "inputs/test-041.B3.json", dest / "inputs/test-003.B3.json")
            with self.assertRaises(ValueError):
                read_flash_pair("test-003", dest)
