"""Check that deduplication preserves the bytes referenced by locked research."""
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def test_relocated_evidence_matches_recorded_bytes():
    catalog = json.loads((ROOT / "docs/EVIDENCE_LOCATIONS.json").read_text(encoding="utf-8"))
    previous = set()
    for entry in catalog["entries"]:
        assert entry["previous_path"] not in previous
        previous.add(entry["previous_path"])
        path = (ROOT / entry["canonical_path"]).resolve()
        assert path.is_relative_to((ROOT / "evidence/face-pad/runs").resolve())
        assert path.stat().st_size == entry["bytes"]
        assert sha256(path) == entry["sha256"]
        assert not (ROOT / entry["previous_path"]).exists()


def test_original_round5_freeze_still_matches_checkpoints_and_metadata():
    freeze = json.loads((ROOT / "artifacts/round5-full-audit-20261016/comparison_freeze.json").read_text())
    for run in freeze["runs"].values():
        for name, expected in run["hashes"].items():
            assert sha256(ROOT / "evidence/face-pad/runs" / run["run"] / name) == expected


def test_round6_depth_reference_resolves_without_changing_snapshot():
    reference = json.loads((ROOT / "configs/round6/depth_reference.json").read_text())
    assert sha256(ROOT / reference["reference"]) == reference["snapshot_sha256"]


def test_evidence_map_validation_sources_exist():
    mapping = json.loads((ROOT / "docs/HOOK_EVIDENCE_MAP.json").read_text())
    for run in mapping["runs"]:
        for key, relative in run["paths"].items():
            assert sha256(ROOT / relative) == run["sha256"][key]
