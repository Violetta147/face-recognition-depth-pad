"""Build standalone L4/A100 Colab notebook for OULU P1 (3DDFA V2) E1/E3 matched seeds 44 & 45."""
from build_oulu_colab import ROOT, SOURCES, build_notebook
from build_oulu_depth_full_colab import BUNDLE_SETUP


CELLS = [
    ("markdown", """# OULU-NPU Protocol 1 (Nhánh B · 3DDFA V2) · Đối chứng cân bằng Seed 44 & 45

Chọn runtime **L4 GPU (24 GB, hỗ trợ BF16)** hoặc **A100 GPU** *(không dùng T4 vì T4 không hỗ trợ BF16 và sẽ làm lệch cấu hình đối chứng so với seed 43)*.

- Để chạy **song song 2 tab Colab cùng lúc**, mở 2 tab: **Tab 1 giữ `SEED = 44`**, **Tab 2 đổi dòng đầu Cell 1 thành `SEED = 45`**, rồi bấm **Run all** ở cả hai tab.
- Dữ liệu gốc từ `face-pad/oulu-fast-p1/` (`prepared-cache` và `depth-final.zip`) chỉ được **đọc**; toàn bộ checkpoint, Dev lock và Locked Test được ghi cô lập về `/content/drive/MyDrive/face-pad-lab/oulu-fast-p1/cdcn-pair-p1/seed<SEED>-<timestamp>/`.
- Mỗi tab huấn luyện `E1_INIT` (5 ep, batch 16, BF16) → đối chứng cân bằng `E1_CONTINUE` vs `E3_JOINT_BCE` (cùng 3.000 bước, `lr=1e-4, wd=5e-5`) → tự động chấm Locked Test 600 video (`PAIR_SEED_TEST_READY`)."""),
    ("code", """#@title 1. Cấu hình SEED (44 hoặc 45), mount Drive và kiểm tra GPU BF16 (L4 / A100)
SEED = 44  # Đổi thành 45 ở tab Colab thứ hai nếu chạy song song 2 seed
RESUME_PAIR = ""  # Khi chạy lại sau ngắt giữa chừng, dán đường dẫn PAIR từ PAIR_CONFIG_READY

from pathlib import Path
import json
import os
import shutil
import sys
import time
import torch
from google.colab import drive

assert SEED in (44, 45), f"SEED phải là 44 hoặc 45, nhận {SEED}"
REMOUNT_DRIVE = False
drive.mount("/content/drive", force_remount=REMOUNT_DRIVE)
assert torch.cuda.is_available() and torch.cuda.is_bf16_supported(), (
    f"Yêu cầu GPU L4 hoặc A100 có hỗ trợ BF16 (hiện tại: {torch.cuda.get_device_name() if torch.cuda.is_available() else 'CPU'}). Không dùng T4."
)
print("SEED:", SEED, "| GPU:", torch.cuda.get_device_name(), round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1), "GiB")

BASE = Path("/content/drive/MyDrive/face-pad/oulu-fast-p1")
RGB = BASE / "prepared-cache"
DEPTH = BASE / "depth-full/p1-v1"
RESULTS = Path("/content/drive/MyDrive/face-pad-lab/oulu-fast-p1/cdcn-pair-p1")
RESULTS.mkdir(parents=True, exist_ok=True)
WORK = Path("/content/deepface-pad-oulu-depth")
ROOT = WORK / "full-p1-v1"
PAIR = Path(RESUME_PAIR) if RESUME_PAIR else RESULTS / f"seed{SEED}-{time.time_ns()}"
PAIR.mkdir(parents=True, exist_ok=True)
print("Nguồn đọc cố định:", BASE)
print("Thư mục lưu riêng của seed", SEED, ":", PAIR)"""),
    ("code", BUNDLE_SETUP.split("from deepface_pad.oulu_depth_smoke")[0].replace(
        "2. Nạp code và chuẩn bị 32 ảnh có kiểm hash", "2. Giải nén code và khôi phục RGB + pseudo-depth Train/Dev"
    ) + """
from deepface_pad.colab_cache import copy_progress, file_hash, restore_cache
from deepface_pad.oulu_depth_full import restore_rgb
from deepface_pad.oulu_fast import checked_manifest
from deepface_pad.progress import Progress, run_logged
sys.path.insert(0, str(WORK / "scripts"))
from oulu_pair_multiseed_l4 import DEPTH_SHA, e1_seed_config, pair_seed_config, score_locked_seed_pair

MANIFEST = restore_rgb(RGB, WORK, ROOT)
archive = copy_progress(DEPTH / "depth-final.zip", WORK / "depth-final.zip", "Fetch final pseudo-depth snapshot")
with Progress("Verify final depth ZIP"):
    if file_hash(archive) != DEPTH_SHA:
        raise ValueError("Final depth ZIP differs from verified snapshot")
summary = json.loads((DEPTH / "depth_summary.json").read_text(encoding="utf-8"))
identity = summary["identity"]
if (summary["counts"] != {"rows": 16800, "bona_fide": 3360, "attack": 13440}
        or not summary["audit"]["valid"] or identity["data_root"] != str(ROOT)
        or identity["rgb_manifest_sha256"] != file_hash(MANIFEST)):
    raise ValueError("Depth snapshot does not bind current Train/Dev manifest")
restore_cache(ROOT, archive, identity)
if (ROOT / "depth_summary.json").read_bytes() != (DEPTH / "depth_summary.json").read_bytes():
    raise ValueError("Standalone summary differs from frozen ZIP")
for split in ("train", "val"):
    checked_manifest(ROOT / f"p1/{split}.csv", ROOT, split)
print("DATA_READY_FOR_SEED", SEED, summary["counts"], "| source", BUNDLE_SHA256, flush=True)"""),
    ("code", """#@title 3. Huấn luyện giai đoạn khởi tạo E1_INIT (5 epoch, batch 16, BF16)
import yaml

STARTER_RECORD = PAIR / "e1_init_complete.json"
if STARTER_RECORD.is_file():
    STARTER = Path(json.loads(STARTER_RECORD.read_text(encoding="utf-8"))["run"])
    print("Reuse existing E1_INIT:", STARTER, flush=True)
else:
    e1_cfg = e1_seed_config(ROOT, PAIR / "e1-init-runs", SEED, batch_size=16)
    e1_cfg_path = PAIR / f"e1-init-seed{SEED}.yaml"
    e1_cfg_path.write_text(yaml.safe_dump(e1_cfg, sort_keys=False), encoding="utf-8")
    e1_log = PAIR / f"e1-init-seed{SEED}-{time.time_ns()}.log"
    entrypoint = "import sys; from deepface_pad.train import run; print('RUN_DIR=' + str(run(sys.argv[1])))"
    env = {**os.environ, "PYTHONPATH": str(WORK / "src"), "PYTHONUNBUFFERED": "1"}
    run_logged([sys.executable, "-u", "-c", entrypoint, e1_cfg_path], label=f"E1_INIT_s{SEED}", log=e1_log, env=env)
    with e1_log.open(encoding="utf-8") as handle:
        STARTER = Path(next(line.strip().split("=", 1)[1] for line in handle if line.startswith("RUN_DIR=")))
    artifacts = ("config.yaml", "best.ckpt", "threshold.json", "metrics.json", "train_log.csv",
                 "checkpoint_selection.json", "runtime.json", "depth_input_snapshot.json")
    lock = {
        "protocol": 1,
        "seed": SEED,
        "source_bundle_sha256": BUNDLE_SHA256,
        "depth_zip_sha256": DEPTH_SHA,
        "sha256": {name: file_hash(STARTER / name) for name in artifacts},
    }
    (STARTER / "e1_dev_lock.json").write_text(json.dumps(lock, indent=2) + "\\n", encoding="utf-8")
    tmp = STARTER_RECORD.with_suffix(".tmp")
    tmp.write_text(json.dumps({"run": str(STARTER), "seed": SEED}, indent=2), encoding="utf-8")
    tmp.replace(STARTER_RECORD)
print("E1_INIT_READY", STARTER, flush=True)"""),
    ("code", """#@title 4. Cấu hình và chạy cặp đối chứng cân bằng E1_CONTINUE vs E3_JOINT_BCE (3.000 bước)
import pandas as pd
from deepface_pad.oulu_pair import ARTIFACTS, BRANCHES

configs = {
    branch: pair_seed_config(ROOT, STARTER, PAIR / "runs", DEPTH_SHA, branch, SEED)
    for branch in BRANCHES
}
for branch, config in configs.items():
    path = PAIR / f"{branch}.yaml"
    if RESUME_PAIR and path.is_file():
        assert yaml.safe_load(path.read_text(encoding="utf-8")) == config
    else:
        path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
print("PAIR_CONFIG_READY", PAIR, flush=True)

entrypoint = "import sys; from deepface_pad.train import run; print('RUN_DIR=' + str(run(sys.argv[1])))"
env = {**os.environ, "PYTHONPATH": str(WORK / "src"), "PYTHONUNBUFFERED": "1"}
for branch in BRANCHES:
    record = PAIR / f"{branch}-complete.json"
    if record.is_file():
        print("Already complete:", branch, flush=True)
        continue
    config_path = PAIR / f"{branch}.yaml"
    assert yaml.safe_load(config_path.read_text(encoding="utf-8")) == configs[branch]
    log = PAIR / f"{branch}-s{SEED}-{time.time_ns()}.log"
    run_logged([sys.executable, "-u", "-c", entrypoint, config_path], label=f"{branch}_s{SEED}", log=log, env=env)
    with log.open(encoding="utf-8") as handle:
        run_dir = Path(next(line.strip().split("=", 1)[1] for line in handle if line.startswith("RUN_DIR=")))
    history = pd.read_csv(run_dir / "train_log.csv")
    assert history.optimizer_steps.tolist() == [600] * 5
    initial = json.loads((run_dir / "initial_checkpoint.json").read_text(encoding="utf-8"))
    assert initial["sha256"] == file_hash(STARTER / "best.ckpt")
    payload = {
        "run": str(run_dir),
        "seed": SEED,
        "sha256": {name: file_hash(run_dir / name) for name in (*ARTIFACTS, "initial_checkpoint.json", "val_scores.csv")},
    }
    tmp = record.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp.replace(record)"""),
    ("code", """#@title 5. Khóa Dev lock và chấm Locked Test 600 video cho cả E1_CONTINUE & E3_JOINT_BCE
runs = {}
metrics = {}
for branch in BRANCHES:
    runs[branch] = json.loads((PAIR / f"{branch}-complete.json").read_text(encoding="utf-8"))
    run_dir = Path(runs[branch]["run"])
    for name, digest in runs[branch]["sha256"].items():
        assert file_hash(run_dir / name) == digest, name
    metrics[branch] = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))

lock = {
    "protocol": 1,
    "seed": SEED,
    "optimizer_updates_per_branch": 3000,
    "runs": runs,
    "source_bundle_sha256": BUNDLE_SHA256,
    "depth_zip_sha256": DEPTH_SHA,
    "starter_sha256": file_hash(STARTER / "best.ckpt"),
    "dev_metrics": metrics,
}
lock_path = PAIR / "pair_dev_lock.json"
lock_text = json.dumps(lock, indent=2) + "\\n"
if lock_path.is_file():
    assert lock_path.read_text(encoding="utf-8") == lock_text, "Existing pair lock differs"
else:
    lock_path.write_text(lock_text, encoding="utf-8")
print("PAIR_DEV_READY", lock_path, flush=True)

test_results = score_locked_seed_pair(BASE, PAIR, WORK, ROOT, torch.device("cuda"))"""),
]


if __name__ == "__main__":
    build_notebook(
        CELLS,
        "Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb",
        [*SOURCES, "oulu_depth_smoke", "oulu_depth_full", "oulu_e1", "oulu_pair"],
        {"scripts/oulu_pair_multiseed_l4.py": ROOT / "scripts/oulu_pair_multiseed_l4.py"},
        gpu=True,
    )
