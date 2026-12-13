"""Original cache provenance is not a historical ecological replay."""
import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from research import audit_campanula_frozen_cache as audit


class CampanulaFrozenCacheIntegrityTests(unittest.TestCase):
    def fixture_copy(self, root):
        for rel in [audit.CACHE / "manifest.json", audit.FREEZE, audit.EXPORTER,
                    *[audit.CACHE / p for p in audit.EXPECTED_FILES]]:
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(audit.ROOT / rel, dst)

    def test_committed_bytes_are_original_cache_not_full_replay(self):
        r = audit.audit()
        self.assertEqual(r["status"], "CAMPANULA_COMMITTED_CACHE_INTEGRITY_PASS_HISTORICAL_REPLAY_NOT_RUN")
        self.assertEqual(r["verified_committed_cache_files"], audit.EXPECTED_FILES)
        self.assertEqual(r["manifest_declared_uncommitted_dem_count"], 4)
        self.assertFalse(r["source_archive_supplied_and_hash_verified"])
        self.assertFalse(r["historical_full_dem_replay_verified"])
        self.assertFalse(r["independent_confirmation"])

    def test_changed_cache_bytes_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture_copy(root)
            p = root / audit.CACHE / "candidate_pool.csv"
            p.write_bytes(p.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Original cache SHA-256 mismatch"):
                audit.audit(root)

    def test_replaced_manifest_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture_copy(root)
            p = root / audit.CACHE / "manifest.json"
            p.write_bytes(p.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Frozen receipt Git blob mismatch"):
                audit.audit(root)

    def test_changed_freeze_receipt_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture_copy(root)
            p = root / audit.FREEZE
            p.write_bytes(p.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Frozen receipt Git blob mismatch"):
                audit.audit(root)

    def test_threshold_change_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.fixture_copy(root)
            p = root / audit.EXPORTER
            p.write_text(p.read_text().replace("0.09945575892925262", "0.2", 1))
            with self.assertRaisesRegex(ValueError, "Historical support threshold changed"):
                audit.audit(root)

    def test_wrong_archive_fails_without_refetch_or_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "not-original.zip"
            p.write_bytes(b"not an original ZIP")
            with self.assertRaisesRegex(ValueError, "source archive SHA-256 mismatch"):
                audit.audit(original_archive=p)

    def test_synthetic_archive_hash_match_is_not_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "synthetic.zip"
            payload = b"synthetic hash verifier fixture only"
            p.write_bytes(payload)
            with mock.patch.object(audit, "ORIGINAL_ARCHIVE_SHA256",
                                   hashlib.sha256(payload).hexdigest()):
                r = audit.audit(original_archive=p)
            self.assertTrue(r["source_archive_supplied_and_hash_verified"])
            self.assertFalse(r["historical_full_dem_replay_verified"])


if __name__ == "__main__":
    unittest.main()
