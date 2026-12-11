#!/usr/bin/env python3
"""Fail-closed editorial check for an unresolved historical GBIF source gate.

This verifies the *recorded* evidence and prevents false submission-ready
language. It never reads private occurrences, queries GBIF, creates a DOI,
authenticates an unseen archive, or approves authorship.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from paper import audit_gbif_citation_provenance as source_audit
from paper import validate_submission_alignment as paper_alignment

ROOT = Path(__file__).resolve().parents[1]
DECISION = ROOT / "paper/GBIF_HISTORICAL_INPUT_SUBMISSION_DECISION.md"
RECEIPT = ROOT / "validation/acsp_original_v2_archival_reconciliation_20261028.json"
MANUSCRIPT = ROOT / "paper/MANUSCRIPT_ROBUST_PATCH_DRAFT.md"
README = ROOT / "paper/SUBMISSION_READINESS.md"

EXPECTED_SOURCE_RUNS = {"cohort": 32335791948, "confirmation": 32337884576}
EXPECTED_ARTIFACTS = {"cohort": 9394691112, "confirmation": 9396133154}
EXPECTED_ZIP_HASHES = {
    "cohort": "cc0f949649491439f91e1b90d01d48acbd3f7fffc6833a75105a3bc175a5faf3",
    "confirmation": "f23c23afe4863f816f2b3a0780d9a39d6eddb383512188a0bf572dcdf055936f",
}
EXPECTED_EFFECT = 0.08558708102617191
EXPECTED_CI = (0.051186296271122624, 0.12165096941745603)
EXPECTED_P = 3.333222225925803e-05


def require(predicate: bool, explanation: str) -> None:
    if not predicate:
        raise ValueError(explanation)


def same_number(value: object, target: float, name: str) -> None:
    require(isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isclose(value, target, abs_tol=1e-13, rel_tol=0.0),
            "Source receipt numeric drift: " + name)


def validate(
    *, decision_path: Path = DECISION, receipt_path: Path = RECEIPT,
    manuscript_path: Path = MANUSCRIPT, readiness_path: Path = README,
) -> dict[str, object]:
    # Existing audited source semantics and manuscript alignment are the
    # authorities. This checker does not silently replace their tests.
    source = source_audit.audit()
    alignment = paper_alignment.run()
    require(source["status"] == "ORIGINAL_INPUT_CITATION_NOT_YET_RECOVERED",
            "Historical GBIF input status silently changed")
    require(source["journal_submission_ready"] is False and
            source["frozen_GBIF_download_DOI_verified"] is False and
            source["raw_fold_occurrence_csv_in_declared_upload"] is False and
            source["original_datasetKey_transferred_by_record_converter"] is False,
            "Historical source citation gate silently promoted")
    require(alignment["status"] == "submission_alignment_passed" and
            alignment["confirmation_pairs"] == 96 and
            alignment["confirmation_folds"] == 480 and
            alignment["global_product_promoted"] is False,
            "Frozen Japanese paper boundaries changed")

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    require(receipt["status"] ==
            "ORIGINAL_RESULTS_RECOVERED_AND_STATISTICS_REPRODUCED_INPUT_ROWS_STILL_MISSING",
            "Original results/input separation changed")
    require(receipt["source_runs"] == EXPECTED_SOURCE_RUNS, "Original run identity drift")
    for k in ("cohort", "confirmation"):
        original = receipt["artifacts"][k]
        require(original["id"] == EXPECTED_ARTIFACTS[k], "Original artifact identity drift " + k)
        require(original["archive_sha256"] == EXPECTED_ZIP_HASHES[k],
                "Original archive SHA-256 drift " + k)
    contents = receipt["archive_contents"]
    require((contents["cohort_identity_rows"], contents["pair_results"],
             contents["fold_rows_all_radii"], contents["declared_folds_per_radius"])
            == (96, 96, 1920, 480), "Original result denominator drift")
    require(contents["unmodified_original_training_occurrences_csv_present"] is False
            and contents["unmodified_original_held_out_occurrences_csv_present"] is False,
            "Raw original input archive status changed")
    infer = receipt["independent_recomputation"]
    same_number(infer["mean_lift_10km"], EXPECTED_EFFECT, "mean lift")
    for i in range(2):
        same_number(infer["pair_bootstrap_95_ci"][i], EXPECTED_CI[i], "bootstrap interval")
    same_number(infer["one_sided_signflip_p"], EXPECTED_P, "sign-flip p")
    require(receipt["scientific_claims"]["original_occurrence_inputs_recovered"] is False
            and receipt["scientific_claims"]["original_GBIF_download_DOI_verified"] is False,
            "Source receipt falsely reports record recovery")

    content = decision_path.read_text(encoding="utf-8")
    manuscript = manuscript_path.read_text(encoding="utf-8")
    readiness = readiness_path.read_text(encoding="utf-8")
    markers = (
        "STATUS: HISTORICAL_INPUTS_NOT_AUTHENTICATED",
        "## Decision A — an independently authenticated original private backup is recovered",
        "## Decision B — original used-record sources remain unavailable",
        "## Decision C — run a new independent study",
        "author_submission_ready=false",
        "Original 2026-08-20 identity ZIP and official result ZIP",
        "GBIF occurrence inputs",
        "96 taxon–region",
        "480 declared fold",
        "not a claim of fresh December ZIP retrieval",
    )
    for marker in markers:
        require(marker in content, "Missing editorial claim boundary: " + marker)
    require("GBIF_HISTORICAL_INPUT_SUBMISSION_DECISION.md" in readiness,
            "Submission readiness does not reference author data decision")
    require("## Data and code availability" in manuscript and
            "No GBIF download DOI has been verified for this exact frozen input" in manuscript,
            "Manuscript original input attribution language changed")
    require("not included in the declared GitHub Actions result upload" in manuscript,
            "Manuscript raw-input absence no longer reported")
    require("To be completed using the target journal's CRediT taxonomy" in manuscript and
            "To be completed by the authors before submission" in manuscript,
            "Authorship/conflict declarations silently marked complete")
    # A journal-ready DOI is NOT present. General GBIF policy links are okay,
    # but no specific citation DOI can be retroactively assigned here.
    require(not re.search(r"(?i)(?:https?://)?doi\.org/10\.15468/(?:dl\.)?[a-z0-9-]+", content),
            "Unverified source-specific GBIF DOI inserted in decision handoff")
    require(all(content.count(k) == 1 for k in
                ("## Decision A", "## Decision B", "## Decision C")),
            "Editorial option set changed")
    return {
        "status": "HISTORICAL_GBIF_SOURCE_DECISION_HANDOFF_VERIFIED",
        "japan_confirmatory_pairs": 96,
        "declared_folds": 480,
        "original_result_statistic_replay_verified_october_2026": True,
        "original_training_heldout_rows_authenticated": False,
        "historical_GBIF_record_DOI_verified": False,
        "latest_original_Actions_artifacts_checked_by_this_offline_validator": False,
        "author_submission_ready": False,
        "coauthors_approved": False,
        "new_GBIF_download_replaces_historical_input": False,
        "validated_japanese_core_modified": False,
    }


def main() -> int:
    print(json.dumps(validate(), indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
