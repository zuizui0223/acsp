#!/usr/bin/env python3
"""Replay the already-confirmed automatic-adapter result from pinned output rows.

This is an editorial/source-alignment audit, not a new held-out experiment.
It requires no GBIF or DEM queries and makes no claims about missing raw inputs.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "validation/acsp_global_availability_parity_confirmation_result_v2.json"
ROWS = ROOT / "validation/acsp_global_availability_parity_heldout_results_v2.csv"
CSV_SHA256 = "d266225f6eea2368a10830b1aa6212f9baf279a925475b25d10cbff2e63440b1"
ARCHIVE_SHA256 = "sha256:68f133bb9b6dd0f22663aa385c697f03b6719eda545e844ac498761b1d347867"
BOOTSTRAP_SEED = 2026090703
BOOTSTRAP_DRAWS = 10000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, name):
    require(math.isclose(float(actual), float(expected), abs_tol=1e-12, rel_tol=0),
            "Frozen result mismatch: " + name)


def replay(rows_bytes, canonical):
    require(hashlib.sha256(rows_bytes).hexdigest() == CSV_SHA256,
            "Original held-out output CSV SHA-256 mismatch")
    source = canonical["source_workflow"]
    require(source["run_id"] == 34174350904 and source["artifact_id"] == 10036923813,
            "Original workflow/artifact identity drift")
    require(source["head_sha"] == "00e141e8714b9adac44e5d518be30870c820141a",
            "Original workflow source commit drift")
    require(source["artifact_digest"] == ARCHIVE_SHA256 and
            source["heldout_taxon_results_sha256"] == CSV_SHA256,
            "Frozen source artifact or output digest drift")
    require(canonical["status"] == "GLOBAL_AVAILABILITY_PARITY_CONFIRMATION_V2_COMPLETE",
            "Frozen experiment status drift")

    rows = list(csv.DictReader(io.StringIO(rows_bytes.decode("utf-8"), newline="")))
    require(len(rows) == 48 and len({r["speciesKey"] for r in rows}) == 48,
            "Declared taxon identities must remain 48 distinct species")
    require([int(r["availability_pair_id"]) for r in rows] == list(range(1, 49)),
            "Frozen taxon row order drift")
    groups = ("plant", "animal")
    require(all(sum(r["taxon_group"] == g for r in rows) == 24 for g in groups),
            "Frozen 24 plant / 24 animal composition drift")
    states = ("ROBUST_READY_PREHELDOUT", "ROBUST_EMPTY", "SENTINEL_OR_ABSTAIN")
    counts = {s: sum(r["preheldout_availability_state"] == s for r in rows) for s in states}
    require(counts == {"ROBUST_READY_PREHELDOUT": 43, "ROBUST_EMPTY": 1,
                       "SENTINEL_OR_ABSTAIN": 4}, "Frozen availability states drift")
    require(counts == canonical["preheldout_state_counts"], "Availability receipt mismatch")

    evaluable = []
    for r in rows:
        require(float(r["primary_radius_km"]) == 10, "Primary endpoint changed")
        require(all(r[k] == "False" for k in ("same_cohort_retuning",
                    "taxon_or_country_replacement", "validated_japan_core_changed")),
                "Frozen analysis boundary changed")
        state, temporal = r["preheldout_availability_state"], r["temporal_status"]
        n_patches = int(r["candidate_patch_count"])
        n_recent = int(r["recent_heldout_occurrence_rows"])
        require(n_patches >= 0 and n_recent >= 0, "Negative count")
        if state == "SENTINEL_OR_ABSTAIN":
            require(temporal == "not_applicable_nonconstructible" and n_patches == 0 and
                    n_recent == 0 and r["heldout_2021_2025_opened"] == "False",
                    "Abstention must not be treated as a measured biological failure")
        elif state == "ROBUST_EMPTY":
            require(n_patches == 0 and temporal == "evaluated" and n_recent > 0,
                    "Original valid-empty row must remain evaluable")
        else:
            require(state == "ROBUST_READY_PREHELDOUT" and n_patches > 0,
                    "Ready row must have candidate patches")
            require(temporal in ("evaluated", "zero_recent_country_records"),
                    "Unexpected temporal status")
        if temporal == "evaluated":
            require(r["heldout_2021_2025_opened"] == "True" and n_recent > 0,
                    "Evaluable taxon lacks original held-out observations")
            robust = float(r["robust_recall"])
            random = float(r["random_recall_mean"])
            lift = float(r["robust_minus_random_recall"])
            require(0 <= robust <= 1 and 0 <= random <= 1 and math.isfinite(lift),
                    "Invalid recall or lift")
            close(lift, robust - random, "taxon robust-minus-random")
            if state == "ROBUST_EMPTY":
                require(robust == random == lift == 0, "Valid empty must contribute zero")
            evaluable.append((r["taxon_group"], lift))
        else:
            require(r["robust_minus_random_recall"] == "" and
                    r["robust_recall"] == "" and r["random_recall_mean"] == "",
                    "Unevaluable rows must remain missing, not zero")
            if temporal == "zero_recent_country_records":
                require(n_recent == 0 and r["heldout_2021_2025_opened"] == "True",
                        "No-recent-record status drift")

    constructible = counts["ROBUST_READY_PREHELDOUT"] + counts["ROBUST_EMPTY"]
    n_evaluable = len(evaluable)
    require(constructible == 44 and n_evaluable == 35, "Frozen denominators drift")
    availability = constructible / len(rows)
    conditional = n_evaluable / constructible
    values = np.asarray([x[1] for x in evaluable], dtype=np.float64)
    mean = float(values.mean())
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    bootstrap = rng.choice(values, size=(BOOTSTRAP_DRAWS, len(values)), replace=True).mean(axis=1)
    interval = np.quantile(bootstrap, [0.025, 0.975]).tolist()
    subgroup = {g: [v for group, v in evaluable if group == g] for g in groups}
    means = {g: float(np.mean(subgroup[g])) for g in groups}
    require(canonical["taxon_count"] == len(rows), "Declared denominator mismatch")
    require(canonical["robust_constructible_taxa"] == constructible, "Constructible count mismatch")
    require(canonical["temporally_evaluable_constructible_taxa"] == n_evaluable,
            "Evaluable count mismatch")
    for key, value in (
        ("robust_constructible_fraction", availability),
        ("conditional_retrospective_evaluability_fraction", conditional),
        ("conditional_mean_robust_minus_random_recall", mean),
        ("plant_mean_robust_minus_random_recall", means["plant"]),
        ("animal_mean_robust_minus_random_recall", means["animal"]),
    ):
        close(value, canonical[key], key)
    for i in range(2):
        close(interval[i], canonical["taxon_bootstrap_95pct_ci"][i], "bootstrap CI")
    gates = {
        "availability_constructible_fraction": availability >= .75,
        "conditional_retrospective_evaluability": conditional >= .75,
        "mean_robust_minus_random_lift_positive": mean > 0,
        "bootstrap_95_ci_lower_positive": interval[0] > 0,
        "plant_mean_nonnegative": means["plant"] >= 0,
        "animal_mean_nonnegative": means["animal"] >= 0,
    }
    require(gates == canonical["gate_checks"] and all(gates.values()) and
            canonical["overall_pass"] is True and canonical["global_automatic_adapter_promoted"] is True,
            "Frozen six-gate decision drift")
    require(canonical["explicit_user_target_country_substitution_behavior_changed"] is False and
            canonical["same_cohort_retuning"] is False and canonical["validated_japan_core_changed"] is False,
            "Promotion boundary drift")
    return {
        "status": "GLOBAL_ADAPTER_FROZEN_OUTPUT_REPLAY_PASS",
        "source_csv_sha256": CSV_SHA256,
        "declared_taxa": 48,
        "constructible_taxa": constructible,
        "constructible_fraction": availability,
        "evaluable_taxa": n_evaluable,
        "conditional_evaluability_fraction": conditional,
        "descriptive_all_declared_evaluable_fraction": n_evaluable / len(rows),
        "valid_empty_evaluable_taxa": 1,
        "not_constructible_taxa": 4,
        "constructible_without_recent_records": 9,
        "evaluable_by_group": {g: len(subgroup[g]) for g in groups},
        "conditional_mean_lift": mean,
        "bootstrap_ci95": interval,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_draws": BOOTSTRAP_DRAWS,
        "conditional_group_means": means,
        "descriptive_positive_zero_negative": [int((values > 0).sum()),
                                                int((values == 0).sum()),
                                                int((values < 0).sum())],
        "gate_checks": gates,
        "raw_occurrence_source_recovered": False,
        "new_independent_confirmation": False,
        "author_submission_ready": False,
    }


def run():
    return replay(ROWS.read_bytes(), json.loads(RESULT.read_text(encoding="utf-8")))


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True))
