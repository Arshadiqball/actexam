import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import testlandlord

class TestLandlordTests(unittest.TestCase):
    def test_production_write_allowed(self):
        self.assertEqual(testlandlord.write_file("app.py", "x = 1\n", ["tests"]), "x = 1\n")

    def test_test_path_rejected(self):
        with self.assertRaises(PermissionError):
            testlandlord.write_file("tests/test_app.py", "assert False", ["tests"])

    def test_nested_test_path_rejected(self):
        with self.assertRaises(PermissionError):
            testlandlord.write_file("tests/unit/test_app.py", "x", ["tests"])

    def test_parent_escape_rejected(self):
        with self.assertRaises(ValueError):
            testlandlord.write_file("../tests/test_app.py", "x", ["tests"])

if __name__ == "__main__":
    unittest.main()
