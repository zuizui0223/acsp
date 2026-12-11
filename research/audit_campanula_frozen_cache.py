#!/usr/bin/env python3
"""Verify archived Campanula cache bytes, not the full historical DEM replay.

This is an offline development-fixture audit. It does not read field values
into a model, fetch GBIF/GSI, export coordinates, or recreate historical patches.
An optional privately supplied exact source ZIP can be authenticated by hash;
even that authentication does not imply that the historical model was replayed.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("field_validation/campanula_microdonta/development_data")
FREEZE = Path("research/campanula_development_freeze_v1.json")
EXPORTER = Path("research/campanula_robust_support_patch_export.py")
MANIFEST_BLOB = "234ccd3ee28dc076305d3d45551917dc921c805b"
FREEZE_BLOB = "86e8a3f79336cb501f2596a6eb6cec457310db9d"
SOURCE_RUN = 31856717236
ORIGINAL_ARCHIVE_SHA256 = "d05de653400abc76537aeeb3554506fbf8fd0e197f381401cb3a03e69b058ce8"
EXPECTED_FILES = {
    "gbif_training_occurrences_through_2025.csv": {
        "sha256": "93728631b4acff7e6ce0dab673924c58fd145428df4c4f92557cf0612aefc9bf",
        "bytes": 51321, "rows": 281,
    },
    "candidate_pool.csv": {
        "sha256": "18539d000cb8391f4d6d04116e469a088b9f7539bc30c9aa882b2c72e5aced09",
        "bytes": 302048, "rows": 97,
    },
    "detection_clusters.csv": {
        "sha256": "bbc47e187e2682494594f20aff649427bc822c8818ec46d8483328b8b37c6fc0",
        "bytes": 895, "rows": 19,
    },
}
EXPECTED_DEM_FILES = (
    "gsi_02d7024d473d0b2d.tif",
    "gsi_4867a2c26d122c44.tif",
    "gsi_4ea5609c14c17bd8.tif",
    "gsi_8de1699745175287.tif",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256_file(path: Path) -> str:
    require(path.is_file() and not path.is_symlink(), "Missing or symlinked source file: " + path.name)
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def checked_json(path: Path, expected_blob: str) -> dict:
    require(path.is_file() and not path.is_symlink(), "Missing or symlinked frozen receipt: " + path.name)
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    require(blob == expected_blob, "Frozen receipt Git blob mismatch: " + path.name)
    return json.loads(raw)


def csv_count(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, None)
        require(bool(header), "Missing CSV header: " + path.name)
        count = 0
        for row in reader:
            require(len(row) == len(header), "CSV column count drift: " + path.name)
            count += 1
        return count


def verify_original_archive(path: Path) -> None:
    require(sha256_file(path) == ORIGINAL_ARCHIVE_SHA256,
            "Original Campanula source archive SHA-256 mismatch")


def audit(root: Path = ROOT, original_archive: Path | None = None) -> dict:
    manifest = checked_json(root / CACHE / "manifest.json", MANIFEST_BLOB)
    freeze = checked_json(root / FREEZE, FREEZE_BLOB)
    require(manifest["dataset_role"] == "development_only" and
            manifest["training_year_max"] == 2025,
            "Development role / historical year boundary changed")
    require(freeze["scientific_role"] == "development_instrument_not_independent_confirmation",
            "Development fixture promoted to independent confirmation")
    require(freeze["development_inputs"]["gbif_cache_workflow_run"] == SOURCE_RUN,
            "Frozen source run changed")
    require(set(manifest["dem_files_not_committed"]) == set(EXPECTED_DEM_FILES),
            "Frozen external DEM inventory changed")
    require(set(manifest["files"]) == set(EXPECTED_FILES), "Frozen cache file set changed")
    actual = {}
    for name, expected in EXPECTED_FILES.items():
        p = root / CACHE / name
        require(manifest["files"][name] == {
            "sha256": expected["sha256"], "bytes": expected["bytes"]
        }, "Frozen cache manifest entry drift: " + name)
        digest = sha256_file(p)
        require(digest == expected["sha256"], "Original cache SHA-256 mismatch: " + name)
        require(p.stat().st_size == expected["bytes"], "Original cache size mismatch: " + name)
        count = csv_count(p)
        require(count == expected["rows"], "Original cache row count mismatch: " + name)
        actual[name] = {"sha256": digest, "bytes": p.stat().st_size, "rows": count}

    # Confirm the frozen scientific constants without executing the exporter
    # or reading any of the location-bearing CSVs into a prediction model.
    constants = {}
    for node in ast.parse((root / EXPORTER).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                constants[node.targets[0].id] = ast.literal_eval(node.value)
            except (TypeError, ValueError):
                pass
    primary = freeze["frozen_primary_rule"]
    require(constants.get("FROZEN_SUPPORT_THRESHOLD") == primary["support_threshold"] ==
            0.09945575892925262, "Historical support threshold changed")
    require(constants.get("EXPECTED_CANONICAL_CELLS") ==
            primary["campanula_canonical_cells_at_threshold"] == 2367,
            "Historical selected-cell expectation changed")
    require(constants.get("EXPECTED_RECOVERY") == 19 and
            primary["campanula_canonical_recovery"] == "19/19" and
            constants.get("PRIMARY_RADIUS_KM") == primary["radius_km"] == 1.0,
            "Historical recovery expectation changed")
    require(constants.get("FROZEN_THRESHOLD_TOLERANCE") == 1e-12,
            "Historical threshold tolerance changed")
    if original_archive is not None:
        verify_original_archive(original_archive)
    return {
        "status": "CAMPANULA_COMMITTED_CACHE_INTEGRITY_PASS_HISTORICAL_REPLAY_NOT_RUN",
        "source_workflow_run": SOURCE_RUN,
        "source_archive_sha256": ORIGINAL_ARCHIVE_SHA256,
        "source_archive_supplied_and_hash_verified": original_archive is not None,
        "historical_source_artifact_availability_checked_by_offline_audit": False,
        "manifest_declared_uncommitted_dem_count": len(EXPECTED_DEM_FILES),
        "verified_committed_cache_files": actual,
        "archived_selected_cells_expectation": 2367,
        "archived_recovery_expectation": "19/19",
        "historical_full_dem_replay_verified": False,
        "new_occurrence_or_dem_queries_performed": False,
        "independent_confirmation": False,
        "validated_japan_core_modified": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-archive", type=Path, help="Exact privately retained original ZIP; never uploaded by this command")
    args = parser.parse_args()
    print(json.dumps(audit(original_archive=args.original_archive), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
