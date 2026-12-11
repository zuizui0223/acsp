"""Regression tests for an honest, source-locked GBIF publication handoff."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from paper import validate_submission_data_decision as gate


class SubmissionGBIFDecisionTests(unittest.TestCase):
    def test_original_evidence_and_author_gate_remain_separate(self):
        result = gate.validate()
        self.assertEqual(result["status"], "HISTORICAL_GBIF_SOURCE_DECISION_HANDOFF_VERIFIED")
        self.assertEqual((result["japan_confirmatory_pairs"], result["declared_folds"]), (96, 480))
        self.assertTrue(result["original_result_statistic_replay_verified_october_2026"])
        self.assertFalse(result["original_training_heldout_rows_authenticated"])
        self.assertFalse(result["historical_GBIF_record_DOI_verified"])
        self.assertFalse(result["author_submission_ready"])
        self.assertFalse(result["latest_original_Actions_artifacts_checked_by_this_offline_validator"])
        self.assertFalse(result["new_GBIF_download_replaces_historical_input"])
        self.assertFalse(result["validated_japanese_core_modified"])

    def test_missing_fallback_is_rejected(self):
        original = gate.DECISION.read_text(encoding="utf-8")
        self.assertIn("## Decision B — original used-record sources remain unavailable", original)
        with tempfile.TemporaryDirectory() as folder:
            damaged = Path(folder) / "decision.md"
            damaged.write_text(original.replace(
                "## Decision B — original used-record sources remain unavailable",
                "## Decision B — confirmed original rows recovered", 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing editorial claim boundary"):
                gate.validate(decision_path=damaged)

    def test_fabricated_specific_download_doi_is_rejected(self):
        original = gate.DECISION.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            damaged = Path(folder) / "decision.md"
            damaged.write_text(original + "\nGBIF DOI: https://doi.org/10.15468/dl.fake123\n",
                               encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unverified source-specific GBIF DOI"):
                gate.validate(decision_path=damaged)

    def test_original_historical_effect_mutation_is_rejected(self):
        original = json.loads(gate.RECEIPT.read_text(encoding="utf-8"))
        fake = copy.deepcopy(original)
        fake["independent_recomputation"]["mean_lift_10km"] = .999
        with tempfile.TemporaryDirectory() as folder:
            damaged = Path(folder) / "receipt.json"
            damaged.write_text(json.dumps(fake), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Source receipt numeric drift"):
                gate.validate(receipt_path=damaged)

    def test_original_result_archive_cannot_be_labelled_as_raw_input(self):
        original = json.loads(gate.RECEIPT.read_text(encoding="utf-8"))
        fake = copy.deepcopy(original)
        fake["archive_contents"]["unmodified_original_training_occurrences_csv_present"] = True
        with tempfile.TemporaryDirectory() as folder:
            damaged = Path(folder) / "receipt.json"
            damaged.write_text(json.dumps(fake), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Raw original input archive status changed"):
                gate.validate(receipt_path=damaged)

    def test_manuscript_doi_claim_cannot_be_changed_by_editorial_packet(self):
        original = gate.MANUSCRIPT.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            damaged = Path(folder) / "manuscript.md"
            damaged.write_text(original.replace(
                "No GBIF download DOI has been verified for this exact frozen input",
                "A new GBIF download DOI identifies this exact historical input",
                1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Manuscript original input attribution"):
                gate.validate(manuscript_path=damaged)

    def test_external_approval_must_not_be_inferred_from_result(self):
        original = gate.source_audit.audit()
        forged = dict(original)
        forged["journal_submission_ready"] = True
        with mock.patch.object(gate.source_audit, "audit", return_value=forged):
            with self.assertRaisesRegex(ValueError, "source citation gate"):
                gate.validate()


if __name__ == "__main__":
    unittest.main()
