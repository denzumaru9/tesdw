"""Synthetic engineering-journal persistence and integrity recovery tests."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from dw_engine.memory import EngineeringMemory, MemoryIntegrityError


class SyntheticJournalRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tesdw-journal-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.root.chmod(0o700)
        self.path = self.root / "synthetic-memory.sqlite3"

    def test_hash_chained_events_survive_reopen_and_verify(self):
        first = EngineeringMemory(self.path)
        first.append("tesdw_fixture", {"record": "alpha", "value": 1})
        first.append("tesdw_fixture", {"record": "beta", "value": 2})

        reopened = EngineeringMemory(self.path)
        self.assertEqual(2, reopened.verify())
        events = reopened.events_page(after_seq=0, limit=10)
        self.assertEqual(["alpha", "beta"], [event["payload"]["record"] for event in events])
        self.assertEqual([1, 2], [event["payload"]["value"] for event in events])

    def test_reopened_journal_rejects_tampered_synthetic_event(self):
        journal = EngineeringMemory(self.path)
        journal.append("tesdw_fixture", {"record": "tamper-me"})
        self.assertEqual(1, journal.verify())

        with sqlite3.connect(self.path) as db:
            db.execute(
                "UPDATE events SET payload=? WHERE kind=?",
                ('{"record":"tampered"}', "tesdw_fixture"),
            )

        reopened = EngineeringMemory(self.path)
        with self.assertRaises(MemoryIntegrityError):
            reopened.verify()


if __name__ == "__main__":
    unittest.main()
