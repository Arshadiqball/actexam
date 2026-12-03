import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import actexam
import loopbook


EXAM = [{"task": "read the lease", "tool": "read_file"}]
HOPS = [
    {"query": "where is the lease", "chunk": "leases/stairwell.txt", "why_next": "need the date"},
    {"query": "lease date", "chunk": "renews in March", "why_next": ""},
]


def ready():
    book = loopbook.LoopBook()
    actexam.start(book, "lease", "Read the stairwell lease", ["lease"])
    tape = []
    actexam.note_act(tape, "read the lease", "read_file", "renews in March")
    return book, tape


class ActexamTests(unittest.TestCase):
    def test_matching_tool_closes_and_writes_the_trace(self):
        book, tape = ready()
        with tempfile.TemporaryDirectory() as folder:
            result = actexam.finish(folder, book, "lease", tape, HOPS, "pytest -q", 0, EXAM, "v1")
            self.assertTrue(result["saved"])
            self.assertEqual(result["tag"], "v1")
            self.assertEqual(book.jobs["lease"]["state"], "lesson")
            text = Path(result["path"]).read_text(encoding="utf-8")
            self.assertIn("read_file", text)
            self.assertIn("renews in March", text)

    def test_wrong_tool_does_not_close(self):
        book = loopbook.LoopBook()
        actexam.start(book, "lease", "Read the stairwell lease", ["lease"])
        tape = []
        actexam.note_act(tape, "read the lease", "delete_file", "removed")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(actexam.ActError) as ctx:
                actexam.finish(folder, book, "lease", tape, HOPS, "pytest -q", 0, EXAM, "v1")
            self.assertEqual(ctx.exception.misses[0]["called"], "delete_file")
            self.assertEqual(book.jobs["lease"]["state"], "act")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_last_call_must_be_the_exam_tool(self):
        book, tape = ready()
        actexam.note_act(tape, "read the lease", "delete_file", "removed")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(actexam.ActError):
                actexam.finish(folder, book, "lease", tape, HOPS, "pytest -q", 0, EXAM, "v1")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_failed_command_leaves_the_job_open(self):
        book, tape = ready()
        with tempfile.TemporaryDirectory() as folder:
            result = actexam.finish(folder, book, "lease", tape, HOPS, "pytest -q", 1, EXAM, "v1")
            self.assertEqual(result["status"], "open")
            self.assertFalse(result["done"])
            self.assertEqual(book.jobs["lease"]["state"], "act")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_secret_in_the_trace_blocks_the_file(self):
        book = loopbook.LoopBook()
        actexam.start(book, "lease", "Read the stairwell lease", ["lease"])
        tape = []
        actexam.note_act(tape, "read the lease", "read_file", "key sk-live")
        with tempfile.TemporaryDirectory() as folder:
            result = actexam.finish(folder, book, "lease", tape, HOPS, "pytest -q", 0, EXAM, "v1")
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(book.jobs["lease"]["state"], "act")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_test_edit_is_refused(self):
        book, tape = ready()
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(PermissionError):
                actexam.finish(
                    folder,
                    book,
                    "lease",
                    tape,
                    HOPS,
                    "pytest -q",
                    0,
                    EXAM,
                    "v1",
                    writes=[("tests/test_lease.py", "assert False")],
                )
            self.assertEqual(book.jobs["lease"]["state"], "act")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_broken_hop_does_not_write(self):
        book, tape = ready()
        hops = [{"query": "lease date", "chunk": "March", "why_next": "again"}]
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                actexam.finish(folder, book, "lease", tape, hops, "pytest -q", 0, EXAM, "v1")
            self.assertFalse((Path(folder) / "trace.txt").exists())

    def test_empty_exam_is_rejected(self):
        book, tape = ready()
        with self.assertRaises(ValueError):
            actexam.finish("unused", book, "lease", tape, HOPS, "pytest -q", 0, [], "v1")

    def test_source_write_is_allowed_when_the_exam_matches(self):
        book, tape = ready()
        with tempfile.TemporaryDirectory() as folder:
            result = actexam.finish(
                folder,
                book,
                "lease",
                tape,
                HOPS,
                "pytest -q",
                0,
                EXAM,
                "v1",
                writes=[("src/lease.py", "RENEWS = 'March'\n")],
            )
            self.assertTrue(result["saved"])


if __name__ == "__main__":
    unittest.main()
