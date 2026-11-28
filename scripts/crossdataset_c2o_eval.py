"""Zero-shot Cross-Dataset Evaluation (CASIA-FASD -> OULU-NPU Protocol 1 Test)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader
import yaml

from deepface_pad.colab_cache import copy_progress, file_hash, restore_cache
from deepface_pad.data import PadDataset
from deepface_pad.metrics import aggregate_video_scores
from deepface_pad.oulu_fast import checked_manifest
from deepface_pad.oulu_metrics import attach_attack_types, oulu_metrics
from deepface_pad.progress import Progress
from deepface_pad.train import build_model, score_loader


TEST_ARCHIVE_NAME = "rgb-p1-test-0a9c316e4899e0d87b7c.zip"
TEST_MANIFEST_SHA256 = "0a514b83c5e58465d767c597d9098282e829202d177ba37612c92cf0de71cb34"

LOCKED_CASIA_RUNS = {
    "E1_43": {
        "model_family": "E1",
        "seed": 43,
        "run_id": "ROUND6_CASIA_E1_CDCN_OFFICIAL_seed43_20261022T014520Z",
        "best_ckpt_sha256": "5b320e67f0087359cf5c9bc3960266bb05afd3aaceb934ca50ed3118826360a7",
    },
    "E1_44": {
        "model_family": "E1",
        "seed": 44,
        "run_id": "ROUND6_CASIA_E1_CDCN_OFFICIAL_seed44_20261022T023108Z",
        "best_ckpt_sha256": "a6c059d7b408324be80ab6c2cd4ff396a22afb06724cb9e5770d396b8161bb42",
    },
    "E1_45": {
        "model_family": "E1",
        "seed": 45,
        "run_id": "ROUND6_CASIA_E1_CDCN_OFFICIAL_seed45_20261022T031641Z",
        "best_ckpt_sha256": "e2dc4dd78b99d4e0c4c29a9ae39fc48914b6d9a7a5b6a1c5396f44144d01953e",
    },
    "E3_43": {
        "model_family": "E3",
        "seed": 43,
        "run_id": "ROUND6_CASIA_E3_CDCN_OFFICIAL_JOINT_BCE_seed43_20261022T020926Z",
        "best_ckpt_sha256": "9c7835aed57c4cefd3f04eb55c52caec9fd75803d25558b5539c758874e2ea4c",
    },
    "E3_44": {
        "model_family": "E3",
        "seed": 44,
        "run_id": "ROUND6_CASIA_E3_CDCN_OFFICIAL_JOINT_BCE_seed44_20261022T025516Z",
        "best_ckpt_sha256": "214e1ea24a350bf4382e1a3ce2866ad82d595aaca3ca52341f348d96728325f5",
    },
    "E3_45": {
        "model_family": "E3",
        "seed": 45,
        "run_id": "ROUND6_CASIA_E3_CDCN_OFFICIAL_JOINT_BCE_seed45_20261022T034049Z",
        "best_ckpt_sha256": "a7c8bef52a0bb79fbcb0ff70aaf827cc5047f84a72b541c22b9312f26d35ca48",
    },
    "E4_42": {
        "model_family": "E4",
        "seed": 42,
        "run_id": "CASIA_E4_CDCN_OFFICIAL_STAGED_FOCAL_seed42_20261015T210039Z",
        "best_ckpt_sha256": "5dd4bda1153fe79fcfe590eb488c70dd63d39e89421729b88ad9d36140154231",
    },
}


def verify_casia_run(runs_root: Path, key: str) -> tuple[Path, dict, float, str]:
    """Verify frozen CASIA checkpoint hash and return (run_dir, config, val_threshold, ckpt_sha)."""
    spec = LOCKED_CASIA_RUNS[key]
    run_dir = runs_root / spec["run_id"]
    ckpt_path = run_dir / "best.ckpt"
    if not ckpt_path.is_file():
        raise FileNotFoundError(f"Missing frozen checkpoint: {ckpt_path}")
    actual_sha = file_hash(ckpt_path)
    if actual_sha != spec["best_ckpt_sha256"]:
        raise ValueError(f"Checkpoint SHA-256 mismatch for {key}: {actual_sha} != {spec['best_ckpt_sha256']}")
    config = yaml.safe_load((run_dir / "config.yaml").read_text(encoding="utf-8"))
    threshold_payload = json.loads((run_dir / "threshold.json").read_text(encoding="utf-8"))
    if threshold_payload.get("source") != "validation":
        raise ValueError(f"Threshold must originate from source validation for {key}")
    return run_dir, config, float(threshold_payload["threshold"]), actual_sha


def restore_oulu_test_rgb(prepared_cache: Path, work: Path, root: Path) -> tuple[Path, pd.DataFrame]:
    """Restore read-only OULU P1 Test RGB cache and verify all 4,800 frames / 600 videos."""
    manifest = root / "p1/test.csv"
    if not manifest.is_file() or not manifest.with_suffix(".json").is_file():
        archive = copy_progress(prepared_cache / TEST_ARCHIVE_NAME, work / TEST_ARCHIVE_NAME, "Fetch cached Test RGB")
        with ZipFile(archive) as zf:
            index = json.loads(zf.read("CACHE_INDEX.json"))
        if index["sha256"].get("p1/test.csv") != TEST_MANIFEST_SHA256:
            raise ValueError("Unexpected Test manifest SHA-256 in RGB archive")
        restore_cache(root, archive, index["identity"])
        archive.unlink()
    if file_hash(manifest) != TEST_MANIFEST_SHA256:
        raise ValueError(f"Unexpected OULU Test manifest SHA-256: {manifest}")
    test_df, _ = checked_manifest(manifest, root, "test")
    if len(test_df) != 4800 or test_df.video_id.nunique() != 600 or test_df.depth_path.ne("").any():
        raise ValueError("Expected 600 Test videos and 4,800 RGB frames")
    return manifest, test_df


def summarize_3seed(results: dict[str, dict]) -> dict:
    """Compute 3-seed (43, 44, 45) mean/SD and paired E3 - E1 deltas for Cross-Dataset C->O."""
    metrics_list = ("auc", "eer", "acer", "acer_pooled", "apcer", "bpcer")
    summary: dict[str, dict] = {}
    for family in ("E1", "E3"):
        summary[family] = {}
        for m in metrics_list:
            vals = [float(results[f"{family}_{seed}"]["source_threshold_metrics"][m]) for seed in (43, 44, 45)]
            summary[family][m] = {
                "mean": float(np.mean(vals)),
                "sample_sd_ddof1": float(np.std(vals, ddof=1)),
            }
    paired_delta_acer = {
        str(seed): float(
            results[f"E3_{seed}"]["source_threshold_metrics"]["acer"]
            - results[f"E1_{seed}"]["source_threshold_metrics"]["acer"]
        )
        for seed in (43, 44, 45)
    }
    paired_delta_auc = {
        str(seed): float(
            results[f"E3_{seed}"]["source_threshold_metrics"]["auc"]
            - results[f"E1_{seed}"]["source_threshold_metrics"]["auc"]
        )
        for seed in (43, 44, 45)
    }
    acer_diffs = list(paired_delta_acer.values())
    auc_diffs = list(paired_delta_auc.values())
    return {
        "summary": summary,
        "paired_delta_acer_max_e3_minus_e1": {
            "by_seed": paired_delta_acer,
            "mean": float(np.mean(acer_diffs)),
            "sample_sd_ddof1": float(np.std(acer_diffs, ddof=1)),
        },
        "paired_delta_auc_e3_minus_e1": {
            "by_seed": paired_delta_auc,
            "mean": float(np.mean(auc_diffs)),
            "sample_sd_ddof1": float(np.std(auc_diffs, ddof=1)),
        },
    }


def evaluate_c2o(
    runs_root: Path,
    oulu_root: Path,
    manifest: Path,
    test_df: pd.DataFrame,
    output: Path,
    device: torch.device,
    *,
    batch_size: int = 32,
    workers: int = 2,
) -> dict:
    """Score all 7 frozen CASIA checkpoints zero-shot on OULU-NPU P1 Test (600 videos)."""
    metrics_path = output / "c2o_metrics.json"
    if metrics_path.is_file():
        raise FileExistsError(f"Cross-dataset metrics already saved in {output}")
    output.mkdir(parents=True, exist_ok=True)
    scores_dir = output / "scores"
    scores_dir.mkdir(parents=True, exist_ok=True)

    results: dict[str, dict] = {}
    summary_rows: list[dict] = []
    started_all = time.monotonic()

    with Progress("Cross-Dataset C->O evaluation", len(LOCKED_CASIA_RUNS), "models") as progress:
        for idx, (key, spec) in enumerate(LOCKED_CASIA_RUNS.items(), 1):
            run_dir, config, source_thr, ckpt_sha = verify_casia_run(runs_root, key)
            dataset = PadDataset(
                manifest,
                oulu_root,
                "test",
                config["data"]["image_size"],
                normalization=config["data"].get("normalization", "cdcn_official"),
            )
            loader = DataLoader(dataset, batch_size=batch_size, num_workers=workers)
            model = build_model(config).to(device)
            ckpt = torch.load(run_dir / "best.ckpt", map_location=device, weights_only=False)
            model.load_state_dict(ckpt["model"])

            t0 = time.monotonic()
            frames = score_loader(model, loader, device)
            videos = attach_attack_types(
                aggregate_video_scores(frames, config["evaluation"]["aggregation"]),
                test_df,
            )
            m_src = oulu_metrics(videos, source_thr)
            m_src["acer_pooled"] = (m_src["apcer_pooled"] + m_src["bpcer"]) / 2
            # Diagnostic zero-shot operating point at target EER (threshold-free reference only)
            m_eer = oulu_metrics(videos, None)
            m_eer["acer_pooled"] = (m_eer["apcer_pooled"] + m_eer["bpcer"]) / 2

            score_csv = scores_dir / f"{key}_test_scores.csv"
            videos.to_csv(score_csv, index=False)
            score_sha = file_hash(score_csv)

            results[key] = {
                "run_id": spec["run_id"],
                "model_family": spec["model_family"],
                "seed": spec["seed"],
                "checkpoint_sha256": ckpt_sha,
                "source_validation_threshold": source_thr,
                "test_scores_csv": str(score_csv.relative_to(output)),
                "test_scores_sha256": score_sha,
                "score_seconds": round(time.monotonic() - t0, 3),
                "source_threshold_metrics": m_src,
                "target_eer_diagnostic_metrics": m_eer,
            }
            summary_rows.append(
                {
                    "key": key,
                    "model_family": spec["model_family"],
                    "seed": spec["seed"],
                    "auc": m_src["auc"],
                    "eer": m_src["eer"],
                    "source_threshold": source_thr,
                    "apcer_max": m_src["apcer"],
                    "apcer_pooled": m_src["apcer_pooled"],
                    "bpcer": m_src["bpcer"],
                    "acer_max": m_src["acer"],
                    "acer_pooled": m_src["acer_pooled"],
                    "target_eer_acer_max": m_eer["acer"],
                }
            )
            del model
            progress.update(idx)

    pd.DataFrame(summary_rows).to_csv(output / "c2o_summary.csv", index=False)
    stats_3seed = summarize_3seed(results)
    payload = {
        "protocol": "Cross-Dataset Zero-Shot: CASIA-FASD -> OULU-NPU Protocol 1 Test (600 videos)",
        "test_manifest_sha256": TEST_MANIFEST_SHA256,
        "protocol_note": (
            "Source models were trained on Kaggle CASIA-FASD crops (112x112 resized to 256x256, 3DDFA V2) "
            "and evaluated zero-shot on OULU-NPU P1 Test (YuNet+eyes 8 frames/video resized to 256x256). "
            "Report AUC alongside locked source-threshold APCER/BPCER/ACER and note crop pipeline difference."
        ),
        "total_seconds": round(time.monotonic() - started_all, 3),
        "device": str(device),
        "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
        "torch": torch.__version__,
        "models": results,
        "three_seed_e1_vs_e3": stats_3seed,
    }
    tmp = metrics_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    tmp.replace(metrics_path)
    print(metrics_path.read_text(encoding="utf-8"), flush=True)
    print("CROSSDATASET_C2O_READY", output, flush=True)
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--casia-runs", type=Path, required=True)
    parser.add_argument("--oulu-cache", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    oulu_root = args.work / "oulu-p1"
    manifest_path, test_df = restore_oulu_test_rgb(args.oulu_cache, args.work, oulu_root)
    evaluate_c2o(
        args.casia_runs,
        oulu_root,
        manifest_path,
        test_df,
        args.output,
        torch.device(args.device),
        batch_size=args.batch_size,
        workers=args.workers,
    )
