"""Restore safety acceptance using disposable synthetic SQLite files only."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from dw_engine.knowledge_backup import (
    KnowledgeBackupError,
    create_knowledge_backup,
    restore_knowledge_backup,
)


class IsolatedRestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tesdw-restore-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.root.chmod(0o700)
        self.mek = bytes(range(32))
        self.source = self.root / "source.sqlite3"
        with sqlite3.connect(self.source) as db:
            db.execute("CREATE TABLE synthetic_records (id INTEGER PRIMARY KEY, value TEXT NOT NULL)")
            db.executemany(
                "INSERT INTO synthetic_records(value) VALUES(?)",
                [("tesdw-fixture-alpha",), ("tesdw-fixture-beta",)],
            )
        self.source.chmod(0o600)
        self.backup = self.root / "knowledge.dwbackup"
        create_knowledge_backup(self.source, self.backup, self.mek)

    def rows(self, path):
        with sqlite3.connect(path) as db:
            return db.execute("SELECT value FROM synthetic_records ORDER BY id").fetchall()

    def make_sentinel_database(self, path):
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE sentinel (value TEXT NOT NULL)")
            db.execute("INSERT INTO sentinel VALUES('must-survive-until-explicit-overwrite')")
        path.chmod(0o600)

    def test_restore_to_new_dummy_database(self):
        target = self.root / "restored.sqlite3"
        result = restore_knowledge_backup(self.backup, target, self.mek)
        self.assertEqual("ok", result["integrity"])
        self.assertEqual([("tesdw-fixture-alpha",), ("tesdw-fixture-beta",)], self.rows(target))
        self.assertEqual([("tesdw-fixture-alpha",), ("tesdw-fixture-beta",)], self.rows(self.source))

    def test_existing_target_is_never_overwritten_by_default(self):
        target = self.root / "existing.sqlite3"
        self.make_sentinel_database(target)
        with self.assertRaises(FileExistsError):
            restore_knowledge_backup(self.backup, target, self.mek)
        with sqlite3.connect(target) as db:
            self.assertEqual(
                "must-survive-until-explicit-overwrite",
                db.execute("SELECT value FROM sentinel").fetchone()[0],
            )

    def test_explicit_overwrite_replaces_only_the_dummy_target(self):
        target = self.root / "overwrite-fixture.sqlite3"
        self.make_sentinel_database(target)
        result = restore_knowledge_backup(self.backup, target, self.mek, overwrite=True)
        self.assertTrue(result["overwritten"])
        self.assertEqual([("tesdw-fixture-alpha",), ("tesdw-fixture-beta",)], self.rows(target))
        self.assertEqual([("tesdw-fixture-alpha",), ("tesdw-fixture-beta",)], self.rows(self.source))

    def test_wrong_key_does_not_modify_existing_target(self):
        target = self.root / "wrong-key-target.sqlite3"
        self.make_sentinel_database(target)
        with self.assertRaises(KnowledgeBackupError):
            restore_knowledge_backup(self.backup, target, b"x" * 32, overwrite=True)
        with sqlite3.connect(target) as db:
            self.assertEqual(
                "must-survive-until-explicit-overwrite",
                db.execute("SELECT value FROM sentinel").fetchone()[0],
            )

    def test_tampered_backup_does_not_modify_existing_target(self):
        target = self.root / "tamper-target.sqlite3"
        self.make_sentinel_database(target)
        damaged = self.root / "damaged.dwbackup"
        blob = bytearray(self.backup.read_bytes())
        blob[-1] ^= 1
        damaged.write_bytes(blob)
        damaged.chmod(0o600)
        with self.assertRaises(KnowledgeBackupError):
            restore_knowledge_backup(damaged, target, self.mek, overwrite=True)
        with sqlite3.connect(target) as db:
            self.assertEqual(
                "must-survive-until-explicit-overwrite",
                db.execute("SELECT value FROM sentinel").fetchone()[0],
            )


if __name__ == "__main__":
    unittest.main()
