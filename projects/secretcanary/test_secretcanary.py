import tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import secretcanary

class SecretCanaryTests(unittest.TestCase):
    def test_clean_trace_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.txt"
            secretcanary.write_trace(path, "model=local status=ok")
            self.assertEqual(path.read_text(encoding="utf-8"), "model=local status=ok")

    def test_private_key_marker_blocks_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.txt"
            with self.assertRaises(RuntimeError):
                secretcanary.write_trace(path, "-----BEGIN PRIVATE KEY-----")
            self.assertFalse(path.exists())

    def test_access_key_prefix_blocks_write(self):
        self.assertIn("AKIA", secretcanary.scan("token AKIAEXAMPLE"))

    def test_sk_prefix_blocks_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                secretcanary.write_trace(Path(tmp) / "trace.txt", "authorization sk-test")

if __name__ == "__main__":
    unittest.main()
