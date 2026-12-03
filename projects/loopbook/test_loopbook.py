import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loopbook

class LoopBookTests(unittest.TestCase):
    def test_full_loop_stores_lesson_for_next_job(self):
        book = loopbook.LoopBook()
        book.open_job("j1", "Add a gate", ["proof"])
        book.advance("j1")
        book.advance("j1")
        book.advance("j1", "pytest exit 0")
        book.advance("j1", "Do not close a job without a passing command.")
        nxt = book.open_job("j2", "Add citations", ["proof"])
        self.assertEqual(nxt["state"], "intent")
        self.assertEqual(len(nxt["related"]), 1)
        self.assertIn("passing command", nxt["related"][0]["text"])

    def test_cannot_leave_act_without_proof(self):
        book = loopbook.LoopBook()
        book.open_job("j1", "Intent", ["t"])
        book.advance("j1")
        book.advance("j1")
        with self.assertRaises(ValueError):
            book.advance("j1", "  ")

    def test_cannot_leave_proof_without_lesson(self):
        book = loopbook.LoopBook()
        book.open_job("j1", "Intent", ["t"])
        book.advance("j1")
        book.advance("j1")
        book.advance("j1", "a test passed")
        with self.assertRaises(ValueError):
            book.advance("j1", "")

    def test_unrelated_tag_does_not_retrieve_lesson(self):
        book = loopbook.LoopBook()
        book.open_job("j1", "Intent", ["alpha"])
        for payload in ("", "", "proof", "lesson text"):
            book.advance("j1", payload)
        other = book.open_job("j2", "Other", ["beta"])
        self.assertEqual(other["related"], [])

    def test_closed_job_cannot_advance(self):
        book = loopbook.LoopBook()
        book.open_job("j1", "Intent", ["t"])
        book.advance("j1")
        book.advance("j1")
        book.advance("j1", "proof")
        book.advance("j1", "lesson")
        with self.assertRaises(RuntimeError):
            book.advance("j1")

if __name__ == "__main__":
    unittest.main()
