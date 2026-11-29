# DeepFace-PAD: Đánh giá Nhánh Phân loại trên Bản đồ Độ sâu của CDCN cho Bài toán Chống Giả mạo Khuôn mặt

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-EE4C2C.svg?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Params](https://img.shields.io/badge/Params-2.246M_(%2B1%2C265)-1F4E79.svg)](#2-cấu-trúc-nhánh-phân-loại-depthhead)
[![OULU PRNet](https://img.shields.io/badge/OULU_P1_PRNet-ACER_2.71%25-brightgreen.svg)](#nhánh-c--oulu-npu-p1-với-prnet--mtcnn-epoch-100--200)
[![OULU 3DDFA](https://img.shields.io/badge/OULU_P1_3DDFA-ACER__max_10.42%25-059669.svg)](#nhánh-b--oulu-npu-p1-với-3ddfa-v2--yunet-3-seed--bootstrap)
[![A100 Latency](https://img.shields.io/badge/A100_Overhead-%2B0.047ms_(%2B0.80%25)-blue.svg)](#chi-phí-suy-luận-trên-gpu-nvidia-a100)
[![DUT IT](https://img.shields.io/badge/DUT_IT-Nhóm_01_Deep--PAD-0a66c2.svg)](#6-nhóm-thực-hiện--trích-dẫn)

</div>

> **Đề tài:** *Đánh giá nhánh phân loại trên bản đồ độ sâu của CDCN cho bài toán chống giả mạo khuôn mặt*  
> **Nhóm thực hiện:** **Nhóm 01 Deep-PAD** — Trịnh Minh Đạt (`102230180`), Nguyễn Hữu Minh Quân (`102230208`), Lớp `23.14`  
> **Giảng viên hướng dẫn:** TS. Huỳnh Hữu Hưng  
> **Đơn vị:** Khoa Công nghệ Thông tin – Trường Đại học Bách khoa, Đại học Đà Nẵng (DUT)  
> **Mã nguồn:** [github.com/Violetta147/face-recognition-depth-pad](https://github.com/Violetta147/face-recognition-depth-pad)

---

## 📌 Tổng quan

**DeepFace-PAD** thực hiện nghiên cứu đối chứng có kiểm soát tác động của việc thay thế phép lấy trung bình cộng không gian (`Mean-Depth`) trên bản đồ giả độ sâu $32 \times 32$ của mạng **CDCN** ($\theta = 0{,}7$, CVPR 2020) bằng một đầu phân loại tích chập nhẹ **DepthHead** (**+1.265 tham số / +0,06%**), trên **CASIA-FASD**, **OULU-NPU Protocol 1** (cả hai nhánh `3DDFA V2 + YuNet` và `PRNet + MTCNN`), **kiểm định Bootstrap 20.000 lần** và **đánh giá chéo 2 chiều** (`CASIA-FASD ↔ OULU-NPU P1`).

### Điểm nhấn chính: Suy luận thuần RGB với chi phí bổ sung gần như bằng 0
Khác với các mở rộng thay đổi toàn bộ mạng xương sống đòi hỏi chi phí tính toán lớn, `DepthHead` chỉ tác động lên bản đồ đầu ra $32 \times 32$ và **không yêu cầu nhãn 3D hay cảm biến độ sâu khi kiểm thử** (ở thiết lập chuẩn dùng ảnh RGB $256 \times 256$):
* **Quy mô tham số tăng thêm:** đúng **1.265 tham số (+0,056%)** — từ `2.245.016` lên `2.246.281` tham số (`+8,9 KB` checkpoint FP32).
* **Chi phí độ trễ trên NVIDIA A100-SXM4-40GB (`FP32`, `batch = 1`):** trung vị CUDA tăng **+0,047 ms (+0,80%)**, từ `5,917 ms` lên `5,964 ms` (đo riêng pha `forward` trên tensor $256 \times 256$ đã nạp GPU, tách khỏi bộ phát hiện mặt).
* **Lợi thế rõ rệt khi tập kiểm định đủ lớn (OULU-NPU P1, 900 video Dev):** trên đối chứng cân bằng 3 seed (3.000 bước, `wd = 5e-5`), huấn luyện đồng thời `CDCN + DepthHead (Joint)` giảm `ACER_max` từ **13,06 ± 1,48%** xuống **10,42 ± 3,69%** và tăng `ROC AUC` ở cả **3/3 seed** (**0,9606 → 0,9754**).
* **Tái lập sát chuẩn CDCN (CVPR 2020) với PRNet + MTCNN:** đạt **Test ACER_pooled = 2,71%** (`APCER = 0,42%`, `BPCER = 5,00%`, `ACER_max = 2,92%`, `AUC = 0,9991`) tại mốc Dev tốt nhất (Epoch 200).
* **Đánh giá chéo 2 chiều minh bạch:** cả hai chiều `CASIA → OULU` và `OULU → CASIA` đều cho thấy chỉnh ngưỡng trên tập kiểm định đích giảm `ACER`, nhưng `AUC` bất biến quanh **0,673–0,699** (`ΔAUC O→C = +0,0006`) — nhánh đầu ra nhẹ không giải quyết được dịch chuyển phân phối chéo miền.

---

## 📑 Mục lục
- [📌 Tổng quan](#-tổng-quan)
- [🔬 Phương pháp & Kiến trúc](#-phương-pháp--kiến-trúc)
  - [1. Quy trình Đánh giá Đa nhánh](#1-quy-trình-đánh-giá-đa-nhánh)
  - [2. Cấu trúc Nhánh Phân loại DepthHead](#2-cấu-trúc-nhánh-phân-loại-depthhead)
  - [3. Hàm Mất mát & Quy tắc Chấm điểm](#3-hàm-mất-mát--quy-tắc-chấm-điểm)
- [📊 Kết quả Thực nghiệm & Đối chiếu](#-kết-quả-thực-nghiệm--đối-chiếu)
  - [Nhánh B — OULU-NPU P1 với 3DDFA V2 + YuNet (3 Seed & Bootstrap)](#nhánh-b--oulu-npu-p1-với-3ddfa-v2--yunet-3-seed--bootstrap)
  - [Nhánh C — OULU-NPU P1 với PRNet + MTCNN (Epoch 100 → 200)](#nhánh-c--oulu-npu-p1-với-prnet--mtcnn-epoch-100--200)
  - [Nhánh A — CASIA-FASD (Seed 42, Đa seed 43–45 & Bootstrap 20.000 lần)](#nhánh-a--casia-fasd-seed-42-đa-seed-4345--bootstrap-20000-lần)
  - [Đánh giá Chéo 2 Chiều (`CASIA-FASD ↔ OULU-NPU P1`)](#đánh-giá-chéo-2-chiều-casia-fasd--oulu-npu-p1)
  - [Chi phí Suy luận trên GPU NVIDIA A100](#chi-phí-suy-luận-trên-gpu-nvidia-a100)
  - [Đối chiếu với Các Công trình Liên quan](#đối-chiếu-với-các-công-trình-liên-quan)
- [📁 Cấu trúc Dự án](#-cấu-trúc-dự-án)
- [🛠️ Cài đặt & Kiểm thử](#️-cài-đặt--kiểm-thử)
- [🚀 Tái lập Kết quả](#-tái-lập-kết-quả)
- [📦 Chính sách Dữ liệu](#-chính-sách-dữ-liệu)
- [📖 Nhóm Thực hiện & Trích dẫn](#-nhóm-thực-hiện--trích-dẫn)
- [📄 Giấy phép](#-giấy-phép)

---

## 🔬 Phương pháp & Kiến trúc

### 1. Quy trình Đánh giá Đa nhánh

<p align="center">
  <img src="assets/figures/pipeline_cdcn_depthhead.png" alt="Quy trình đánh giá CDCN và nhánh phân loại DepthHead" width="90%">
</p>

Trong pha huấn luyện, ảnh khuôn mặt thật (`Live`) dùng nhãn giả độ sâu chuẩn hóa $32 \times 32$ sinh từ `3DDFA V2 ONNX` (hoặc `PRNet` ở Nhánh C), còn mẫu tấn công (`Spoof`) dùng bản đồ hằng `0` làm mục tiêu học chữ (không dùng cảm biến vật lý). Khi kiểm thử trên Nhánh A/B, mô hình chỉ nhận khung hình RGB $256 \times 256$:

```mermaid
flowchart LR
    A["Khung hình RGB (256x256)"] --> B["Mạng khung CDCN (theta = 0,7)"]
    B --> C["Bản đồ độ sâu dự đoán D_hat (32x32x1)"]
    C -->|E1: Mean-Depth| D["Trung bình không gian Mean(D_hat)"]
    C -->|E2–E4: DepthHead +1.265 params| E["Conv(1->8)->Conv(8->16)->GAP->Linear(16->1)->Sigmoid"]
    D --> F["Điểm video = TB 20 khung (hoặc 8 khung OULU B)"]
    E --> F
    F --> G["So ngưỡng khóa từ Dev -> Live / Attack"]
```

### 2. Cấu trúc Nhánh Phân loại `DepthHead`

Để cô lập tác động thuần túy của đầu tổng hợp không gian trên bản đồ $32 \times 32 \times 1$, `DepthHead` được giữ tối giản gồm 2 tầng tích chập $3 \times 3$, `Global AvgPool` và một tầng tuyến tính:

```text
Input D_hat [B, 1, 32, 32]
  -> Conv2d(1 -> 8, kernel=3, padding=1) + ReLU
  -> Conv2d(8 -> 16, kernel=3, padding=1) + ReLU
  -> AdaptiveAvgPool2d(1x1)
  -> Flatten -> Linear(16 -> 1) -> Sigmoid -> p in (0, 1)
Total added parameters: 1,265 (+0.056% over 2,245,016 CDCN backbone params)
```

### 3. Hàm Mất mát & Quy tắc Chấm điểm

Nhánh giám sát bản đồ độ sâu kết hợp sai số bình phương trung bình điểm ảnh và sai phân đối chiếu cục bộ (`Contrastive Depth Loss`, [Yu et al., CVPR 2020]):

$$
\mathcal{L}_{\text{depth}} = \mathcal{L}_{\text{MSE}}(\hat{D}, D) + \mathcal{L}_{\text{CDL}}(\hat{D}, D)
$$

Với các biến thể có đầu phân loại (`E2` đóng băng khung + BN; `E3` huấn luyện đồng thời `Joint BCE`; `E3b` phân giai đoạn `Staged BCE`; `E4` `Staged Focal` $\gamma = 2$), hàm mất mát toàn phần bổ sung $\mathcal{L}_{\text{cls}}$ trực tiếp trên đầu ra của `DepthHead`. Mọi ngưỡng quyết định được **khóa trên tập kiểm định (`Dev`) trước khi đánh giá `Test`**.

---

## 📊 Kết quả Thực nghiệm & Đối chiếu

> Toàn bộ số liệu và mã băm SHA-256 kiểm chứng được khóa nhất quán tại [docs/research/SOURCE_OF_TRUTH.md](docs/research/SOURCE_OF_TRUTH.md) và [docs/research/SOURCE_OF_TRUTH.json](docs/research/SOURCE_OF_TRUTH.json). Kết quả từng nhánh giao thức được tách riêng để bảo đảm đối chứng công bằng.

### Nhánh B — OULU-NPU P1 với `3DDFA V2 + YuNet` (3 Seed & Bootstrap)

Thiết lập cân bằng hoàn toàn ngân sách huấn luyện: **3.000 bước cập nhật**, `lr = 1e-4`, `weight_decay = 5e-5`, 8 khung hình/video, kiểm tra trên **600 video Test** (20 chủ thể Session 3) với ngưỡng khóa trên **900 video Dev** (15 chủ thể):

| Mô hình | Seed | `APCER_max` (%) | `BPCER` (%) | `ACER_max` (%) ↓ | `ROC AUC` ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| MobileNetV3-Small (RGB baseline) | 43 | 0,83 | 31,67 | 16,25 | 0,9790 |
| CDCN Mean-Depth (`E1`) | 43 / 44 / 45 | 2,50 / 7,08 / 3,75 | 24,17 / 15,83 / 25,00 | 13,33 / 11,46 / 14,38 | 0,9651 / 0,9534 / 0,9632 |
| CDCN Mean-Depth (`E1`, TB ± SD) | 43–45 | 4,44 ± 2,37 | 21,67 ± 5,07 | 13,06 ± 1,48 | 0,9606 ± 0,0063 |
| CDCN + DepthHead (`E3 Joint`) | 43 / 44 / 45 | 3,33 / 2,08 / 5,42 | 10,83 / 26,67 / 14,17 | **7,08** / 14,38 / **9,79** | **0,9852** / **0,9614** / **0,9796** |
| **CDCN + DepthHead (`E3 Joint`, TB ± SD)** | **43–45** | **3,61 ± 1,68** | **17,22 ± 8,35** | **10,42 ± 3,69** | **0,9754 ± 0,0124** |

<p align="center">
  <img src="assets/figures/oulu_3ddfa_3seed.png" alt="Đối chứng 3 seed trên OULU-NPU Protocol 1 (Nhánh B)" width="88%">
</p>

* **Kiểm định Bootstrap 20.000 lần theo 20 chủ thể Test (cố định checkpoint & ngưỡng khóa):**
  * **Seed 43 (`A100`):** $\Delta\text{ACER}_{\max} = -6{,}25$ điểm %, KTC 95% $[-9{,}79;\; -2{,}92]$ ($P(E_3 < E_1) = 99{,}99\%$).
  * **Seed 44 (`L4`):** $\Delta\text{ACER}_{\max} = +2{,}92$ điểm %, KTC 95% $[-1{,}67;\; +7{,}08]$ — **cắt qua 0**, suy giảm không có ý nghĩa thống kê ($P(E_3 < E_1) = 10{,}77\%$).
  * **Seed 45 (`A100`):** $\Delta\text{ACER}_{\max} = -4{,}58$ điểm %, KTC 95% $[-10{,}21;\; +0{,}21]$ ($P = 96{,}43\%$); trên chỉ số gộp $\Delta\text{ACER}_{\text{gộp}} = -5{,}52$ điểm %, KTC 95% $[-10{,}83;\; -1{,}04]$ ($P = 99{,}27\%$).

---

### Nhánh C — OULU-NPU P1 với `PRNet + MTCNN` (Epoch 100 → 200)

Nhánh C tái lập quy trình gốc của CDCN (CVPR 2020) sử dụng `MTCNN`, nhãn bản đồ `PRNet` và công thức tỷ lệ $\text{sum}(\hat{D}) / \text{sum}(D_{\text{PRNet}})$ với ngưỡng `Dev near-EER` (seed 43, `FP32`, batch 56):

| Mốc huấn luyện (Seed 43) | `Dev ACER_p` (%) | `Test APCER_p` (%) | `Test BPCER` (%) | `Test ACER_p` (%) ↓ | `Test ACER_max` (%) | `Test AUC` ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Epoch 100 (Khóa Test) | 1,04 | 3,33 (16/480) | 10,00 (12/120) | 6,67 | 7,29 | 0,9853 |
| Epoch 150 (Chỉ kiểm tra Dev) | 0,83 | — | — | — | — | Dev 0,9998 |
| **Epoch 200 (Best Dev → Locked Test)** | **0,56** | **0,42** (2/480) | **5,00** (6/120) | **2,71** | **2,92** | **0,9991** |

<p align="center">
  <img src="assets/figures/oulu_prnet_progress.png" alt="Tiến triển mô hình PRNet + MTCNN từ Epoch 100 lên Epoch 200" width="82%">
</p>

> **Kiểm toán công thức điểm PRNet Epoch 200 (khảo sát bổ sung):** Thay tỷ số `Sum/Sum` bằng `Mean-depth` thuần RGB đạt tương quan hạng gần như đồng nhất (**Spearman = 0,9989**, mẫu số hiệu dụng `Mean(P) = 96,97 ± 4,76`, chỉ `0,038%` cặp Live–Attack đảo thứ tự). Khi giữ nguyên tiêu chí chọn ngưỡng `near-EER (>)`, `Mean-depth` đạt `Test ACER_p = 5,10%`; chỉ khi đổi đồng thời sang `Dev min-ACER (≥)` hậu kỳ mới đạt `2,40%`, vì vậy **mốc khóa chính của nhánh vẫn giữ nguyên `2,71%`**.

---

### Nhánh A — CASIA-FASD (Seed 42, Đa seed 43–45 & Bootstrap 20.000 lần)

Tách hoàn toàn không rò rỉ chủ thể: **Train 192 video (16 chủ thể)** / **Val 48 video (4 chủ thể)** / **Test 360 video (30 chủ thể)**, 20 khung/video, cắt ảnh `112×112 → 256×256`:

| Giai đoạn | Mô hình | `BPCER` (%) | `ACER_p` (%) ↓ | `ROC AUC` ↑ | Ghi chú & Kiểm toán |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Seed 42 (360v) | MobileNetV3-Small (`E0`) | 11,11 | 5,56 | 0,9980 | Baseline RGB (`APCER = 0%`) |
| Seed 42 (360v) | **CDCN Mean-Depth (`E1`)** | **5,56** | **2,78** | 0,9944 | Trùng 360/360 quyết định với `E2` |
| Seed 42 (360v) | **Frozen-CDCN + Head (`E2`)** | **5,56** | **2,78** | 0,9943 | Đảo **863 / 64.620** cặp → biến đổi phi tuyến |
| Seed 42 (360v) | `Joint` (`E3`) / `Staged` (`E3b`) / `Focal` (`E4`) | 10,00 / 10,00 / 8,89 | 5,00 / 5,00 / 4,44 | 0,9942 / 0,9926 / 0,9966 | Đều đạt `APCER = 0%` |
| Đa seed 43–45 | `E1` vs `E3 Joint` (TB ± SD) | 8,52 ± 4,49 vs 7,41 ± 1,28 | 4,32 ± 2,16 vs 3,70 ± 0,64 | 0,9940 vs **0,9963** | $\Delta = -0{,}62 \pm 2{,}69$ điểm % |

* **Bootstrap 20.000 lần theo 30 chủ thể Test (độ tin cậy 95% cho $\Delta = E_3 - E_1$):**
  * Seed 43: $[-6{,}11;\; -1{,}11]$ điểm % (Joint thắng); Seed 44: $[+0{,}19;\; +4{,}26]$ điểm % (**đảo chiều có ý nghĩa**, do lệch ngưỡng Val 48 video dù `AUC` đạt `0,9973`); Seed 45: $[-2{,}78;\; +1{,}11]$ điểm % (cắt 0).
  * **Kết luận CASIA:** Chưa đủ bằng chứng khẳng định `Joint` cải thiện ổn định hơn `Mean` trên CASIA-FASD (và có khác biệt ngân sách huấn luyện 30 ep vs 30+16 ep đã được khắc phục ở OULU Nhánh B).

---

### Đánh giá Chéo 2 Chiều (`CASIA-FASD ↔ OULU-NPU P1`)

| Hướng đánh giá | Mô hình (3 seed) | Zero-shot `AP / BP` (%) | Zero-shot `ACER` (%) ↓ | Chỉnh ngưỡng đích `AP / BP` (%) | Chỉnh ngưỡng đích `ACER` (%) ↓ | `AUC` (bất biến) ↑ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `CASIA → OULU P1` (600v) | CDCN Mean (`E1`) | 82,78 / 3,06 | 42,92 ± 6,62 | 63,61 / 18,06 | 40,83 ± 2,80 (35,31 gộp) | 0,6787 ± 0,0246 |
| `CASIA → OULU P1` (600v) | CDCN + Head (`E3`) | 73,61 / 16,94 | 45,28 ± 3,44 | 52,22 / 27,22 | 39,72 ± 1,36 (36,18 gộp) | 0,6730 ± 0,0058 |
| `CASIA → OULU P1` (600v) | CDCN + Focal (`E4`, s42) | 100,00 / 0,00 | 50,00 | 72,50 / 20,00 | 46,25 (35,63 gộp) | 0,6645 |
| `OULU P1 → CASIA` (360v) | CDCN Mean (`E1`) | 0,12 / 86,67 | 43,40 ± 3,32 | 20,12 / 50,00 | 35,06 ± 3,17 | 0,6981 ± 0,0338 |
| `OULU P1 → CASIA` (360v) | CDCN + Head (`E3`) | 0,74 / 81,48 | 41,11 ± 1,82 | 26,05 / 48,15 | 37,10 ± 4,74 | 0,6987 ± 0,0494 |

<p align="center">
  <img src="assets/figures/crossdataset_c2o_calibration.png" alt="So sánh ACER_max chéo bộ dữ liệu trước và sau hiệu chỉnh ngưỡng Dev đích" width="88%">
</p>

* **Phát hiện lệch ngưỡng đảo dấu:** Ở chiều `CASIA → OULU`, Zero-shot lọt mẫu tấn công (`APCER_max` 73,6–100%); ngược lại ở chiều `OULU → CASIA`, `APCER` chỉ 0,12–0,74% nhưng `BPCER` vọt lên **81,48–86,67%** (từ chối hầu hết người thật).
* **Giới hạn bất biến theo ngưỡng:** Hiệu chỉnh ngưỡng trên tập kiểm định đích (không sửa trọng số, không phải zero-shot thuần) hạ được `ACER`, nhưng `ROC AUC` giữ nguyên ở mức **0,673–0,699** ($\Delta\text{AUC}_{O \to C} = +0{,}0006 \pm 0{,}0606$). Khác biệt cắt ảnh nguồn–đích (`112×112` vs `YuNet + mắt`) được ghi nhận là bối cảnh thiết lập song hành, chưa kết luận nhân quả cô lập.

---

### Chi phí Suy luận trên GPU NVIDIA A100

Đo chuẩn `6 hoán vị × 200 lượt = 3.600 mẫu` trên **NVIDIA A100-SXM4-40GB** (`FP32`, `batch = 1`, tensor $256 \times 256$ sẵn GPU, không bao gồm detector):

| Kiến trúc | Tham số | Checkpoint (bytes) | CUDA `p50` (ms) | CUDA `p95` (ms) | Chênh lệch so với `E1` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| CDCN Mean-Depth (`E1`) | 2.245.016 | 9.020.220 | 5,917 | 5,941 | — |
| **CDCN + Head (`E3 Joint`)** | **2.246.281** | **9.029.106** | **5,964** | **5,990** | **+1.265 (+0,056%) · +0,047 ms (+0,80%)** |
| **CDCN + Head (`E4 Focal`)** | **2.246.281** | **9.029.042** | **5,962** | **5,991** | **+1.265 (+0,056%) · +0,045 ms (+0,76%)** |

---

### Đối chiếu với Các Công trình Liên quan

| Nhánh giao thức | Phương pháp & Trích dẫn | `ACER` (%) ↓ | Ghi chú phạm vi đối chứng |
| :--- | :--- | :---: | :--- |
| OULU-NPU P1 (`PRNet + MTCNN`) | Tái lập `CDCN` của nhóm (Epoch 200) | 2,71 (`AP 0,42%`) | Dừng ở 200/1.300 epoch; chưa chạy tiếp lịch trình dài |
| OULU-NPU P1 (Công trình ngoài) | `CDCN` / `CDCN++` [CVPR 2020] | 1,00 / 0,20 | Lịch trình gốc ~1.300 epoch; `CDCN++` dùng NAS + MAFM |
| OULU-NPU P1 (Công trình ngoài) | `UCDCN-L2` [2024] / `CASO-PAD` [2026] | 0,90 / 4,38 | Tiền xử lý & chiến lược huấn luyện riêng của từng bài báo |
| Chéo bộ dữ liệu | `CDCN` (Replay→CASIA) / `CASO-PAD` | 32,6 HTER / 21,67 | Khác cặp tập nguồn–đích so với `CASIA ↔ OULU P1` của nhóm |

---

## 📁 Cấu trúc Dự án

| Đường dẫn | Vai trò |
| :--- | :--- |
| `src/deepface_pad/` | Mã nguồn lõi: `CDCN`, `DepthHead`, `Dataset`, vòng lặp train/eval và tính chỉ số ISO/IEC 30107-3 |
| `configs/` | Tập tin cấu hình YAML/JSON cho các nhánh CASIA-FASD, OULU-NPU P1 và chéo miền |
| `scripts/` | Kịch bản kiểm định khóa, Bootstrap 20.000 lần, đo độ trễ A100, vẽ hình 300 DPI và xuất hồ sơ |
| `notebooks/` | Notebook Google Colab (`A100` / `L4` / `T4`) huấn luyện & khóa Test cho các nhánh A, B, C |
| `tests/` | Bộ kiểm thử `pytest` cho mô hình, số liệu `SOURCE_OF_TRUTH`, hình 300 DPI, LaTeX và tài liệu |
| `docs/` | [SETUP.md](docs/SETUP.md), [DATA_ASSETS.md](docs/DATA_ASSETS.md), [SOURCE_OF_TRUTH.md](docs/research/SOURCE_OF_TRUTH.md) |
| `assets/figures/` | Biểu đồ 300 DPI phục vụ tài liệu và `README.md` |
| `reports/` | Mã nguồn LaTeX bài báo (`reports/paper_latex/`), báo cáo cuối kỳ và giải trình phản biện |

---

## 🛠️ Cài đặt & Kiểm thử

### 1. Yêu cầu hệ thống
* **Python:** `3.10+`
* **Huấn luyện:** Google Colab GPU (`NVIDIA A100 / L4 / T4`) với PyTorch `2.x`
* **Kiểm thử & dựng hồ sơ cục bộ:** Windows/Linux CPU đều chạy được bộ `pytest` và đọc kết quả khóa sẵn trong kho

### 2. Cài đặt môi trường cục bộ
```powershell
git clone https://github.com/Violetta147/face-recognition-depth-pad.git
cd face-recognition-depth-pad

python -m venv .venv
.\.venv\Scripts\Activate.ps1      # Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
```

### 3. Chạy kiểm thử tự động (`pytest`)
```powershell
$env:PYTHONPATH = "src"
python -m pytest -q
```

---

## 🚀 Tái lập Kết quả

### 1. Chạy lại thí nghiệm trên GPU Colab
* **Nhánh B (`OULU-NPU P1` 3DDFA V2 + YuNet, 3 seed):** [Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb](notebooks/Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb)
* **Nhánh C (`OULU-NPU P1` PRNet + MTCNN, Epoch 200):** [Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb](notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb)
* Hướng dẫn chi tiết đường dẫn và mã xác minh SHA-256 xem tại [docs/SETUP.md](docs/SETUP.md).

---

## 📦 Chính sách Dữ liệu

* **CASIA-FASD:** Dùng phân chia không rò rỉ chủ thể `16 / 4 / 30`.
* **OULU-NPU (Protocol 1):** Sử dụng theo thỏa thuận cấp phép người dùng cuối (**EULA**) từ Đại học Oulu — nghiêm cấm công khai hoặc phân phối lại dữ liệu thô ra bên ngoài; toàn bộ video thô, cache đặc trưng và video webcam riêng được loại trừ khỏi Git (xem [docs/DATA_ASSETS.md](docs/DATA_ASSETS.md)).

---

## 📖 Nhóm Thực hiện & Trích dẫn

Nếu bạn sử dụng lại mã nguồn kiểm chứng hoặc số liệu đối chứng của **DeepFace-PAD**, vui lòng trích dẫn:

```bibtex
@misc{trinh2026deepfacepad,
  title={Đánh giá nhánh phân loại trên bản đồ độ sâu của CDCN cho bài toán chống giả mạo khuôn mặt},
  author={Trinh, Minh Dat and Nguyen, Huu Minh Quan},
  howpublished={Khoa Công nghệ Thông tin, Trường Đại học Bách khoa -- Đại học Đà Nẵng (Nhóm 01 Deep-PAD, GVHD: TS. Huỳnh Hữu Hưng)},
  year={2026},
  url={https://github.com/Violetta147/face-recognition-depth-pad}
}
```

---

## 📄 Giấy phép

Dự án phục vụ mục đích nghiên cứu học thuật trong khuôn khổ học phần Thị giác Máy tính (Khoa CNTT – ĐH Bách khoa, ĐH Đà Nẵng). Xem chi tiết các ràng buộc dữ liệu tại [docs/DATA_ASSETS.md](docs/DATA_ASSETS.md).
