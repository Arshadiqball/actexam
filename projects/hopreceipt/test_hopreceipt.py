import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hopreceipt

class HopReceiptTests(unittest.TestCase):
    def test_two_hops_keep_the_reason(self):
        result = hopreceipt.trace([
            {"query": "where is the port", "chunk": "see network page", "why_next": "page names a table"},
            {"query": "network table", "chunk": "port 443", "why_next": ""},
        ])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["hops"][0]["why_next"], "page names a table")

    def test_missing_reason_rejected(self):
        with self.assertRaises(ValueError):
            hopreceipt.trace([
                {"query": "q", "chunk": "c", "why_next": ""},
                {"query": "q2", "chunk": "c2", "why_next": ""},
            ])

    def test_last_hop_with_reason_rejected(self):
        with self.assertRaises(ValueError):
            hopreceipt.trace([{"query": "q", "chunk": "c", "why_next": "more"}])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            hopreceipt.trace([])

if __name__ == "__main__":
    unittest.main()
