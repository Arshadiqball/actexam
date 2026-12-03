import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import canarygate

class CanaryGateTests(unittest.TestCase):
    def test_green_canary_tags(self):
        self.assertEqual(canarygate.tag_release("v0.1.0", True)["released"], True)

    def test_red_canary_blocks(self):
        with self.assertRaises(RuntimeError):
            canarygate.tag_release("v0.1.0", False)

    def test_blank_name_rejected(self):
        with self.assertRaises(ValueError):
            canarygate.tag_release(" ", True)

    def test_spaces_rejected(self):
        with self.assertRaises(ValueError):
            canarygate.tag_release("bad tag", True)

if __name__ == "__main__":
    unittest.main()
