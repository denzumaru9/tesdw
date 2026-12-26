import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from feature import normalize_name


class RunnerGeneratedPatchTests(unittest.TestCase):
    def test_normalizes_string(self):
        self.assertEqual(normalize_name("  HeLLo WoRLD  "), "hello world")

    def test_rejects_non_string(self):
        for value in (None, 123, [], {}):
            with self.subTest(value=value):
                self.assertEqual(normalize_name(value), "")


if __name__ == "__main__":
    unittest.main()
