import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import episodictape

class EpisodicTapeTests(unittest.TestCase):
    def test_answer_comes_from_tape(self):
        tape = []
        episodictape.record(tape, "search", {"q": "ports"}, "443")
        episodictape.record(tape, "read", {"path": "a"}, "hello")
        found = episodictape.answer(tape, "search")
        self.assertEqual(found[0]["result"], "443")
        self.assertEqual(episodictape.answer(tape, "missing"), [])

    def test_summary_is_marked_as_a_view(self):
        tape = []
        episodictape.record(tape, "search", {}, "443")
        view = episodictape.summarize(tape)
        self.assertTrue(view["view"])
        self.assertEqual(view["tools"], ["search"])

    def test_blank_result_rejected(self):
        with self.assertRaises(ValueError):
            episodictape.record([], "search", {}, "  ")

    def test_args_are_copied(self):
        args = {"q": "ports"}
        tape = []
        event = episodictape.record(tape, "search", args, "443")
        args["q"] = "changed"
        self.assertEqual(event["args"]["q"], "ports")

if __name__ == "__main__":
    unittest.main()
