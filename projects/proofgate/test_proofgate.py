import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proofgate


class ProofGateTests(unittest.TestCase):
    def test_open_without_proof(self):
        self.assertFalse(proofgate.Job("ship").done)

    def test_failing_command_keeps_job_open(self):
        job = proofgate.add_command(proofgate.Job("ship"), "pytest -q", 1)
        self.assertFalse(job.done)
        self.assertEqual(job.proofs[0]["exit_code"], 1)

    def test_zero_exit_closes_job(self):
        job = proofgate.Job("ship")
        proofgate.add_command(job, "pytest -q", 2)
        proofgate.add_command(job, "pytest -q", 0)
        self.assertTrue(job.done)

    def test_blank_command_rejected(self):
        with self.assertRaises(ValueError):
            proofgate.add_command(proofgate.Job("ship"), "  ", 0)

    def test_unresolved_citation_does_not_close(self):
        job = proofgate.add_citation(proofgate.Job("ship"), "https://example.com/a", False)
        self.assertFalse(job.done)

    def test_resolved_citation_closes(self):
        job = proofgate.add_citation(proofgate.Job("ship"), "https://example.com/a", True)
        self.assertTrue(job.done)

    def test_relative_url_rejected(self):
        with self.assertRaises(ValueError):
            proofgate.add_citation(proofgate.Job("ship"), "/local", True)


if __name__ == "__main__":
    unittest.main()
