"""Build standalone Colab notebook for Zero-Shot Cross-Dataset CASIA -> OULU-NPU P1."""
from build_oulu_colab import ROOT, SOURCES, build_notebook


CELLS = [
    ("markdown", """# Cross-Dataset Zero-Shot · CASIA-FASD → OULU-NPU Protocol 1 Test

Chạy trên runtime **GPU (T4, L4 hoặc A100)** (~3–5 phút, **0 phút train**). Có thể chạy song song ở tab khác cùng lúc với notebook multi-seed L4 vì mọi tệp nguồn trong `face-pad/` chỉ được **đọc** và toàn bộ kết quả được ghi cô lập về `/content/drive/MyDrive/face-pad-lab/cross-dataset-c2o/`.

- Đọc 7 checkpoint CASIA đã khóa (`E1` & `E3` 3 seed `43, 44, 45` + `E4` `seed 42`).
- Chấm zero-shot trên đủ **600 video Test OULU-NPU Protocol 1** (4.800 khung) từ `rgb-p1-test-0a9c316e4899e0d87b7c.zip`.
- Lưu `c2o_metrics.json`, `c2o_summary.csv` và điểm từng video kèm chú thích minh bạch khác biệt crop giữa CASIA Kaggle và OULU YuNet+eyes."""),
    ("code", """#@title 1. Kết nối Drive và cấu hình thư mục cô lập (chạy được trên T4 / L4 / A100)
from pathlib import Path
import json
import os
import shutil
import sys
import time
import torch
from google.colab import drive

REMOUNT_DRIVE = False
drive.mount("/content/drive", force_remount=REMOUNT_DRIVE)
assert torch.cuda.is_available(), "Chọn runtime GPU (T4 / L4 / A100) rồi chạy lại"

CASIA_RUNS = Path("/content/drive/MyDrive/face-pad/runs")
OULU_CACHE = Path("/content/drive/MyDrive/face-pad/oulu-fast-p1/prepared-cache")
OUT_ROOT = Path("/content/drive/MyDrive/face-pad-lab/cross-dataset-c2o")
RUN_OUT = OUT_ROOT / f"c2o-{time.time_ns()}"
WORK = Path("/content/deepface-pad-c2o")

assert CASIA_RUNS.is_dir(), f"Thiếu thư mục run CASIA: {CASIA_RUNS}"
assert OULU_CACHE.is_dir(), f"Thiếu cache OULU Test RGB: {OULU_CACHE}"
RUN_OUT.mkdir(parents=True, exist_ok=True)
print("GPU:", torch.cuda.get_device_name())
print("Nguồn CASIA (chỉ đọc):", CASIA_RUNS)
print("Cache OULU (chỉ đọc):", OULU_CACHE)
print("Đầu ra (cô lập):", RUN_OUT)"""),
    ("code", """#@title 2. Giải nén code đóng gói và kiểm tra SHA-256
import base64
import hashlib
import io
import tarfile

bundle = base64.b64decode(BUNDLE)
assert hashlib.sha256(bundle).hexdigest() == BUNDLE_SHA256
WORK.mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as archive:
    for member in archive:
        destination = (WORK / member.name).resolve()
        assert member.isfile() and destination.is_relative_to(WORK)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(archive.extractfile(member).read())

sys.path.insert(0, str(WORK / "src"))
from deepface_pad.progress import run_logged
print("BUNDLE_READY", BUNDLE_SHA256, flush=True)"""),
    ("code", """#@title 3. Chạy đánh giá Cross-Dataset C→O và lưu kết quả lên Drive
ENV = {**os.environ, "PYTHONPATH": str(WORK / "src"), "PYTHONUNBUFFERED": "1"}
LOG = WORK / f"c2o-{time.time_ns()}.log"
try:
    run_logged(
        [
            sys.executable, "-u", str(WORK / "scripts/crossdataset_c2o_eval.py"),
            "--casia-runs", str(CASIA_RUNS),
            "--oulu-cache", str(OULU_CACHE),
            "--work", str(WORK),
            "--output", str(RUN_OUT),
            "--device", "cuda",
            "--batch-size", "32",
            "--workers", "2",
        ],
        label="crossdataset-c2o",
        log=LOG,
        env=ENV,
    )
finally:
    if LOG.is_file():
        shutil.copyfile(LOG, RUN_OUT / LOG.name)"""),
]


if __name__ == "__main__":
    build_notebook(
        CELLS,
        "Face_PAD_CrossDataset_CASIA_to_OULU_P1_Eval.ipynb",
        SOURCES,
        {"scripts/crossdataset_c2o_eval.py": ROOT / "scripts/crossdataset_c2o_eval.py"},
        gpu=True,
    )
