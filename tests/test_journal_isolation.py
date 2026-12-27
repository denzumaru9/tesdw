"""Synthetic journal snapshot/recovery checks against the DW source tree.

These tests use disposable journal databases only. They exercise SQLite's online
backup API and DW's hash-chain verifier; they do not add or claim a production
journal-backup API.
"""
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
        self.source_path = self.root / "synthetic-memory.sqlite3"
        self.source = EngineeringMemory(self.source_path)
        self.source.append("fixture_created", {"marker": "tesdw-journal-alpha"})
        self.source.append("fixture_updated", {"marker": "tesdw-journal-beta", "version": 2})
        self.source.append("fixture_completed", {"marker": "tesdw-journal-gamma"})

    def sqlite_online_backup(self, source_path, target_path):
        source = sqlite3.connect(source_path)
        target = sqlite3.connect(target_path)
        try:
            source.backup(target)
        finally:
            target.close()
            source.close()
        target_path.chmod(0o600)

    def test_synthetic_journal_snapshot_restores_and_verifies_full_chain(self):
        snapshot_path = self.root / "journal-snapshot.sqlite3"
        restored_path = self.root / "journal-restored.sqlite3"

        self.assertEqual(3, self.source.verify())
        self.sqlite_online_backup(self.source_path, snapshot_path)
        self.sqlite_online_backup(snapshot_path, restored_path)

        restored = EngineeringMemory(restored_path)
        self.assertEqual(3, restored.verify())
        self.assertEqual(
            [
                "tesdw-journal-alpha",
                "tesdw-journal-beta",
                "tesdw-journal-gamma",
            ],
            [event["payload"]["marker"] for event in restored.events(limit=10)],
        )
        self.assertEqual(3, self.source.verify())

    def test_corrupt_restored_snapshot_is_rejected_without_changing_source(self):
        snapshot_path = self.root / "journal-corrupt-snapshot.sqlite3"
        self.sqlite_online_backup(self.source_path, snapshot_path)

        with sqlite3.connect(snapshot_path) as db:
            db.execute(
                "UPDATE events SET payload=? WHERE seq=?",
                ('{"marker":"tampered-fixture"}', 2),
            )
            db.commit()

        restored = EngineeringMemory(snapshot_path)
        with self.assertRaises(MemoryIntegrityError):
            restored.verify()

        self.assertEqual(3, self.source.verify())
        self.assertEqual(
            "tesdw-journal-beta",
            self.source.events(limit=10)[1]["payload"]["marker"],
        )


if __name__ == "__main__":
    unittest.main()
