# DeepFace-PAD

Nghiên cứu thực nghiệm phát hiện tấn công giả mạo khuôn mặt (**Face Presentation Attack Detection — Face PAD**) trên ảnh và video RGB, đánh giá liệu việc gắn thêm một đầu phân loại CNN nhẹ (`DepthHead`, **+1.265 tham số** / **+0,0563%**) lên bản đồ giả độ sâu `32×32` của mạng **CDCN** ($\theta = 0{,}7$) có giúp giảm tỷ lệ lỗi phân loại (**ACER**) so với cách chấm điểm bằng trung bình bản đồ độ sâu (mean-depth / PRNet-ratio) mà không làm tăng đáng kể chi phí suy luận hay không.

> [!NOTE]
> Trọng tâm của dự án là **chống giả mạo khuôn mặt (Face PAD)**; xác thực danh tính hoặc điểm danh nằm ngoài phạm vi triển khai của nghiên cứu.

---

## 1. Tổng hợp Kết quả Thực nghiệm Đã Khóa

Các kết quả dưới đây được đối chiếu trực tiếp với kho số liệu chuẩn hóa [SOURCE_OF_TRUTH.md](docs/research/SOURCE_OF_TRUTH.md) và [SOURCE_OF_TRUTH.json](docs/research/SOURCE_OF_TRUTH.json). Ba nhánh thực nghiệm khác nhau về bộ dữ liệu, bộ phát hiện/cắt mặt, cách tính điểm và quy tắc ngưỡng nên được trình bày tách biệt, không gộp chung thành một bảng xếp hạng.

### Nhánh A — CASIA-FASD / 3DDFA V2 (360 video Test, `APCER_pooled`, `score >= threshold`)
- **Seed 42 (Round 5):** `E0` MobileNetV3-Small `ACER = 5,56%` (`AUC = 0,9980`); `E1` CDCN mean-depth `2,78%`; `E2` Frozen DepthHead `2,78%` (giữ nguyên cả 360 quyết định phân loại nhưng đảo thứ tự điểm trên `863 / 64.620` cặp video); `E3` Joint BCE `5,00%`; `E3b` Staged BCE `5,00%`; `E4` Staged Focal `4,44%` (`AUC = 0,9966`).
- **Đa seed 43–45 (Round 6) & Bootstrap 20.000 lượt theo 30 chủ thể:** `E1` `4,32 ± 2,16%` so với `E3` `3,70 ± 0,64%` (`Δ = E3 − E1 = −0,62 ± 2,69` điểm %, `E3` thắng `2/3` seed và đảo dấu ở seed 44; tồn tại khác biệt ngân sách `30` vs `30+16` epoch và `weight_decay` `5e-5` vs `1e-4`).

### Nhánh B — OULU-NPU Protocol 1 / 3DDFA V2 (600 video Test, `APCER_max`, `score >= threshold`)
- **Đối chứng cân bằng 3 seed `43–45` (cùng khởi tạo `E1_INIT`, `3.000` bước cập nhật, `lr=1e-4`, `wd=5e-5`; seed 43 & 45 trên A100 BF16, seed 44 trên L4 BF16):**
  - `MobileNetV3-Small` (seed 43): `ACER_max = 16,25%` (`AUC = 0,9790`).
  - `E1_CONTINUE`: **`13,06 ± 1,48%`** (`13,33%`, `11,46%`, `14,38%`), `AUC = 0,9606 ± 0,0063`.
  - `E3_JOINT_BCE`: **`10,42 ± 3,69%`** (`7,08%`, `14,38%`, `9,79%`), `AUC = 0,9754 ± 0,0124`.
  - Chênh lệch ghép cặp `Δ ACER_max (E3 − E1) = −2,64 ± 4,88` điểm % (`E3` thắng `2/3` seed; `AUC` tăng trên cả `3/3` seed; đảo dấu ở seed 44 do ngưỡng khóa Dev làm tăng `BPCER` dù `APCER_max` và `AUC` đều cải thiện). Khả năng chạy lặp lại được đóng gói trong [Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb](notebooks/Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb).

### Nhánh C — OULU-NPU Protocol 1 / PRNet + MTCNN (600 video Test, `APCER_pooled`, `score > threshold`)
- **Tái lập sát mã nguồn công khai CDCN (CVPR 2020, `sum(predicted_depth) / sum(PRNet_map)`, `seed 43`, FP32):**
  - **Epoch 100:** `Dev ACER_pooled = 1,04%` → `Locked Test ACER_pooled = 6,67%` (`APCER 3,33%`, `BPCER 10,00%`, `ACER_max 7,29%`, `AUC = 0,9853`).
  - **Epoch 200 (Best Dev → Locked Test):** `Dev ACER_pooled = 0,56%` → **`Locked Test ACER_pooled = 2,71%`** (`APCER_pooled 0,42%` [`2/480`], `BPCER 5,00%` [`6/120`], **`ACER_max = 2,92%`**, **`AUC = 0,9991`**).

### Đánh giá Chéo Bộ Dữ liệu Không Tinh Chỉnh (`CASIA-FASD → OULU-NPU P1 Test`, 600 video)
- Chấm zero-shot các mô hình huấn luyện trên CASIA Kaggle (`112×112 → 256×256`) sang OULU-NPU P1 Test (`YuNet + eyes`, `8` khung/video):
  - **`E1` (seeds 43–45):** `AUC = 0,6787 ± 0,0246`, `EER = 36,53 ± 0,78%`, tại ngưỡng nguồn khóa `ACER_max = 42,92 ± 6,62%`.
  - **`E3` (seeds 43–45):** `AUC = 0,6730 ± 0,0058`, `EER = 37,26 ± 0,51%`, tại ngưỡng nguồn khóa `ACER_max = 45,28 ± 3,44%`.
  - **`E4` (seed 42):** `AUC = 0,6645`, `EER = 35,83%`, `ACER_max = 50,00%`.
- Kết quả phản ánh rõ dịch chuyển miền, lệch ngưỡng nguồn và khác biệt quy trình cắt ảnh; trong điều kiện zero-shot này, `E3` không vượt `E1`.

### Chi phí Suy luận trên GPU (NVIDIA A100-40GB, `FP32`, `batch=1`, `3.600` lượt đo)
- `E1`: `2.245.016` tham số, CUDA p50 **`5,9167 ms`** (`p95 = 5,9412 ms`).
- `E3`: `2.246.281` tham số (`+1.265` / `+0,0563%`), CUDA p50 **`5,9638 ms`** (**`+0,0471 ms` / `+0,7961%`**).

---

## 2. Cấu trúc Repository

```text
DeepFace-PAD/
├── AGENTS.md                        # Quy tắc làm việc, kiểm thử và nghiệm thu
├── README.md                        # Tài liệu tổng quan và hướng dẫn sử dụng
├── pyproject.toml                   # Khai báo package deepface_pad và cấu hình pytest
├── requirements.txt                 # Danh sách thư viện chuẩn (dùng pip install -r requirements.txt)
├── src/deepface_pad/                # Mã nguồn mô hình (CDCN, DepthHead), dataset, train, eval
├── configs/                         # Tệp cấu hình YAML/JSON cho các thực nghiệm
├── scripts/                         # Script chuẩn bị dữ liệu, đánh giá khóa, kiểm toán và dựng hình
├── notebooks/                       # Notebook thực nghiệm chạy trên Google Colab GPU
├── tests/                           # Bộ kiểm thử tự động pytest (pipeline, notebook AST, SSOT)
├── docs/
│   ├── research/
│   │   ├── SOURCE_OF_TRUTH.md       # Nguồn sự thật duy nhất (tường minh)
│   │   ├── SOURCE_OF_TRUTH.json     # Nguồn sự thật máy đọc (đối chiếu bởi pytest)
│   │   ├── EXPERIMENT_REGISTRY.csv  # Danh mục run thực nghiệm
│   │   └── REVIEW_RESPONSE_MATRIX.md
│   ├── SETUP.md                     # Chi tiết cài đặt và tái kiểm tra kết quả khóa
│   └── DATA_ASSETS.md               # Mô tả dataset, manifest và mã băm SHA-256
├── evidence/ & artifacts/           # Checkpoint chuẩn, raw scores CSV/JSON và mã băm kiểm chứng
├── reports/ & outputs/              # Báo cáo kiểm toán, JSON/CSV kết quả khóa và hồ sơ bảo vệ
└── references/ & diagrams/          # Bài báo tham khảo và sơ đồ kiến trúc
```

---

## 3. Cài đặt và Tái lập Kiểm thử

Quá trình huấn luyện thực nghiệm được thực hiện trên Google Colab GPU (`A100` / `L4` / `T4`); môi trường cục bộ dùng để kiểm thử tự động, kiểm toán điểm số đã khóa và xác minh tính nhất quán của tài liệu.

### Cài đặt môi trường (Windows PowerShell / Linux Bash)

```powershell
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
```

### Kiểm thử tự động và đối chiếu SSOT

```powershell
$env:PYTHONPATH = "src"
python -m pytest -q
python -m pytest tests/test_source_of_truth.py
```

Các notebook chạy lại trên Colab nằm trong [notebooks/](notebooks/), hướng dẫn chi tiết thiết lập từng bước xem tại [docs/SETUP.md](docs/SETUP.md) và danh mục tài sản dữ liệu xem tại [docs/DATA_ASSETS.md](docs/DATA_ASSETS.md).

---

## 4. Chính sách Dữ liệu & Truy cập

- **CASIA-FASD** và **OULU-NPU (Protocol 1)** được sử dụng tuân thủ thỏa thuận bản quyền dữ liệu học thuật của các nhóm tác giả gốc.
- Kho mã nguồn **không** phân phối video/ảnh gốc của bộ dữ liệu có điều khoản hạn chế, dữ liệu cá nhân riêng tư hoặc trọng số mô hình dung lượng lớn; thông tin xác minh được cung cấp qua manifest và mã băm SHA-256 trong [docs/DATA_ASSETS.md](docs/DATA_ASSETS.md).

---

## 5. Nhóm Thực hiện & Tài liệu Tham khảo Chính

- **Nhóm thực hiện:** Nhóm 01 Deep-PAD — Khoa Công nghệ Thông tin, Trường Đại học Bách khoa – Đại học Đà Nẵng (DUT).
- **Tài liệu tham khảo cốt lõi:**
  - Z. Yu et al., *"Searching Central Difference Convolutional Networks for Face Anti-Spoofing"*, CVPR 2020.
  - Z. Boulkenafet et al., *"OULU-NPU: A Mobile Face Presentation Attack Database with Real-World Variations"*, IEEE FG 2017.
  - Y. Feng et al., *"Joint 3D Face Reconstruction and Dense Alignment with Position Map Regression Network"*, ECCV 2018.
  - Tài liệu đối chiếu mở rộng: UCDCN (2024) và CASO-PAD (2026).
