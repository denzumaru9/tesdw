"""Restore safety acceptance using disposable synthetic SQLite files only."""
import os
import sqlite3
import stat
import tempfile
import unittest
from pathlib import Path

from dw_engine.knowledge_backup import (
    MAGIC,
    KnowledgeBackupError,
    create_knowledge_backup,
    restore_knowledge_backup,
)
from dw_engine.knowledge_key import load_runtime_mek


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

    def assert_sentinel_survives(self, path):
        with sqlite3.connect(path) as db:
            self.assertEqual(
                "must-survive-until-explicit-overwrite",
                db.execute("SELECT value FROM sentinel").fetchone()[0],
            )

    def test_backup_is_encrypted_private_and_never_overwritten(self):
        blob = self.backup.read_bytes()
        self.assertTrue(blob.startswith(MAGIC))
        self.assertNotIn(b"tesdw-fixture-alpha", blob)
        self.assertNotIn(b"tesdw-fixture-beta", blob)
        self.assertEqual(0o600, stat.S_IMODE(self.backup.stat().st_mode))
        self.assertEqual(0o700, stat.S_IMODE(self.root.stat().st_mode))
        with self.assertRaises(FileExistsError):
            create_knowledge_backup(self.source, self.backup, self.mek)

    def test_owner_local_runtime_mek_file_loads_without_exposing_key(self):
        mek_path = self.root / "runtime" / "knowledge.mek"
        mek_path.parent.mkdir(mode=0o700)
        mek_path.parent.chmod(0o700)
        expected = bytes(range(32, 64))
        mek_path.write_bytes(expected)
        mek_path.chmod(0o600)
        previous = os.environ.get("DW_KNOWLEDGE_MEK_FILE")
        try:
            os.environ["DW_KNOWLEDGE_MEK_FILE"] = str(mek_path)
            loaded = load_runtime_mek()
            self.assertEqual(expected, loaded)
            result = create_knowledge_backup(
                self.source, self.root / "runtime-backup.dwbackup", loaded
            )
            self.assertTrue(result["encrypted"])
        finally:
            if previous is None:
                os.environ.pop("DW_KNOWLEDGE_MEK_FILE", None)
            else:
                os.environ["DW_KNOWLEDGE_MEK_FILE"] = previous

    def test_runtime_mek_rejects_wrong_length(self):
        mek_path = self.root / "short-runtime" / "knowledge.mek"
        mek_path.parent.mkdir(mode=0o700)
        mek_path.parent.chmod(0o700)
        mek_path.write_bytes(b"synthetic-short-key")
        mek_path.chmod(0o600)
        with self.assertRaises(ValueError):
            load_runtime_mek(mek_path)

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
        self.assert_sentinel_survives(target)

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
        self.assert_sentinel_survives(target)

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
        self.assert_sentinel_survives(target)

    def test_invalid_envelopes_do_not_modify_existing_target(self):
        target = self.root / "invalid-envelope-target.sqlite3"
        self.make_sentinel_database(target)
        valid_blob = self.backup.read_bytes()
        invalid_cases = {
            "bad-magic.dwbackup": b"NOT-A-DW-BACKUP" + valid_blob[len(MAGIC):],
            "truncated.dwbackup": MAGIC + b"short",
        }
        for name, blob in invalid_cases.items():
            with self.subTest(name=name):
                damaged = self.root / name
                damaged.write_bytes(blob)
                damaged.chmod(0o600)
                with self.assertRaises(KnowledgeBackupError):
                    restore_knowledge_backup(damaged, target, self.mek, overwrite=True)
                self.assert_sentinel_survives(target)

    def test_symlink_components_are_rejected_for_backup_and_restore_paths(self):
        alias = self.root / "symlink-parent"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(KnowledgeBackupError):
            create_knowledge_backup(
                alias / self.source.name, self.root / "symlink-source.dwbackup", self.mek
            )
        with self.assertRaises(KnowledgeBackupError):
            restore_knowledge_backup(
                alias / self.backup.name, self.root / "symlink-source-target.sqlite3", self.mek
            )
        with self.assertRaises(KnowledgeBackupError):
            restore_knowledge_backup(
                self.backup, alias / "symlink-target.sqlite3", self.mek
            )

    def test_invalid_backup_key_does_not_create_backup_file(self):
        target = self.root / "invalid-key.dwbackup"
        with self.assertRaises(ValueError):
            create_knowledge_backup(self.source, target, b"x" * 31)
        self.assertFalse(target.exists())

    def test_non_private_backup_is_rejected_without_modifying_target(self):
        target = self.root / "permission-target.sqlite3"
        self.make_sentinel_database(target)
        self.backup.chmod(0o644)
        try:
            with self.assertRaises(KnowledgeBackupError):
                restore_knowledge_backup(self.backup, target, self.mek, overwrite=True)
            self.assert_sentinel_survives(target)
        finally:
            self.backup.chmod(0o600)


if __name__ == "__main__":
    unittest.main()
