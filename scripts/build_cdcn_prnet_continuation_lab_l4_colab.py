"""Build the isolated Lab Colab notebook for continuing CDCN on GPU L4."""
from build_oulu_colab import ROOT, build_notebook


CELLS = [
    ("markdown", """# CDCN và PRNet · Lab L4 · Tiếp tục từ epoch 100 trên OULU-NPU P1

Notebook dành riêng cho **DeepFace-PAD-Lab** trên **Colab GPU L4** (hoặc A100).
Đọc **chỉ đọc** dữ liệu/cache/checkpoint epoch 100 từ `MyDrive/face-pad/...` và ghi
toàn bộ log, smoke test, checkpoint và kết quả sang thư mục cô lập `MyDrive/face-pad-lab/...`.

- **Lần chạy đầu tiên:** Chạy tuần tự **Cell 1 → 2 → 3 → 4**. Cell 4 tự động thử tối ưu
  CUDA allocator với `batch=56, FP32`; nếu OOM trên L4 sẽ kiểm tương đương số học rồi
  chuyển sang Phương án 1A (`Activation Checkpointing` bảo toàn `BatchNorm2d`), sau đó
  chạy smoke test ngắn 2 epoch (`100 → 102`) để đo VRAM, thời gian và ước tính CU.
  Khi thấy **`L4_SMOKE_PASS`**, chạy tiếp **Cell 5** để huấn luyện đến tổng `1.300` epoch.
- **Các phiên Colab nối tiếp về sau:** Chạy **Cell 1 → 2 → 3 → 5** (Cell 5 tự đọc chế độ đã
  xác minh trong `latest_verified_mode.json` và khôi phục mốc `resume.pt` mới nhất mỗi 5 epoch)."""),
    ("code", """#@title 1. Kết nối Drive, cấu hình bộ nhớ CUDA và kiểm tra nguồn chỉ đọc
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True,max_split_size_mb:128"
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True,max_split_size_mb:128"

from pathlib import Path
import shutil
import sys
import time
from google.colab import drive

REMOUNT_DRIVE = False  # đổi thành True nếu mount vừa báo Errno 107
drive.mount("/content/drive", force_remount=REMOUNT_DRIVE)

SRC_DATA = Path("/content/drive/MyDrive/face-pad/datasets/OULU-NPU")
SRC_BASE = Path("/content/drive/MyDrive/face-pad/cdcn-prnet-train-pilot-p1")
SRC_INITIAL_RUN = SRC_BASE / "full-runs/1794972293512067663/train-1794973542248985819"

WORK = Path("/content/cdcn-prnet-lab")
LAB_BASE = Path("/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1")
RUN = LAB_BASE / "dev-continuation-logs" / str(time.time_ns())

for name, size in {"Protocols.tar": 417792, "Train_files.tar": 37753662976,
                   "Dev_files.tar": 28151992320}.items():
    source = SRC_DATA / name
    if not source.is_file() or source.stat().st_size != size:
        raise ValueError(f"Kiểm tra đường dẫn và dung lượng nguồn chỉ đọc: {source}")
if not (SRC_INITIAL_RUN / "resume.pt").is_file():
    raise FileNotFoundError(f"Thiếu checkpoint phục hồi epoch 100: {SRC_INITIAL_RUN / 'resume.pt'}")

RUN.mkdir(parents=True, exist_ok=True)
print("Thư mục log Lab (cô lập):", RUN)

import torch
if torch.cuda.is_available():
    props = torch.cuda.get_device_properties(0)
    print(f"GPU: {props.name} ({props.total_memory / 2**30:.2f} GiB) | PyTorch: {torch.__version__}")
else:
    print("GPU: CPU | PyTorch:", torch.__version__)"""),
    ("code", """#@title 2. Nạp code Lab đi kèm
import base64
import hashlib
import io
import tarfile
bundle = base64.b64decode(BUNDLE)
if hashlib.sha256(bundle).hexdigest() != BUNDLE_SHA256:
    raise ValueError("Code đi kèm không khớp SHA-256")
WORK.mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as archive:
    for member in archive:
        dest = (WORK / member.name).resolve()
        if not member.isfile() or not dest.is_relative_to(WORK):
            raise ValueError(f"Invalid bundle member: {member.name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(archive.extractfile(member).read())
(RUN / f"source-{BUNDLE_SHA256[:12]}.tar.gz").write_bytes(bundle)
sys.path.insert(0, str(WORK / "src"))
from deepface_pad.progress import Progress, run_logged

LOCAL_LOGS = WORK / "logs" / RUN.name

def run(label, *args):
    log = LOCAL_LOGS / f"{label}-{time.time_ns()}.log"
    env = {
        **os.environ,
        "PYTHONPATH": str(WORK / "src"),
        "TF_ENABLE_ONEDNN_OPTS": "0",
        "PYTORCH_CUDA_ALLOC_CONF": os.environ.get("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True,max_split_size_mb:128"),
        "PYTORCH_ALLOC_CONF": os.environ.get("PYTORCH_ALLOC_CONF", "expandable_segments:True,max_split_size_mb:128"),
    }
    try:
        run_logged(args, label=label, log=log, env=env)
    finally:
        if log.is_file():
            try:
                shutil.copyfile(log, RUN / log.name)
            except OSError as exc:
                print(f"Chưa chép được log lên Drive: {exc} | Log cục bộ: {log}", flush=True)"""),
    ("code", """#@title 3. Khôi phục 36.000 khung từ cache gốc (chế độ chỉ đọc)
import json
from deepface_pad.colab_cache import SPLIT_ARCHIVES, file_hash

PREPARED_SPLITS = ()
SPLITS = ("Train", "Dev")

def cache_worker_hashes(scripts):
    if (scripts["cdcn_prnet_smoke.py"] == "71818e0945dc8bb715268abfb86f1b7f1a8be3342216f0eea72a4c4e7af921a8"
            and scripts["cdcn_prnet_expanded.py"] in {
                "f0794f5537278642aa3c5c795c42f0321b1feeec6295af151aa06db13b6f8134",
                "6eb2a41eb6aa5b8cbc35b94677b8c940a27f56acea6ffd7a3db2a910a5fa4562",
                "655fcf8ff5679dd0947cb6249ac4e9c8160dd7980fce758628c45a4a018c78c4",
                "3e9c63b08c0e0ca52908f0ac1b8b785e566494f0503df1386cf0e57d7aa635a2",
            }):
        return scripts | {
            "cdcn_prnet_expanded.py": "9611f0b3464a441ea1582eca0ceca61741f2d644fa1230cb892592ca0751652a",
        }
    return scripts

package = WORK / "scripts"
archives = {}
for key in ("train", "val"):
    name, size = SPLIT_ARCHIVES[key]
    path = SRC_DATA / name
    with path.open("rb") as stream:
        archives[name] = {"bytes": size, "prefix_sha256": hashlib.sha256(stream.read(65536)).hexdigest()}
protocol = file_hash(SRC_DATA / "Protocols.tar")
scripts = {name: hashlib.sha256((package / name).read_text(encoding="utf-8").encode()).hexdigest()
           for name in ("cdcn_prnet_smoke.py", "cdcn_prnet_expanded.py")}
config = {"profile": "p1-full-train24-dev8", "protocol": protocol, "archives": archives,
          "scripts": cache_worker_hashes(scripts)}
key = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:20]
SRC_CACHE = SRC_BASE / "full-cache" / key

def count_zips(directory):
    return sum(path.name.endswith(".zip") for path in directory.iterdir()) if directory.is_dir() else 0

expected_counts = {"Train": 1200, "Dev": 900}
cache_counts = {split: count_zips(SRC_CACHE / split) for split in expected_counts}
print("SRC_FULL_CACHE (chỉ đọc):", SRC_CACHE, flush=True)
print("CACHE_ZIPS:", cache_counts, flush=True)
if any(cache_counts[split] != expected_counts[split] for split in SPLITS):
    raise RuntimeError(f"Cache nguồn chưa đủ ở chế độ chỉ đọc: {cache_counts} != {expected_counts}")

(RUN / "cache-config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
assets = WORK / f"assets-{key}"
manifest = assets / "smoke_summary.json"
summary_copy = RUN / "preparation.json"
summary_copy.unlink(missing_ok=True)
run("restore-readonly-full", sys.executable, "-u", package / "cdcn_prnet_l4_preflight.py",
    "readonly-restore", "--data", SRC_DATA, "--cache", SRC_CACHE, "--output", assets,
    "--prnet", WORK / "PRNet", "--renderer", WORK / "PRNet-Depth-Generation", "--splits", *SPLITS)
shutil.copyfile(manifest, summary_copy)
PREPARED_SPLITS = SPLITS
print("RESTORED_ASSETS_LOCAL:", assets)"""),
    ("code", """#@title 4. Kiểm tra Q1 (Allocator / 1A) và chạy smoke test ngắn trên L4
if not torch.cuda.is_available():
    raise RuntimeError("Chọn runtime GPU L4 rồi chạy lại cell 1–4.")
if set(globals().get("PREPARED_SPLITS", ())) != {"Train", "Dev"}:
    raise RuntimeError("Chạy cell 3 trước khi kiểm tra L4.")

CU_PER_HOUR = None  # Điền số CU/giờ hiển thị trên Colab (ví dụ 1.67 hoặc 2.0) nếu muốn tính chính xác
SMOKE_EPOCHS = 2    # Chạy epoch 101–102 + chấm đủ 900 video Dev để đo VRAM & tốc độ
SMOKE_ROOT = LAB_BASE / "l4-smoke"

extra = ["--cu-per-hour", str(CU_PER_HOUR)] if CU_PER_HOUR is not None else []
run("l4-smoke-preflight", sys.executable, "-u", WORK / "scripts/cdcn_prnet_l4_preflight.py",
    "orchestrate", "--initial", SRC_INITIAL_RUN, "--assets", assets,
    "--protocol", SRC_DATA / "Protocols.tar", "--smoke-root", SMOKE_ROOT,
    "--smoke-epochs", str(SMOKE_EPOCHS), "--workers", "4", *extra)"""),
    ("code", """#@title 5. Tiếp tục tới epoch 1300 trong thư mục Lab cô lập
if not torch.cuda.is_available():
    raise RuntimeError("Chọn runtime GPU L4 rồi chạy lại cell 1–3 và 5.")
if set(globals().get("PREPARED_SPLITS", ())) != {"Train", "Dev"}:
    raise RuntimeError("Chạy cell 3 với đủ Train và Dev.")

MODE_FILE = LAB_BASE / "l4-smoke/latest_verified_mode.json"
if not MODE_FILE.is_file():
    raise FileNotFoundError(f"Chưa thấy {MODE_FILE}. Hãy chạy cell 4 trước khi huấn luyện dài.")
verified = json.loads(MODE_FILE.read_text(encoding="utf-8"))
if not isinstance(verified.get("activation_checkpointing"), bool):
    raise ValueError(f"Thiếu trường activation_checkpointing trong {MODE_FILE}")

CONTINUATION = LAB_BASE / "dev-continuation-p1/from100-seed43-to1300-every50"
extra = ["--activation-checkpointing"] if verified["activation_checkpointing"] else []
print("Chế độ tiếp tục đã xác minh:", verified["selected_mode"], "| activation_checkpointing:", verified["activation_checkpointing"])
run("continue-train-dev-lab", sys.executable, "-u", WORK / "scripts/cdcn_prnet_l4_preflight.py",
    "continue-schedule", "--initial", SRC_INITIAL_RUN, "--assets", assets, "--protocol", SRC_DATA / "Protocols.tar",
    "--output", CONTINUATION, "--epochs", 1300, "--dev-every", 50,
    "--checkpoint-every", 5, "--workers", 4, *extra)
selection = json.loads((CONTINUATION / "dev_selection.json").read_text(encoding="utf-8"))
print(json.dumps(selection["best"], indent=2))
print("DEV_SELECTION_FILE", CONTINUATION / "dev_selection.json")"""),
]


if __name__ == "__main__":
    build_notebook(
        CELLS,
        "Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev_Lab_L4.ipynb",
        [
            "__init__", "progress", "losses", "colab_cache", "oulu_npu", "data", "webcam",
            "models/__init__", "models/cdcn_official", "models/cdcn_depth_head",
            "models/depth_head", "models/mobilenet_baseline",
        ],
        {
            f"scripts/{name}.py": ROOT / f"scripts/{name}.py"
            for name in (
                "cdcn_prnet_smoke",
                "cdcn_prnet_train_pilot",
                "cdcn_prnet_expanded",
                "audit_cdc_n_p1_scores",
                "cdcn_prnet_locked_test",
                "cdcn_prnet_dev_schedule",
                "cdcn_prnet_l4_preflight",
            )
        },
        gpu=True,
    )
