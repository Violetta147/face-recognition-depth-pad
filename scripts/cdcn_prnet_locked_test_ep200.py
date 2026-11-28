"""Score OULU-NPU P1 Test with the frozen 200-epoch CDCN and Dev threshold."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import time

import cv2
from sklearn.metrics import roc_auc_score
import torch

from audit_cdc_n_p1_scores import rates
from cdcn_prnet_expanded import full_membership, video_assets
from cdcn_prnet_smoke import DEPTH_COMMIT, INDEX_SHA, PILOT_SLOTS, PRNET_COMMIT, WEIGHT_SHA, sha
from cdcn_prnet_train_pilot import score_videos
from deepface_pad.colab_cache import copy_progress
from deepface_pad.models.cdcn_official import OFFICIAL_CDCN_PROVENANCE, OfficialCDCN


RUN_NAME = "attempt-1795853596942624587"
LOCK = {
    "protocol": 1,
    "protocol_sha256": "efb3ada89450c8c1d447fa947c68d164e4e73001e24d06afbb16034f0da73d6d",
    "checkpoint_sha256": "cd909ab81d348daf2b4b972f2f11dc5c0cd4ba7053ff68fb8a2c72d754483903",
    "assets_manifest_sha256": "5fb7ca14a195e4fd6347475574519e4f1c59f79fda5890b9ee833a1586a4357d",
    "dev_report_sha256": "574098fe9e3f31d90fde1931ee656944d333cb0022185b50dd2ed31973be3ff8",
    "threshold_from_dev": 0.0025530895218253136,
    "epoch": 200,
    "seed": 43,
    "batch": 56,
}


def verify_run(run, protocol):
    """Verify that the epoch-200 run directory, report, checkpoint, and protocol match LOCK."""
    report_path = run / "pilot_result.json"
    if sha(report_path) != LOCK["dev_report_sha256"]:
        raise ValueError(f"Unexpected Dev report SHA-256: {report_path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    expected = {key: LOCK[key] for key in ("checkpoint_sha256", "assets_manifest_sha256", "seed", "batch")}
    expected.update(
        mode="full",
        train_videos=1200,
        dev_videos=900,
        dev_frames_per_video=8,
        architecture_source_commit=OFFICIAL_CDCN_PROVENANCE["git_commit"],
    )
    if (
        run.name != RUN_NAME
        or any(report.get(key) != value for key, value in expected.items())
        or [row["epoch"] for row in report["history"]] != list(range(1, LOCK["epoch"] + 1))
        or report["dev"]["threshold_from_dev"] != LOCK["threshold_from_dev"]
    ):
        raise ValueError(f"Result does not match the locked 200-epoch run: {report_path}")
    if sha(protocol) != LOCK["protocol_sha256"]:
        raise ValueError(f"Unexpected OULU-NPU protocol TAR: {protocol}")
    if sha(run / "checkpoint.pt") != LOCK["checkpoint_sha256"]:
        raise ValueError(f"Unexpected checkpoint SHA-256: {run / 'checkpoint.pt'}")
    return {
        **LOCK,
        "training_run": run.name,
        "threshold_rule": "video score > threshold is bona fide",
    }


def load_test_videos(assets, protocol):
    """Validate and group all 600 OULU-NPU Protocol 1 Test videos from restored assets."""
    manifest = json.loads((assets / "smoke_summary.json").read_text(encoding="utf-8"))
    if (
        manifest["failures"]
        or manifest["profile"] != "full"
        or manifest["protocol_sha256"] != LOCK["protocol_sha256"]
        or manifest["slots"] != list(PILOT_SLOTS)
        or manifest["source"] != {"prnet": PRNET_COMMIT, "renderer": DEPTH_COMMIT}
        or manifest["weight_sha256"] != WEIGHT_SHA
        or manifest["weight_index_sha256"] != INDEX_SHA
    ):
        raise ValueError("Use the complete Test assets prepared by the locked MTCNN-PRNet pipeline")
    expected = full_membership(protocol, splits=("Test",))["Test"]
    videos = defaultdict(list)
    for row in manifest["frames"]:
        videos[row["video_id"]].append(row)
    if len(expected) != 600 or videos.keys() != expected.keys():
        raise ValueError("Test manifest must contain all 600 official Protocol 1 videos")
    for video, rows in videos.items():
        rows.sort(key=lambda row: row["slot"])
        video_assets(rows, "Test", video, expected[video])
    return videos


def oulu_max_audit(scores, threshold):
    """Compute OULU-NPU worst-case max(print, replay) APCER, ACER, and video AUC."""
    access = scores["video_id"].str.split("_").str[-1].astype(int)
    live = scores.loc[access.eq(1), "score"]
    print_scores = scores.loc[access.isin((2, 3)), "score"]
    replay_scores = scores.loc[access.isin((4, 5)), "score"]
    if live.empty or print_scores.empty or replay_scores.empty:
        raise ValueError("OULU max audit requires live (1), print (2,3), and replay (4,5) videos")
    bpcer = float(live.le(threshold).mean())
    apcer_print = float(print_scores.gt(threshold).mean())
    apcer_replay = float(replay_scores.gt(threshold).mean())
    apcer_max = max(apcer_print, apcer_replay)
    return {
        "bpcer": bpcer,
        "apcer_print": apcer_print,
        "apcer_replay": apcer_replay,
        "apcer_max": apcer_max,
        "acer_max": (apcer_max + bpcer) / 2,
        "auc": float(roc_auc_score(scores["label"], scores["score"])),
    }


def evaluate(run, assets, protocol, work, output, device):
    """Score locked Test videos using the frozen epoch-200 checkpoint and Dev threshold."""
    if (output / "test_metrics.json").is_file():
        raise FileExistsError(f"Test metrics already saved in {output}")
    binding = verify_run(run, protocol)
    expected_lock = json.loads((output / "test_lock.json").read_text(encoding="utf-8"))
    if binding != expected_lock:
        raise ValueError("The locked run changed between preparation and scoring")
    videos = load_test_videos(assets, protocol)
    checkpoint = copy_progress(run / "checkpoint.pt", work / "checkpoint.pt", "Stage checkpoint")
    if sha(checkpoint) != binding["checkpoint_sha256"]:
        raise ValueError("Runtime checkpoint copy failed verification")

    cv2.setNumThreads(1)
    model = OfficialCDCN(theta=0.7).to(device)
    model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True))
    started = time.monotonic()
    scores = score_videos(model, assets, videos, binding["batch"], device, split="Test")
    threshold = binding["threshold_from_dev"]
    metrics = {
        **binding,
        "split": "Test",
        "videos": len(videos),
        "frames_per_video": len(PILOT_SLOTS),
        "test_assets_manifest_sha256": sha(assets / "smoke_summary.json"),
        "test": rates(scores, threshold),
        "test_oulu_max_audit": oulu_max_audit(scores, threshold),
        "score_seconds": round(time.monotonic() - started, 3),
        "device": str(device),
        "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
        "torch": torch.__version__,
        "opencv": cv2.__version__,
    }
    scores_path = work / "test_scores.csv"
    scores[["video_id", "label", "score"]].to_csv(scores_path, index=False)
    metrics["test_scores_sha256"] = sha(scores_path)
    metrics_path = work / "test_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    copy_progress(scores_path, output / scores_path.name, "Save Test video scores")
    if sha(output / scores_path.name) != metrics["test_scores_sha256"]:
        raise OSError("Saved Test scores failed verification")
    copy_progress(metrics_path, output / metrics_path.name, "Save Test metrics")
    print(metrics_path.read_text(encoding="utf-8"), flush=True)
    print("CDCN_LOCKED_TEST_EP200_READY", output, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "assets", "protocol", "work", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    args = parser.parse_args()
    evaluate(**(vars(args) | {"device": torch.device(args.device)}))
