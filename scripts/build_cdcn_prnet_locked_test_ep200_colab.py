"""Build the standalone Colab notebook for the frozen OULU-NPU P1 Epoch-200 Test run."""
from build_cdcn_prnet_full_colab import LOAD_CODE
from build_cdcn_prnet_train_colab import include_setup
from build_oulu_colab import ROOT, build_notebook
from cdcn_prnet_locked_test_ep200 import RUN_NAME


TEST_CACHE_KEY = "0b7b46e9586477eb911e"


CELLS = [
    ("markdown", """# CDCN và PRNet · Chấm Test OULU-NPU Protocol 1 (Epoch 200)

Chạy một lượt duy nhất trên runtime **GPU** của Google Colab (T4, L4 hoặc A100), thời gian dự kiến ~5–8 phút:

1. Chọn runtime **GPU**, chạy tuần tự **Cell 1 → Cell 2 → Cell 3 → Cell 4**.
2. Cell 3 xác minh checkpoint **epoch 200** và ngưỡng Dev khóa (`0.002553...`), rồi khôi phục **chỉ đọc** 600 video Test (4.800 khung) từ cache đã tạo sẵn (`0b7b46e9586477eb911e`). Không ghi vào thư mục `face-pad`.
3. Cell 4 chấm đủ 600 video Test và lưu kết quả cô lập sang `/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/locked-test-p1/epoch-0200-attempt-1795853596942624587/`.

Kết quả lưu cả `test` (APCER gộp theo pipeline lịch sử) và `test_oulu_max_audit` (`max(print, replay)` và `AUC`) cùng file `test_scores.csv`."""),
    ("code", f"""#@title 1. Kết nối Drive và định vị checkpoint Epoch 200 (cô lập ghi sang face-pad-lab)
from pathlib import Path
import os
import shutil
import sys
import time
import torch
from google.colab import drive

REMOUNT_DRIVE = False
drive.mount("/content/drive", force_remount=REMOUNT_DRIVE)
DATA = Path("/content/drive/MyDrive/face-pad/datasets/OULU-NPU")
TEST_CACHE = Path("/content/drive/MyDrive/face-pad/cdcn-prnet-train-pilot-p1/test-cache/{TEST_CACHE_KEY}")
TRAIN_RUN = Path(
    "/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/"
    "dev-continuation-p1/from100-seed43-to1300-every50/epoch-0200/{RUN_NAME}"
)
EVAL_DIR = Path(
    "/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/"
    "locked-test-p1/epoch-0200-{RUN_NAME}"
)
RUN = EVAL_DIR / str(time.time_ns())
WORK = Path("/content/cdcn-prnet-locked-test-ep200")
RESULT = RUN / "test"

def require_pending():
    saved = next(EVAL_DIR.glob("*/test/test_metrics.json"), None)
    if saved is not None:
        raise FileExistsError(f"Đã có kết quả Test Epoch 200 tại {{saved}}")

require_pending()
if not TRAIN_RUN.is_dir():
    raise FileNotFoundError(TRAIN_RUN)
if not TEST_CACHE.is_dir():
    raise FileNotFoundError(TEST_CACHE)
RUN.mkdir(parents=True)
print("Checkpoint nguồn (chỉ đọc):", TRAIN_RUN)
print("Test cache (chỉ đọc):", TEST_CACHE)
print("Thư mục kết quả (cô lập):", RUN)
print("Runtime:", torch.cuda.get_device_name() if torch.cuda.is_available() else "CPU")"""),
    ("code", LOAD_CODE.replace(
        "run_logged(args, label=label, log=log,",
        'run_logged(args, label=label, log=log, separate_process_group=(label == "restore-locked-test"),',
    )),
    ("code", "#@title 3. Xác minh khóa Epoch 200 và khôi phục chỉ đọc 600 video Test\n" + include_setup() + """

import json
from deepface_pad.colab_cache import SPLIT_ARCHIVES, copy_progress, file_hash

test_ready = False
require_pending()
package = WORK / "scripts"
sys.path.insert(0, str(package))
from cdcn_prnet_locked_test_ep200 import verify_run

protocol = DATA / "Protocols.tar"
with Progress("Verify frozen Epoch-200 model and Dev threshold"):
    locked = verify_run(TRAIN_RUN, protocol)
RESULT.mkdir(parents=True, exist_ok=True)
(RESULT / "test_lock.json").write_text(json.dumps(locked, indent=2), encoding="utf-8")
print("TEST_LOCKED", locked["epoch"], "| ngưỡng Dev:", locked["threshold_from_dev"], flush=True)

name, expected_bytes = SPLIT_ARCHIVES["test"]
source = DATA / name
if source.stat().st_size != expected_bytes:
    raise ValueError(f"Kiểm tra dung lượng Test TAR: {source}")

zip_count = len(list((TEST_CACHE / "Test").glob("*.zip")))
print("TEST_CACHE (read-only):", TEST_CACHE, "|", zip_count, "/ 600 ZIP", flush=True)
if zip_count != 600:
    raise FileNotFoundError(f"Cần đủ 600 ZIP trong {TEST_CACHE / 'Test'}, hiện thấy {zip_count}")

assets = WORK / f"assets-{TEST_CACHE.name}"
run("restore-locked-test", sys.executable, "-u", package / "cdcn_prnet_expanded.py",
    "--data", DATA, "--output", assets, "--cache", TEST_CACHE, "--prnet", WORK / "PRNet",
    "--renderer", WORK / "PRNet-Depth-Generation", "--full", "--splits", "Test", "--workers", 1, "--restore-only")
manifest = assets / "smoke_summary.json"
copy_progress(manifest, RUN / "preparation.json", "Save Test preparation manifest")
if file_hash(manifest) != file_hash(RUN / "preparation.json"):
    raise OSError("Manifest Test trên Drive không khớp bản runtime")
test_ready = True
print("TEST_DATA_READY 600 videos | 4800 frames", flush=True)"""),
    ("code", """#@title 4. Chấm Test Epoch 200 với checkpoint và ngưỡng đã khóa
if not globals().get("test_ready"):
    raise RuntimeError("Chạy cell 1–3 đến TEST_DATA_READY.")
if not torch.cuda.is_available():
    raise RuntimeError("Chuyển sang runtime GPU rồi chạy lại cell 1–4.")
require_pending()
run("score-locked-test-ep200", sys.executable, "-u", package / "cdcn_prnet_locked_test_ep200.py",
    "--run", TRAIN_RUN, "--assets", assets, "--protocol", protocol,
    "--work", WORK / "scoring" / RUN.name, "--output", RESULT, "--device", "cuda")"""),
]


if __name__ == "__main__":
    build_notebook(
        CELLS,
        "Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb",
        [
            "__init__", "progress", "losses", "colab_cache", "oulu_npu", "data", "webcam",
            "models/__init__", "models/cdcn_official", "models/cdcn_depth_head",
            "models/depth_head", "models/mobilenet_baseline",
        ],
        {
            f"scripts/{name}.py": ROOT / f"scripts/{name}.py"
            for name in (
                "cdcn_prnet_smoke", "cdcn_prnet_train_pilot", "cdcn_prnet_expanded",
                "audit_cdc_n_p1_scores", "cdcn_prnet_locked_test", "cdcn_prnet_locked_test_ep200",
            )
        },
    )
