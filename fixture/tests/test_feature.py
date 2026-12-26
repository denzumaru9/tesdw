import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from feature import normalize_name


class NormalizeNameTests(unittest.TestCase):
    def test_trims_and_lowercases(self):
        self.assertEqual(normalize_name('  HeLLo WoRLD  '), 'hello world')

    def test_empty_string(self):
        self.assertEqual(normalize_name(''), '')

    def test_whitespace_only(self):
        self.assertEqual(normalize_name('   '), '')

    def test_non_string_values(self):
        for value in (None, 123, [], {}):
            with self.subTest(value=value):
                self.assertEqual(normalize_name(value), '')


if __name__ == '__main__':
    unittest.main()
