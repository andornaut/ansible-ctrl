"""Basic Authentication reconciliation, exercised in a disposable root container."""

# Match the repository's stdlib unittest style.
# ruff: noqa: PT009, PT027
import importlib.util
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from passlib.apache import HtpasswdFile
from passlib.hash import apr_md5_crypt, sha512_crypt

MODULE_PATH = Path(__file__).resolve().parents[1] / "library" / "letsencrypt_nginx_htpasswd.py"
SPEC = importlib.util.spec_from_file_location("letsencrypt_nginx_htpasswd", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
ROUNDS = 1000
WORKER_UID = 101


def entry(basename, *credentials):
    return {"basename": basename, "credentials": list(credentials)}


def credential(username, password):
    return {"username": username, "password": password}


@unittest.skipUnless(os.geteuid() == 0, "The role writes files as root for the NGINX worker")
class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name)

    def reconcile(self, entries, check_mode=False):
        return MODULE.reconcile(self.directory, entries, WORKER_UID, ROUNDS, check_mode)

    def read(self, basename):
        return HtpasswdFile.from_string((self.directory / (basename + ".htpasswd")).read_bytes())

    def assert_password(self, htpasswd, username, password):
        password_hash = htpasswd.get_hash(username)
        self.assertEqual(sha512_crypt.from_string(password_hash).rounds, ROUNDS)
        self.assertTrue(sha512_crypt.verify(password, password_hash))

    def test_migrate_high_rounds_and_apr1_remove_obsolete_user_and_preserve_correct_hashes(self):
        path = self.directory / "site.htpasswd"
        original = HtpasswdFile(default_scheme="sha512_crypt")
        original.set_hash("first", sha512_crypt.using(rounds=656000).hash("synthetic-first"))
        original.set_hash("second", apr_md5_crypt.hash("synthetic-second"))
        original.set_hash("explicit", sha512_crypt.using(rounds=10000).hash("synthetic-explicit"))
        original.set_hash("removed", sha512_crypt.using(rounds=ROUNDS).hash("synthetic-removed"))
        path.write_bytes(original.to_string())
        entries = [
            entry(
                "site",
                credential("first", "synthetic-first"),
                credential("second", "synthetic-second"),
                credential("explicit", "synthetic-explicit"),
            )
        ]
        self.assertTrue(self.reconcile(entries, check_mode=True))
        self.assertEqual(path.read_bytes(), original.to_string())
        self.assertTrue(self.reconcile(entries))
        migrated = self.read("site")
        self.assertEqual(set(migrated.users()), {"first", "second", "explicit"})
        self.assert_password(migrated, "first", "synthetic-first")
        self.assert_password(migrated, "second", "synthetic-second")
        self.assert_password(migrated, "explicit", "synthetic-explicit")
        self.assertEqual((path.stat().st_uid, path.stat().st_gid, stat.S_IMODE(path.stat().st_mode)), (101, 0, 0o400))
        content = path.read_bytes()
        inode = path.stat().st_ino
        self.assertFalse(self.reconcile(entries))
        self.assertFalse(self.reconcile(entries, check_mode=True))
        self.assertEqual(path.read_bytes(), content)
        self.assertEqual(path.stat().st_ino, inode)
        entries = [entry("site", credential("first", "synthetic-changed"), credential("second", "synthetic-second"))]
        self.assertTrue(self.reconcile(entries))
        updated = self.read("site")
        self.assert_password(updated, "first", "synthetic-changed")
        self.assertFalse(sha512_crypt.verify("synthetic-first", updated.get_hash("first")))
        self.assertEqual(updated.get_hash("second"), migrated.get_hash("second"))

    def test_implicit_standard_rounds_preserve_existing_hash(self):
        path = self.directory / "site.htpasswd"
        htpasswd = HtpasswdFile(default_scheme="sha512_crypt")
        password_hash = sha512_crypt.using(rounds=5000).hash("synthetic-first").replace("rounds=5000$", "")
        htpasswd.set_hash("first", password_hash)
        path.write_bytes(htpasswd.to_string())
        os.chown(path, WORKER_UID, 0)
        path.chmod(0o400)
        original = path.read_bytes()
        entries = [entry("site", credential("first", "synthetic-first"))]
        self.assertFalse(MODULE.reconcile(self.directory, entries, WORKER_UID, 5000))
        self.assertEqual(path.read_bytes(), original)
        self.assertTrue(self.reconcile(entries))
        self.assert_password(self.read("site"), "first", "synthetic-first")

    def test_duplicate_domain_and_alias_entries_merge_later_password_wins(self):
        entries = [
            entry("shared", credential("first", "synthetic-original")),
            entry("shared", credential("first", "synthetic-final"), credential("second", "synthetic-second")),
            entry("shared", {"username": "first"}),
        ]
        self.assertTrue(self.reconcile(entries))
        htpasswd = self.read("shared")
        self.assertEqual(set(htpasswd.users()), {"first", "second"})
        self.assert_password(htpasswd, "first", "synthetic-final")
        self.assert_password(htpasswd, "second", "synthetic-second")

    def test_remove_files_empty_users_and_correct_permissions(self):
        entries = [
            entry("site", credential("first", "synthetic-first")),
            entry("alias", credential("second", "synthetic-second")),
        ]
        self.assertTrue(self.reconcile(entries))
        site = self.directory / "site.htpasswd"
        alias = self.directory / "alias.htpasswd"
        site.chmod(0o644)
        content = site.read_bytes()
        self.assertTrue(self.reconcile(entries))
        self.assertEqual(site.read_bytes(), content)
        self.assertEqual(stat.S_IMODE(site.stat().st_mode), 0o400)
        self.assertTrue(self.reconcile([entry("site"), entry("new-empty")], check_mode=True))
        self.assertTrue(alias.exists())
        self.assertEqual(site.read_bytes(), content)
        self.assertTrue(self.reconcile([entry("site"), entry("new-empty")]))
        self.assertFalse(alias.exists())
        self.assertEqual(site.read_bytes(), b"")
        self.assertFalse((self.directory / "new-empty.htpasswd").exists())

    def test_missing_password_preserves_compliant_user_and_blocks_required_migration(self):
        self.assertTrue(self.reconcile([entry("site", credential("first", "synthetic-first"))]))
        compliant = self.directory / "site.htpasswd"
        unchanged = compliant.read_bytes()
        self.assertFalse(self.reconcile([entry("site", {"username": "first"}, {"username": "missing"})]))
        self.assertEqual(compliant.read_bytes(), unchanged)
        stale = self.directory / "stale.htpasswd"
        original = HtpasswdFile(default_scheme="sha512_crypt")
        original.set_hash("second", apr_md5_crypt.hash("synthetic-second"))
        stale.write_bytes(original.to_string())
        with self.assertRaises(MODULE.ConfigurationError):
            self.reconcile(
                [entry("site", credential("first", "synthetic-change")), entry("stale", {"username": "second"})]
            )
        self.assertEqual(compliant.read_bytes(), unchanged)
        self.assertEqual(stale.read_bytes(), original.to_string())

    def test_atomic_failure_keeps_original_and_removes_temporary_file(self):
        self.assertTrue(self.reconcile([entry("site", credential("first", "synthetic-first"))]))
        path = self.directory / "site.htpasswd"
        original = path.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError("synthetic failure")), self.assertRaises(OSError):
            self.reconcile([entry("site", credential("first", "synthetic-change"))])
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(list(self.directory.iterdir()), [path])

    def test_check_mode_for_new_directory(self):
        directory = self.directory / "absent"
        self.assertTrue(
            MODULE.reconcile(
                directory, [entry("site", credential("first", "synthetic-first"))], WORKER_UID, ROUNDS, True
            )
        )
        self.assertFalse(directory.exists())


if __name__ == "__main__":
    unittest.main()
