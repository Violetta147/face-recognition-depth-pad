"""Matched OULU-NPU Protocol 1 (3DDFA V2) E1/E3 pair runner for seeds 44 and 45 on L4/A100."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZipFile

import torch
import yaml
from torch.utils.data import DataLoader

from deepface_pad.colab_cache import copy_progress, file_hash, restore_cache
from deepface_pad.data import PadDataset
from deepface_pad.metrics import aggregate_video_scores
from deepface_pad.oulu_e1 import e1_config
from deepface_pad.oulu_fast import checked_manifest
from deepface_pad.oulu_metrics import attach_attack_types, oulu_metrics
from deepface_pad.oulu_pair import ARTIFACTS, BRANCHES
from deepface_pad.train import build_model, score_loader


ALLOWED_SEEDS = (44, 45)
DEPTH_SHA = "fda2b58e871258906ce7c006e00880fb7d22dcf80aa80480c1992f8724ebc935"
TEST_ARCHIVE_NAME = "rgb-p1-test-0a9c316e4899e0d87b7c.zip"
TEST_MANIFEST_SHA256 = "0a514b83c5e58465d767c597d9098282e829202d177ba37612c92cf0de71cb34"


def e1_seed_config(root: Path, runs: Path, seed: int, batch_size: int = 16) -> dict:
    """Return E1 initializer config for an allowed OULU seed with exact parity to seed 43."""
    if seed not in ALLOWED_SEEDS:
        raise ValueError(f"seed must be one of {ALLOWED_SEEDS}, got {seed}")
    cfg = e1_config(root, runs, batch_size)
    cfg["seed"] = seed
    cfg["experiment_id"] = f"OULU_P1_E1_CDCN_seed{seed}"
    return cfg


def pair_seed_config(
    root: Path,
    starter: Path,
    runs: Path,
    depth_sha: str,
    branch: str,
    seed: int,
) -> dict:
    """Build verified matched E1_CONTINUE or E3_JOINT_BCE config sharing starter best.ckpt."""
    if seed not in ALLOWED_SEEDS:
        raise ValueError(f"seed must be one of {ALLOWED_SEEDS}, got {seed}")
    if branch not in BRANCHES:
        raise ValueError(f"unknown follow-up branch: {branch}")
    lock = json.loads((starter / "e1_dev_lock.json").read_text(encoding="utf-8"))
    if lock.get("protocol") != 1 or lock.get("depth_zip_sha256") != depth_sha or lock.get("seed") != seed:
        raise ValueError("starter has different protocol, depth snapshot, or seed")
    if set(lock["sha256"]) != set(ARTIFACTS):
        raise ValueError("starter lock missing required artifacts")
    for name, digest in lock["sha256"].items():
        if file_hash(starter / name) != digest:
            raise ValueError(f"starter artifact hash mismatch: {name}")
    config = yaml.safe_load((starter / "config.yaml").read_text(encoding="utf-8"))
    if config != e1_seed_config(root, Path(config["runs_dir"]), seed, 16):
        raise ValueError("starter config differs from registered E1 seed config")

    config["experiment_id"] = f"OULU_P1_{branch}"
    config["runs_dir"] = str(runs)
    # Adam starts fresh for both branches; only model weights are loaded.
    config["training"].update(init_checkpoint=str(starter / "best.ckpt"), loader_seed=seed)
    if branch == "E3_JOINT_BCE":
        config["model"]["name"] = "cdcn_official_head"
        config["loss"].update(classification="bce", lambda_cls=1.0)
    return config


def score_locked_seed_pair(
    oulu_base: Path,
    pair_dir: Path,
    work: Path,
    root: Path,
    device: torch.device,
) -> dict:
    """Verify locked Dev pair and evaluate E1_CONTINUE & E3_JOINT_BCE on 600 Test videos."""
    lock_path = pair_dir / "pair_dev_lock.json"
    if not lock_path.is_file():
        raise FileNotFoundError(f"Missing pair_dev_lock.json: {lock_path}")
    lock_sha = file_hash(lock_path)
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    for record in lock["runs"].values():
        run_dir = Path(record["run"])
        for name, expected in record["sha256"].items():
            if file_hash(run_dir / name) != expected:
                raise ValueError(f"Locked Dev artifact changed: {run_dir / name}")

    manifest = root / "p1/test.csv"
    if not manifest.is_file() or not manifest.with_suffix(".json").is_file():
        archive = copy_progress(
            oulu_base / "prepared-cache" / TEST_ARCHIVE_NAME,
            work / TEST_ARCHIVE_NAME,
            "Fetch cached Test RGB",
        )
        with ZipFile(archive) as zf:
            index = json.loads(zf.read("CACHE_INDEX.json"))
        if index["sha256"].get("p1/test.csv") != TEST_MANIFEST_SHA256:
            raise ValueError("Unexpected Test manifest in RGB archive")
        restore_cache(root, archive, index["identity"])
        archive.unlink()
    if file_hash(manifest) != TEST_MANIFEST_SHA256:
        raise ValueError("Unexpected Test manifest SHA-256")
    test_df, _ = checked_manifest(manifest, root, "test")
    if len(test_df) != 4800 or test_df.video_id.nunique() != 600 or test_df.depth_path.ne("").any():
        raise ValueError("Expected 600 Test videos and 4,800 RGB frames")

    results: dict[str, dict] = {}
    for branch, record in lock["runs"].items():
        run_dir = Path(record["run"])
        output = pair_dir / "locked-test" / branch
        output.mkdir(parents=True, exist_ok=True)
        result_path = output / "test_metrics.json"
        binding = {"pair_dev_lock_sha256": lock_sha, "test_manifest_sha256": TEST_MANIFEST_SHA256}
        if result_path.is_file():
            saved = json.loads(result_path.read_text(encoding="utf-8"))
            if saved.get("binding") != binding:
                raise ValueError(f"Existing result has different inputs: {result_path}")
            results[branch] = saved["metrics"]
            continue

        config = yaml.safe_load((run_dir / "config.yaml").read_text(encoding="utf-8"))
        threshold = json.loads((run_dir / "threshold.json").read_text(encoding="utf-8"))
        if threshold["source"] != "validation" or threshold["threshold"] != lock["dev_metrics"][branch]["threshold"]:
            raise ValueError(f"Unexpected Dev threshold for {branch}")

        dataset = PadDataset(
            manifest,
            root,
            "test",
            config["data"]["image_size"],
            normalization=config["data"]["normalization"],
        )
        loader = DataLoader(
            dataset,
            batch_size=config["training"]["batch_size"],
            num_workers=config["training"]["workers"],
        )
        model = build_model(config).to(device)
        ckpt = torch.load(run_dir / "best.ckpt", map_location=device, weights_only=False)
        model.load_state_dict(ckpt["model"])
        frames = score_loader(model, loader, device)
        videos = attach_attack_types(
            aggregate_video_scores(frames, config["evaluation"]["aggregation"]),
            test_df,
        )
        metrics = oulu_metrics(videos, threshold["threshold"])
        metrics["acer_pooled"] = (metrics["apcer_pooled"] + metrics["bpcer"]) / 2
        results[branch] = metrics

        frames.to_csv(output / "test_frame_scores.csv", index=False)
        videos.to_csv(output / "test_scores.csv", index=False)
        temp = result_path.with_suffix(".tmp")
        temp.write_text(json.dumps({"binding": binding, "metrics": metrics}, indent=2) + "\n", encoding="utf-8")
        temp.replace(result_path)
        del model

    print(json.dumps(results, indent=2), flush=True)
    print("PAIR_SEED_TEST_READY", pair_dir / "locked-test", flush=True)
    return results
