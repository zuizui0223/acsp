import copy
import json
import unittest

from paper import validate_global_adapter_supplement as audit


class GlobalAdapterSupplementTests(unittest.TestCase):
    def setUp(self):
        self.rows = audit.ROWS.read_bytes()
        self.result = json.loads(audit.RESULT.read_text(encoding="utf-8"))

    def test_frozen_output_replay(self):
        r = audit.replay(self.rows, self.result)
        self.assertEqual(r["status"], "GLOBAL_ADAPTER_FROZEN_OUTPUT_REPLAY_PASS")
        self.assertEqual((r["declared_taxa"], r["constructible_taxa"], r["evaluable_taxa"]),
                         (48, 44, 35))
        self.assertEqual(r["evaluable_by_group"], {"plant": 16, "animal": 19})
        self.assertEqual(r["descriptive_positive_zero_negative"], [21, 1, 13])
        self.assertAlmostEqual(r["conditional_mean_lift"], .09862179146487055)
        self.assertAlmostEqual(r["bootstrap_ci95"][0], .03856393861151015)
        self.assertAlmostEqual(r["bootstrap_ci95"][1], .16254466745854068)
        self.assertTrue(all(r["gate_checks"].values()))
        self.assertLess(r["descriptive_all_declared_evaluable_fraction"], .75)
        self.assertGreater(r["conditional_evaluability_fraction"], .75)
        self.assertFalse(r["new_independent_confirmation"])
        self.assertFalse(r["raw_occurrence_source_recovered"])

    def test_modified_csv_fails_source_identity(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            audit.replay(self.rows + b"\n", self.result)

    def test_denominator_drift_fails(self):
        bad = copy.deepcopy(self.result)
        bad["conditional_retrospective_evaluability_fraction"] = 35/48
        with self.assertRaisesRegex(ValueError, "conditional_retrospective_evaluability_fraction"):
            audit.replay(self.rows, bad)

    def test_interval_drift_fails(self):
        bad = copy.deepcopy(self.result)
        bad["taxon_bootstrap_95pct_ci"][0] = 0
        with self.assertRaisesRegex(ValueError, "bootstrap CI"):
            audit.replay(self.rows, bad)

    def test_gate_and_claim_drift_fail(self):
        for key in ("explicit_user_target_country_substitution_behavior_changed",
                    "same_cohort_retuning", "validated_japan_core_changed"):
            bad = copy.deepcopy(self.result)
            bad[key] = True
            with self.assertRaisesRegex(ValueError, "Promotion boundary"):
                audit.replay(self.rows, bad)


if __name__ == "__main__":
    unittest.main()
