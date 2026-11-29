# Source of Truth — Kho Lưu Trữ Dữ Liệu Thực Nghiệm & Kết Quả Chuẩn Hóa (DeepFace-PAD)

## 1. Metadata Khóa Số Liệu

- **Phiên bản:** `1.0.0` (Cập nhật ngày `29/11/2026`).
- **Mục tiêu bảo vệ:** Chủ nhật `29/11/2026`, **Tiết 6, Phòng F310** (Nhóm 01).
- **Thư mục Drive nộp bài:** `https://drive.google.com/drive/u/0/folders/1WpSuTzrI8aROE5OMfIrGIrD_HIi54I8L`
- **Bản song song máy đọc:** [SOURCE_OF_TRUTH.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/docs/research/SOURCE_OF_TRUTH.json)
- **Kiểm thử tự động hóa:** [test_source_of_truth.py](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/tests/test_source_of_truth.py)

> [!IMPORTANT]
> Đây là **nguồn sự thật duy nhất (Single Source of Truth)** đã đối chiếu 1-1 với 5 tệp JSON khóa chứng cứ trong repo và kịch bản khóa Test Epoch 200. Mọi bảng biểu trong Báo cáo cuối kỳ DUT, Paper IEEE, 02 bản Giải trình `19/10` & `29/10` và Slide bảo vệ bắt buộc phải khớp với tài liệu này.

### 1.1. Bảng Ma trận Trạng thái Thực nghiệm (Methods × Seeds × Datasets)

| Nhánh / Phương pháp | Tập dữ liệu | Seed 42 / 43 / 44 / 45 | Kết quả Test chính | Trạng thái |
|---|---|---|---|---|
| **Nhánh A — E0 (MobileNetV3-Small)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ · `43–45`: — | ACER `5,56%` · AUC `0,9980` | `VERIFIED` |
| **Nhánh A — E1 (CDCN mean-depth)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ · `43`: ✓ · `44`: ✓ · `45`: ✓ | s42: `2,78%` · 3-seed (`43–45`): `4,32 ± 2,16%` | `VERIFIED` |
| **Nhánh A — E2 (CDCN + DepthHead frozen)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ · `43–45`: — | ACER `2,78%` (`863/64.620` cặp đảo thứ tự) | `VERIFIED` |
| **Nhánh A — E3 (CDCN + DepthHead joint BCE)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ · `43`: ✓ · `44`: ✓ · `45`: ✓ | s42: `5,00%` · 3-seed: `3,70 ± 0,64%` (`Δ = −0,62 ± 2,69` đ%) | `VERIFIED` |
| **Nhánh A — E3b / E4 (Staged BCE / Focal)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ · `43–45`: — | E3b `5,00%` · E4 `4,44%` (AUC `0,9966`) | `VERIFIED` (s42) / `DEFERRED` (multi-seed) |
| **Nhánh A — E1-Lite (lịch sử)** | CASIA-FASD (3DDFA V2, 360v) | `42`: ✓ | ACER `14,07%` | `RETIRED` (loại khỏi bảng chính) |
| **Nhánh A — CASIA 5-fold CV** | CASIA-FASD (20 chủ thể Train/Val) | — | Chưa chạy (tạm hoãn — xem mục 2.2) | `DEFERRED` (xem mục 2.2) |
| **Nhánh B — E0 (MobileNetV3-Small)** | OULU-NPU P1 (3DDFA V2, 600v) | `43`: ✓ · `42/44/45`: — | `ACER_max` `16,25%` · AUC `0,9790` | `VERIFIED` |
| **Nhánh B — E1_CONTINUE vs E3_JOINT_BCE (3.000 steps, wd=5e-5)** | OULU-NPU P1 (3DDFA V2, 600v) | `43`: ✓ · `44`: ✓ · `45`: ✓ | 3-seed (`43–45`): E1 `13,06 ± 1,48%` vs E3 `10,42 ± 3,69%` (`Δ = −2,64 ± 4,88` đ%, E3 thắng `2/3` seed; `AUC 0,9606 → 0,9754` tăng `3/3` seed) | `DONE / LOCKED` |
| **Nhánh C — CDCN Ep 100 (PRNet + MTCNN)** | OULU-NPU P1 (PRNet, 600v) | `43`: ✓ · `42/44/45`: — | `ACER_p` `6,67%` (max `7,29%`) · AUC `0,9853` | `VERIFIED` |
| **Nhánh C — CDCN Ep 200 Best Dev → Locked Test** | OULU-NPU P1 (PRNet, 600v) | `43`: ✓ · `42/44/45`: — | Dev `0,56%` → Test `ACER_p` `2,71%` (max `2,92%`) · AUC `0,9991` | `VERIFIED` |
| **Chéo bộ dữ liệu — E1 vs E3 & E4 (Zero-shot)** | CASIA-FASD → OULU-NPU P1 (600v) | `42` (E4): ✓ · `43–45` (E1/E3): ✓ | E1 `AUC 0,6787 ± 0,0246` (`EER 36,53%`, `ACER_max 42,92%`) vs E3 `AUC 0,6730 ± 0,0058` (`EER 37,26%`, `ACER_max 45,28%`); `E4_42` `AUC 0,6645` (`ACER_max 50,00%`) | `DONE / LOCKED` |
| **Chéo bộ dữ liệu + Hiệu chỉnh ngưỡng Dev đích** | CASIA-FASD → OULU P1 Dev (900v) → Test (600v) | `42` (E4): ✓ · `43–45` (E1/E3): ✓ | E1 `ACER_max 40,83 ± 2,80%` (`pooled 35,31%`) vs E3 `39,72 ± 1,36%` (`pooled 36,18%`); `E4_42` `46,25%` (`pooled 35,63%`); `AUC` giữ nguyên | `DONE / LOCKED` |

*Lưu ý:* Ba nhánh A, B, C khác nhau về bộ dữ liệu, quy trình phát hiện/cắt mặt, cách tính điểm và quy tắc ngưỡng nên chỉ đặt chung để theo dõi trạng thái thực thi, tuyệt đối không dùng để xếp hạng chéo.

---

## 2. Câu Hỏi Nghiên Cứu Cốt Lõi & Các Quyết Định Đã Khóa Cứng

### 2.1. Câu hỏi nghiên cứu cốt lõi (RQ)
Liệu một classification head nhẹ (`DepthHead`: **+1.265 tham số** = **+0,0563%** so với `OfficialCDCN` gốc `2.245.016` tham số; độ trễ forward A100 FP32 `batch=1` tăng p50 **+0,0471 ms** = **+0,7961%**) học trực tiếp trên bản đồ độ sâu `32×32` do CDCN dự đoán có giúp giảm **ACER** so với cách chấm điểm bằng trung bình bản đồ độ sâu (mean-depth / PRNet-ratio) mà không làm tăng đáng kể chi phí suy luận hay không?

### 2.2. Các quyết định đã khóa cứng (Không mở lại tranh luận)

| Hạng mục | Trạng thái khóa | Quy tắc áp dụng cho bộ hồ sơ 29/11 |
|---|---|---|
| **`E1-Lite`** (`CASIA_E1_CDCN_seed42_20260921T024300Z`, `ACER 14,07%`) | `DROP_FROM_MAIN_TABLES_AND_RETIRE` | Loại khỏi mọi bảng so sánh chính; chỉ ghi chú lịch sử nếu cần giải trình. |
| **Webcam CPU Probe** (`i5-7200U`, `0,265` PAD FPS trên `live-03`) | `EXCLUDED_FROM_DEFENSE_DOCS` | Đã gỡ khỏi Paper, Báo cáo cuối kỳ và Slide bảo vệ theo yêu cầu người dùng (phản biện không yêu cầu webcam); chỉ lưu dữ liệu thô lịch sử trong `reports/round7/WEBCAM_RESULTS.json`. |
| **Thiết kế lại `MS01/MS02`** | `STOP` | Không thiết kế lại pipeline hay áp quy tắc hồi tố lên dữ liệu lịch sử; không tự mở training mới. |
| **CASIA 5-Fold Cross-Validation** | `DEFERRED_TO_FUTURE_WORK` | Nhóm quyết định tạm hoãn thực nghiệm 5-fold cross-validation trên CASIA-FASD. Ban đầu, mục đích của 5-fold là kiểm tra xem kết quả có phụ thuộc vào cách chia tập Validation nhỏ trên CASIA-FASD hay không (mỗi fold 16 chủ thể Train và 4 chủ thể Val, chỉ `12` video Live nên sai thêm `1` video làm BPCER nhảy `8,33` điểm %). Hiện tại, nhóm đã có quyền truy cập và hoàn thành đánh giá trên bộ dữ liệu chính thức **OULU-NPU (Protocol 1)** vốn có giao thức tách phiên chuẩn quy định sẵn và tập Dev lớn hơn nhiều (`900` video với `180` video Live, gấp 15 lần CASIA Val). OULU-NPU **không thay thế** cho kiểm chứng 5-fold trên CASIA-FASD, nhưng xét mục tiêu trọng tâm ở giai đoạn hiện tại là kiểm chứng độ ổn định của phương pháp trên bộ dữ liệu có giao thức chuẩn và mẫu kiểm định lớn hơn, việc quay lại chạy 5-fold trên CASIA không còn cấp thiết bằng việc ưu tiên hoàn thiện đánh giá trên OULU-NPU. |
| **Gộp 3 nhánh thực nghiệm** | `PROHIBITED` | Tuyệt đối không gộp Branch A, B, C vào cùng 1 bảng xếp hạng (khác dataset, crop/sampling, scorer, phép so sánh ngưỡng `>=` vs `>`, và công thức APCER). |
| **Xử lý `DG61` (Review 2 `29/10`)** | `BRIEF_FACTUAL_3_TO_4_SENTENCES_GIT_PROVENANCE_SEP_OCT_2026_AND_SHA256` | Viết đúng 1 mục ngắn gọn, điềm tĩnh (3–4 câu) xác nhận nguồn gốc thuộc Nhóm 01 theo lịch sử Git tháng 09–10/2026 và SHA-256, không sa đà tranh cãi. |
| **Chọn bản Paper IEEE chính** | `CONFIRMED_PAPER_DEEP_PAD_DG56_AS_BASE` | Đã chốt dùng `Paper_Deep_PAD_DG56.docx` làm nền biên tập (giữ 7 tinh chỉnh DG56 có chỉnh mục IV.A, xóa bôi vàng `#FFF3C4`, lọc nhật ký AI, bổ sung Nhánh B & Nhánh C Ep 100/Ep 200). |
| **Tổ chức repo tinh gọn** | `LEAN_3_LAYER_ADAPT_EXISTING_NO_DUPLICATE_TEMPLATES` | Áp dụng nguyên tắc 3 lớp tối giản từ thực tiễn dự án: tận dụng tệp sẵn có, không tạo tệp trùng lặp. |

---

## 3. So Sánh 3 Nhánh Thực Nghiệm & Chênh Lệch Giao Thức

| Thuộc tính | Nhánh A (`branch_a_casia_3ddfa`) | Nhánh B (`branch_b_oulu_3ddfa`) | Nhánh C (`branch_c_oulu_prnet`) |
|---|---|---|---|
| **Dataset & Protocol** | CASIA-FASD (Kaggle 600v): 16 Train (192v) / 4 Val (48v: `s04,s09,s14,s19`) / 30 Test (360v: 90 live, 270 attack) | OULU-NPU Protocol 1 (intra-dataset cross-session, **không phải** cross-dataset): Train 1.200v (20 subj, S1–2) / Dev 900v (15 subj, S1–2) / Test 600v (20 subj, S3: 120 live, 240 print, 240 replay) | OULU-NPU Protocol 1 (cùng chia tập Train/Dev/Test với Nhánh B) |
| **Face Detector & Crop** | `3DDFA V2` pipeline | `YuNet` + official eyes fallback (`8` khung hình cố định/video) | **`mtcnn` (TensorFlow)** lấy largest bbox `.dat` *(đính chính chuẩn xác so với nháp kiểm toán cũ)* + crop `1,3×` |
| **Depth Target** | `3DDFA V2 ONNX` (`3.000` live maps `[0,1]` + `9.000` attack zero-maps) | `3DDFA V2 ONNX` (`3.360` live maps + `13.440` zero-maps; Train+Dev = `16.800`) | `PRNet` + `PRNet-Depth-Generation` JPEG cho toàn bộ khung hình (Train attack target = `0`, live = `[0,1]`) |
| **Sampling** | `20` frames cách đều/video (Train/Val/Test) | `8` frames cố định/video (Train/Dev/Test) | Train: `1` random/`24`-frame pool (`1.200`v = `28.800`f); Dev/Test: `8` frames cố định |
| **Scorer E1 (CDCN)** | `mean(predicted_depth)` trên lưới `32×32` | `mean(predicted_depth)` trên lưới `32×32` | `sum(predicted_depth) / sum(cropped_PRNet_map)` theo từng frame *(theo code công khai `Load_OULUNPU_valtest.py`)* |
| **Quy tắc Live** | `video_score >= threshold` | `video_score >= threshold` | **`video_score > threshold`** *(nghiêm ngặt `>`)* |
| **APCER chuẩn** | `APCER_pooled` (trên 270 attack) | `APCER_max = max(APCER_print, APCER_replay)` *(có ghi kèm pooled)* | `APCER_pooled` (trên 480 attack) *(có audit kèm `APCER_max`)* |

> [!NOTE]
> **Minh bạch khác biệt Paper vs Code gốc CDCN (CVPR 2020):** Paper mô tả lấy trung bình bản đồ độ sâu (mean-depth), nhưng mã nguồn công khai của Zitong Yu sử dụng tỉ số `sum(predicted_depth) / sum(PRNet_map)` (hàm đánh giá dùng `np.where()` không nhị phân hóa tổng mẫu). Nhánh C tái lập trung thành quy ước tỉ số đó và khóa rule `>`.

---

## 4. Kiến Trúc Mô Hình & Kiểm Toán Chi Phí Suy Luận A100-40GB

Nguồn: [ROUND_6_COST_RESULTS_2026-10-22.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/reports/ROUND_6_COST_RESULTS_2026-10-22.json) (`source_commit = d316f72ff2093fb336cc20c7a0e522cbda9363c6`).
Cấu hình đo: **NVIDIA A100-SXM4-40GB**, `torch.float32`, `batch_size = 1`, tắt TF32, tổng **3.600 lượt đo** (`50 warmup + 200 measured × 6 permutations = 1.200 calls/model` trên 2 Val frame cố định `256×256`).

| Mô hình | Tham số | Checkpoint (bytes) | CUDA p50 (ms) | CUDA p95 (ms) | Host p50 (ms) | Host p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **`E1`** (`cdcn_official`, seed 43) | `2.245.016` | `9.020.220` | `5,9167` (`5.916672`) | `5,9412` (`5.941248`) | `5,9438` | `5,9706` |
| **`E3`** (`cdcn_official_head`, seed 43) | `2.246.281` (**+1.265 / +0,0563%**) | `9.029.106` (**+8.886**) | `5,9638` (**+0,0471 ms / +0,7961%**) | `5,9905` (**+0,0492 ms / +0,8282%**) | `5,9913` (**+0,7995%**) | `6,0206` (**+0,8365%**) |
| **`E4`** (`cdcn_official_head`, seed 42) | `2.246.281` (**+1.265 / +0,0563%**) | `9.029.042` (**+8.822**) | `5,9617` (**+0,0451 ms / +0,7615%**) | `5,9914` (**+0,0502 ms / +0,8445%**) | `5,9894` (**+0,7667%**) | `6,0219` (**+0,8584%**) |

*Giới hạn phạm vi:* Chỉ đo **thời gian forward pass trên GPU** với tensor `256×256` đã nạp sẵn; không bao gồm dò mặt (face detection), cắt ảnh, hay FPS thực tế của webcam.

---

## 5. Kho Số Liệu Thực Nghiệm Chuẩn Hóa

### 5.1. Nhánh A — CASIA-FASD / 3DDFA V2 (Seed 42, Lượt 5) & Bootstrap 20.000 lượt
Nguồn: [ROUND_5_TEST_RESULTS_2026-10-16.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/reports/ROUND_5_TEST_RESULTS_2026-10-16.json) & [KHOANG_BOOTSTRAP.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/reports/defense_20261115/KHOANG_BOOTSTRAP.json). Tất cả đều đạt Val ACER = `0,00%`.

| Run | Run ID | Ngưỡng (Val) | FA / 270 | FR / 90 | APCER (%) | BPCER (%) | ACER (%) | Boot 95% CI ACER (%) | EER (%) | AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`E0`** | `CASIA_E0_BCE_5E_seed42_20260920T082941Z` | `0,990088` | `0` | `10` | `0,0000` | `11,1111` | `5,5556` | `2,22 – 9,44` | `2,4074` | `0,997984` |
| **`E1`** | `CASIA_E1_CDCN_OFFICIAL_seed42_20260921T114029Z` | `0,191604` | `0` | `5` | `0,0000` | `5,5556` | **`2,7778`** | `0,56 – 5,00` | `2,2222` | `0,994444` |
| **`E2`** | `CASIA_E2_CDCN_OFFICIAL_HEAD_FROZEN_seed42_20261001T155213Z` | `0,411779` | `0` | `5` | `0,0000` | `5,5556` | **`2,7778`** | `0,56 – 5,00` | `2,2222` | `0,994321` |
| **`E3`** | `CASIA_E3_CDCN_OFFICIAL_JOINT_BCE_seed42_20261015T203645Z` | `0,849619` | `0` | `9` | `0,0000` | `10,0000` | `5,0000` | `2,22 – 7,78` | `2,2222` | `0,994198` |
| **`E3b`** | `CASIA_E3B_CDCN_OFFICIAL_STAGED_BCE_seed42_20261015T204943Z` | `0,751813` | `0` | `9` | `0,0000` | `10,0000` | `5,0000` | `2,22 – 8,33` | `3,3333` | `0,992551` |
| **`E4`** | `CASIA_E4_CDCN_OFFICIAL_STAGED_FOCAL_seed42_20261015T210039Z` | `0,418625` | `0` | `8` | `0,0000` | `8,8889` | `4,4444` | `2,22 – 7,22` | `2,2222` | **`0,996626`** |

- **Kiểm toán ghép cặp & chọn epoch:**
  - `E1` vs `E2`: có **863 / 64.620** cặp video khác nhau bị đảo thứ tự xếp hạng nghiêm ngặt, dù cùng cho 5 lỗi FR giống hệt nhau trên tập Test.
  - `E4`: được chọn checkpoint theo cực tiểu `val_bce = 0,0873854` tại joint epoch 6 (global epoch 14) dù huấn luyện bằng Focal Loss (`alpha_live=0,25`, `alpha_atk=0,75`, `gamma=2,0`).
  - `E1-Lite` (`CASIA_E1_CDCN_seed42_20260921T024300Z`): `APCER = 19,26%`, `BPCER = 8,89%`, `ACER = 14,07%`, `AUC = 0,9564` — **RETIRED / EXCLUDED** khỏi bảng chính.

### 5.2. Nhánh A — Tái lập 3 Seed (43–45, Lượt 6)
Nguồn: [ROUND_6_RESULTS_2026-10-22.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/reports/ROUND_6_RESULTS_2026-10-22.json) & [KHOANG_BOOTSTRAP.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/reports/defense_20261115/KHOANG_BOOTSTRAP.json).
**Lưu ý confound:** Cặp Lượt 6 có khác biệt ngân sách & weight decay (`E1`: 30 epoch, `wd=5e-5` vs `E3`: 30+16 epoch, `wd=1e-4`).

| Seed | Mô hình | Ngưỡng | FA / 270 | FR / 90 | APCER (%) | BPCER (%) | ACER (%) | Boot 95% CI ACER (%) | AUC |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **43** | `E1` | `0,265096` | `0` | `12` | `0,0000` | `13,3333` | `6,6667` | `3,89 – 9,44` | `0,993827` |
| **43** | `E3` | `0,398321` | `0` | `6` | `0,0000` | `6,6667` | **`3,3333`** | `1,11 – 6,11` | `0,997119` |
| **44** | `E1` | `0,152037` | `1` | `4` | `0,3704` | `4,4444` | **`2,4074`** | `0,56 – 4,81` | `0,995021` |
| **44** | `E3` | `0,432113` | `0` | `8` | `0,0000` | `8,8889` | `4,4444` | `2,22 – 7,22` | `0,997325` |
| **45** | `E1` | `0,239873` | `0` | `7` | `0,0000` | `7,7778` | `3,8889` | `1,67 – 6,67` | `0,993128` |
| **45** | `E3` | `0,389849` | `0` | `6` | `0,0000` | `6,6667` | **`3,3333`** | `1,11 – 6,67` | `0,994362` |

- **Tổng hợp 3 seed (`ddof=1`):** `E1` ACER = **`4,3210 ± 2,1623%`** vs `E3` ACER = **`3,7037 ± 0,6415%`**.
- **Chênh lệch ghép cặp (`Δ = E3 − E1`):** Trung bình **`−0,6173 ± 2,6857`** điểm %, `E3` thắng **2/3 seed**:
  - Seed 43: **−3,3333 đ%** (Boot 95%: `[−6,11, −1,11]` đ%; `6` sửa đúng / `0` lỗi mới).
  - Seed 44: **+2,0370 đ%** (Boot 95%: `[+0,19, +4,26]` đ%; `1` sửa đúng / `4` lỗi mới).
  - Seed 45: **−0,5556 đ%** (Boot 95%: `[−2,78, +1,11]` đ%; `2` sửa đúng / `1` lỗi mới).
- **Kết luận trung thực:** Có tín hiệu cải thiện từ `DepthHead` trên độ ổn định giữa các seed, nhưng trên CASIA-FASD chưa đủ bằng chứng để khẳng định vượt trội nhất quán vì biên độ 3 seed còn đổi dấu theo seed và tồn tại confound `budget / wd`.

### 5.3. Nhánh B — OULU-NPU Protocol 1 / 3DDFA V2 (Seeds 43–45, `APCER_max`)
Nguồn: [EXPERIMENT_REGISTRY.csv](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/docs/research/EXPERIMENT_REGISTRY.csv) & [multiseed_summary.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/outputs/oulu_pair_multiseed_20261129/multiseed_summary.json). Tất cả dùng `8` frames cố định/video, `score >= thr`, metric chính `APCER_max = max(print, replay)`. Seed 43 và 45 chạy BF16 trên NVIDIA A100; seed 44 chạy BF16 trên NVIDIA L4 (cùng cấu hình `batch=16`, `3.000` bước cập nhật, `lr=1e-4`, `wd=5e-5`).

| Run / Seed | Mô hình & Chế độ | Dev ACER_max (%) | Test APCER_max (%) | Test BPCER (%) | Test ACER_max (%) | Test ACER_pooled (%) | Test AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| **`E0_MOBILENET` (s43)** | `mobilenet_v3_small` (3 ep, bs=128, BF16) | `1,25` | `0,83` *(print `0,42`, replay `0,83`)* | `31,67` (`38/120`) | `16,25` | `16,15` | `0,978958` |
| **`E1_INIT` (s43)** | `OfficialCDCN` từ scratch (5 ep, bs=16, BF16) | `2,92` | `—` *(chỉ khởi tạo)* | `—` | `—` | `—` | `—` |
| **Seed 43 (`A100`) — `E1_CONTINUE`** | Tiếp từ `E1_INIT` (+5 ep = 3.000 steps) | `1,25` | `2,50` *(print `2,50`, replay `1,67`)* | `24,17` (`29/120`) | `13,33` | `13,13` | `0,965122` |
| **Seed 43 (`A100`) — `E3_JOINT_BCE`** | Tiếp từ `E1_INIT` + `DepthHead` (3.000 steps) | `1,11` | `3,33` *(print `2,08`, replay `3,33`)* | `10,83` (`13/120`) | **`7,08`** | `6,77` | **`0,985208`** |
| **Seed 44 (`L4`) — `E1_CONTINUE`** | Tiếp từ `E1_INIT` (+5 ep = 3.000 steps) | `1,25` | `7,08` *(print `6,25`, replay `7,08`)* | `15,83` (`19/120`) | **`11,46`** | `11,25` | `0,953403` |
| **Seed 44 (`L4`) — `E3_JOINT_BCE`** | Tiếp từ `E1_INIT` + `DepthHead` (3.000 steps) | `1,11` | `2,08` *(print `0,83`, replay `2,08`)* | `26,67` (`32/120`) | `14,38` | `14,06` | **`0,961389`** |
| **Seed 45 (`A100`) — `E1_CONTINUE`** | Tiếp từ `E1_INIT` (+5 ep = 3.000 steps) | `1,39` | `3,75` *(print `3,75`, replay `2,92`)* | `25,00` (`30/120`) | `14,38` | `14,17` | `0,963247` |
| **Seed 45 (`A100`) — `E3_JOINT_BCE`** | Tiếp từ `E1_INIT` + `DepthHead` (3.000 steps) | `1,25` | `5,42` *(print `0,83`, replay `5,42`)* | `14,17` (`17/120`) | **`9,79`** | `8,65` | **`0,979566`** |
| **`E1_CONTINUE` TB (`43–45`)** | Mean ± SD (`ddof=1`) | — | `4,44 ± 2,37` | `21,67 ± 5,07` | **`13,06 ± 1,48`** | `12,85 ± 1,48` | `0,9606 ± 0,0063` |
| **`E3_JOINT_BCE` TB (`43–45`)** | Mean ± SD (`ddof=1`) | — | `3,61 ± 1,68` | `17,22 ± 8,35` | **`10,42 ± 3,69`** | `9,83 ± 3,79` | **`0,9754 ± 0,0124`** |

- **Đối chứng cân bằng ngân sách & `wd` qua 3 seed (`43–45`):**
  - Chênh lệch ghép cặp `Δ ACER_max (E3 − E1)` qua 3 seed: **`−6,25` đ%** (`s43`), **`+2,92` đ%** (`s44`), **`−4,58` đ%** (`s45`) → trung bình **`−2,64 ± 4,88` đ%** (`−2,6389 ± 4,8829` đ%; với `ACER_pooled` là `−3,02 ± 5,07` đ%). `E3_JOINT_BCE` thắng `E1_CONTINUE` ở **2/3 seed** (`43`, `45`) và tăng **`AUC` trên cả 3/3 seed** (`+2,01`, `+0,80`, `+1,63` điểm %; trung bình **`+0,0148 ± 0,0062`** từ `0,9606` lên `0,9754`).
  - Tại **seed 44** (`+2,92` đ%), `E3` vẫn tăng `AUC` (`0,9534 → 0,9614`) và giảm mạnh lọt tấn công `APCER_max` (`7,08% → 2,08%`), nhưng ngưỡng khóa chọn từ tập Dev (`0,4882`) khiến tỷ lệ từ chối người thật `BPCER` tăng từ `15,83%` lên `26,67%`. Điều này cho thấy dù cải thiện khả năng tách lớp độc lập ngưỡng (`AUC` tăng ở cả `3/3` seed trên cả CASIA lẫn OULU P1), hiệu quả `ACER` tại điểm vận hành vẫn chịu ảnh hưởng của dịch chuyển ngưỡng từ Dev sang Test; ngoài ra, `E3_JOINT_BCE` đánh giá tác động phối hợp (`DepthHead + BCE + cập nhật backbone`), chưa tách `E2` riêng trên OULU-NPU. *(Lưu ý minh bạch phần cứng: seed 43 & 45 dùng A100 BF16; seed 44 dùng L4 BF16 cùng cấu hình BF16 chuẩn).*

### 5.4. Nhánh C — OULU-NPU Protocol 1 / PRNet + `mtcnn` (Seed 43, FP32, `APCER_pooled`, rule `>`)
Nguồn: [audit.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/outputs/oulu_prnet_p1_20261122/audit/audit.json), [EXPERIMENT_REGISTRY.csv](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/docs/research/EXPERIMENT_REGISTRY.csv), và [cdcn_prnet_locked_test_ep200.py](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/scripts/cdcn_prnet_locked_test_ep200.py).

| Mốc huấn luyện | Phần cứng | Dev APCER_p (%) | Dev BPCER (%) | Dev ACER_p (%) | Dev AUC | Ngưỡng Dev | Test APCER_p (%) | Test BPCER (%) | Test ACER_p (%) | Test AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ep 3** (`scratch`) | A100-80GB | `48,7500` | `49,4444` | `49,0972` | `—` | `0,000114` | `—` | `—` | `—` | `—` |
| **Ep 50** (`scratch`) | A100-80GB | `10,1389` | `10,5556` | `10,3472` | `—` | `0,000940` | `—` | `—` | `—` | `—` |
| **Ep 100** (`train-1794973542248985819`) | A100-80GB | `0,9722` (`7/720`) | `1,1111` (`2/180`) | `1,0417` | `0,999475` | `0,000716` | `3,3333` (`16/480`) | `10,0000` (`12/120`) | **`6,6667`** *(audit max: `7,2917%`)* | `0,985260` |
| **Ep 102** (`L4 smoke`) | L4 24GB | `1,2500` (`9/720`) | `2,2222` (`4/180`) | `1,7361` | `—` | `0,002561` | `—` | `—` | `—` | `—` |
| **Ep 150** (`L4 cont`) | L4 24GB | `0,5556` (`4/720`) | `1,1111` (`2/180`) | `0,8333` | `0,999846` | `0,002079` | `—` | `—` | `—` | `—` |
| **Ep 200 Best Dev & Locked Test** (`attempt-1795853596942624587`, `1795891049402413932`) | L4 train → T4 Test | `0,5556%` (`4/720`) | `0,5556%` (`1/180`) | **`0,5556%`** | `0,999823` | `0,002553` | **`0,4167%`** (`2/480`) | **`5,0000%`** (`6/120`) | **`2,7083%`** *(audit max: `2,9167%`)* | **`0,9990625`** |

- **Đối chiếu trực tiếp Locked Test Ep 200 vs Ep 100 (`600` video — `120` live, `240` print, `240` replay):**
  - `APCER_pooled`: `3,3333%` (`16/480`) → **`0,4167%`** (`2/480`, giảm `2,9167` đ%); `APCER_print`: `4,5833%` (`11/240`) → **`0,8333%`** (`2/240`); `APCER_replay`: `2,0833%` (`5/240`) → **`0,0000%`** (`0/240`).
  - `BPCER`: `10,0000%` (`12/120`) → **`5,0000%`** (`6/120`, giảm `5,0000` đ%).
  - `ACER_pooled`: `6,6667%` → **`2,7083%`** (giảm `3,9583` đ%); `ACER_max`: `7,2917%` → **`2,9167%`** (`APCER_max = 0,8333%`, giảm `4,3750` đ%); `Test AUC`: `0,985260` → **`0,9990625`**.
  - **Giải thích tách bạch Dev vs Test & khác biệt với mốc `1,0%` trong bài gốc CDCN (CVPR 2020):** Mức `0,5556%` là kết quả trên tập Dev (`900` video, cùng phiên quay 1–2 với tập Train), còn mức `2,7083%` pooled (`2,9167%` max) là kết quả chấm khóa trên tập Test (`600` video thuộc phiên quay 3 tách biệt). Kết quả này cao hơn mốc `1,0%` công bố trong bài gốc vì phiên chạy này mới huấn luyện tới epoch `200/1.300` trên một seed đơn `43` (huấn luyện tiếp trên L4 FP32 và chấm Test khóa trên Tesla T4 FP32), chưa chạy hết lịch `1.300` epoch hay lấy trung bình nhiều seed.
- **Ghi nhận Ep 250 / Ep 300 & dừng Ep 303:** Quan sát trong log Colab cho thấy các mốc **Ep 250** và **Ep 300** (recovery epoch 300) đã chạy, không vượt qua mốc Best Dev **Ep 200** (`0,5556%`), và phiên L4 dừng chủ động ở **epoch 303**. Các thư mục riêng của Ep 250/300 chưa có xác minh trên ổ `G:\My Drive` nên chỉ dùng đúng dữ kiện quan sát được từ log, không suy đoán nguyên nhân kỹ thuật ngoài bằng chứng.
- **Chi tiết Ep 100 Locked Test (600v):** `print1`: `2/120`, `print2`: `9/120` (tổng print `11/240 = 4,5833%`), `replay1`: `3/120`, `replay2`: `2/120` (tổng replay `5/240 = 2,0833%`), `live`: `12/120` (`10,0000%`); Phone ACER_p dao động từ `4,375%` (Phone 2, 5) đến `10,625%` (Phone 3).

### 5.5. Đánh giá chéo bộ dữ liệu không tinh chỉnh — CASIA-FASD → OULU-NPU P1 Test (`600` video, NB-2 `DONE / LOCKED`)
Nguồn: [c2o_metrics.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/outputs/cross_dataset_c2o_20261129/c2o_metrics.json) (`c2o-1795897765479548222`, GPU Tesla T4, `total_seconds = 867,367`).
- **Lưu ý giao thức (`protocol_note`):** Các mô hình nguồn được huấn luyện trên ảnh cắt CASIA-FASD Kaggle (`112×112` phóng lên `256×256`, `3DDFA V2`) và đánh giá không tinh chỉnh (zero-shot) trên tập OULU-NPU Protocol 1 Test (`600` video: `120` live, `240` print, `240` replay; `YuNet + eyes`, `8` khung hình cố định/video phóng lên `256×256`). Phép đo báo cáo song song **AUC / EER** (khả năng tách lớp không phụ thuộc ngưỡng) và **APCER / BPCER / ACER** tại đúng **ngưỡng đã khóa trên Validation nguồn** (kèm `ACER_max` chẩn đoán tại điểm EER trên miền đích).

| Mô hình | Ngưỡng nguồn khóa | Test AUC | Test EER (%) | APCER_max (%) | BPCER (%) | ACER_max (%) | ACER_pooled (%) | Diag EER ACER_max (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`E1_43`** | `0,265096` | `0,6607` | `37,29` | `82,92` | `0,83` | `41,88` | `40,21` | `42,08` |
| **`E1_44`** | `0,152037` | `0,6686` | `35,73` | `100,00` | `0,00` | `50,00` | `49,90` | `42,50` |
| **`E1_45`** | `0,239873` | `0,7067` | `36,56` | `65,42` | `8,33` | `36,88` | `33,85` | `40,83` |
| **`E3_43`** | `0,398321` | `0,6716` | `37,50` | `97,50` | `0,00` | `48,75` | `47,60` | `41,46` |
| **`E3_44`** | `0,432113` | `0,6680` | `36,67` | `81,25` | `2,50` | `41,88` | `41,46` | `39,17` |
| **`E3_45`** | `0,389849` | `0,6794` | `37,60` | `42,08` | `48,33` | `45,21` | `41,04` | `41,67` |
| **`E4_42`** | `0,418625` | `0,6645` | `35,83` | `100,00` | `0,00` | `50,00` | `49,69` | `44,79` |

- **Tổng hợp 3 seed `43–45` (`ddof=1`):**
  - `E1`: `AUC = 0,6787 ± 0,0246`, `EER = 36,53 ± 0,78%`, tại ngưỡng nguồn khóa `APCER_max = 82,78 ± 17,29%`, `BPCER = 3,06 ± 4,59%`, `ACER_max = 42,92 ± 6,62%` (`ACER_pooled = 41,32 ± 8,08%`).
  - `E3`: `AUC = 0,6730 ± 0,0058`, `EER = 37,26 ± 0,51%`, tại ngưỡng nguồn khóa `APCER_max = 73,61 ± 28,49%`, `BPCER = 16,94 ± 27,21%`, `ACER_max = 45,28 ± 3,44%` (`ACER_pooled = 43,37 ± 3,67%`).
  - **Chênh lệch ghép cặp (`E3 − E1`):** `ΔAUC = −0,0057 ± 0,0196`; `ΔACER_max = +2,36 ± 9,11` điểm %.
- **Kết luận trung thực:** Khi chuyển miền không tinh chỉnh từ CASIA-FASD sang OULU-NPU P1 kèm khác biệt quy trình crop (`112×112 → 256×256` vs `YuNet + eyes`), hiệu năng suy giảm rõ rệt do **dịch chuyển miền** (`AUC` khoảng `0,66–0,71`, `EER` `35,7–37,6%`) và **lệch ngưỡng nguồn nghiêm trọng** (ngưỡng khóa từ CASIA đa phần quá thấp trên phân phối điểm mới khiến `APCER_max` vọt lên `81–100%`, còn `E3_45` lại có `BPCER 48,33%`). Trong thiết lập này, **`E3` không vượt `E1`** (`AUC 0,6730 ± 0,0058` so với `0,6787 ± 0,0246`; `ACER_max 45,28%` so với `42,92%`).

### 5.6. Đánh giá Chéo Bộ Dữ Liệu có Hiệu Chỉnh Ngưỡng trên Tập Kiểm Định Đích — CASIA-FASD → OULU-NPU P1 Dev (900v) → Test (600v, `DONE / LOCKED`)
Nguồn: [c2o_calibrated_metrics.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/outputs/cross_dataset_c2o_calibrated_20261129/c2o_calibrated_metrics.json) (`c2o-cal-1795904451995964248`, GPU NVIDIA A100-SXM4-80GB, `175,93s` inference Dev).
- **Quy tắc chống rò rỉ (`protocol_note`):** Giữ nguyên trọng số mô hình CASIA-FASD và điểm Test NB-2 khóa (`600` video). Chỉ chạy forward trên **900 video OULU-NPU P1 Dev** (tách biệt chủ thể với Test; `val_manifest_sha256 = cb749e10d8547e5e2dd6715250e359993da7b0d32df76013edd9a9acaa32df6d`), chọn ngưỡng gần EER trên Dev rồi áp đúng 1 lần lên 600 video Test. **Đây là Target-Dev Threshold Calibration, KHÔNG phải pure zero-shot; ROC AUC giữ nguyên hoàn toàn** vì thứ tự xếp hạng không đổi theo ngưỡng.

| Mô hình / Tổng hợp | Ngưỡng nguồn → Ngưỡng Dev đích | Trước hiệu chỉnh (`Zero-Shot`) `ACER_max` / `pooled` | Sau hiệu chỉnh (`Target-Dev`) `APCER_max` / `BPCER` | Sau hiệu chỉnh `ACER_max` / `pooled` | Chênh lệch (`Sau − Trước`) `ACER_max` / `pooled` | Test AUC (Bất biến) |
|---|---|---:|---:|---:|---:|---:|
| **`E1_43`** | `0,2651 → 0,3205` | `41,88%` / `40,21%` | `61,67%` / `21,67%` | `41,67%` / `36,04%` | `−0,21` / `−4,17` đ% | `0,6607` |
| **`E1_44`** | `0,1520 → 0,2989` | `50,00%` / `49,90%` | `69,58%` / `16,67%` | `43,13%` / `35,83%` | `−6,88` / `−14,06` đ% | `0,6686` |
| **`E1_45`** | `0,2399 → 0,2505` | `36,88%` / `33,85%` | `59,58%` / `15,83%` | `37,71%` / `34,06%` | `+0,83` / `+0,21` đ% | `0,7067` |
| **`E3_43`** | `0,3983 → 0,9720` | `48,75%` / `47,60%` | `50,00%` / `26,67%` | `38,33%` / `35,00%` | `−10,42` / `−12,60` đ% | `0,6716` |
| **`E3_44`** | `0,4321 → 0,8864` | `41,88%` / `41,46%` | `53,75%` / `25,83%` | `39,79%` / `36,67%` | `−2,08` / `−4,79` đ% | `0,6680` |
| **`E3_45`** | `0,3898 → 0,2560` | `45,21%` / `41,04%` | `52,92%` / `29,17%` | `41,04%` / `36,88%` | `−4,17` / `−4,17` đ% | `0,6794` |
| **`E4_42`** | `0,4186 → 0,8126` | `50,00%` / `49,69%` | `72,50%` / `20,00%` | `46,25%` / `35,63%` | `−3,75` / `−14,06` đ% | `0,6645` |
| **`E1` TB (`43–45`)** | `—` | `42,92 ± 6,62%` / `41,32 ± 8,08%` | `63,61 ± 5,28%` / `18,06 ± 3,15%` | **`40,83 ± 2,80%`** / **`35,31 ± 1,09%`** | `−2,08 ± 4,18` / `−6,01 ± 7,31` đ% | `0,6787 ± 0,0246` |
| **`E3` TB (`43–45`)** | `—` | `45,28 ± 3,44%` / `43,37 ± 3,67%` | `52,22 ± 1,97%` / `27,22 ± 1,73%` | **`39,72 ± 1,36%`** / **`36,18 ± 1,03%`** | **`−5,56 ± 4,34`** / **`−7,19 ± 4,70` đ%** | `0,6730 ± 0,0058` |

- **Kết luận trung thực:**
  - Hiệu chỉnh ngưỡng trên 900 video Dev miền đích giúp giải quyết hiện tượng lệch ngưỡng cực đoan (`APCER_max` `81–100%`), cải thiện ở `2/3` seed cho `E1` và **`3/3` seed cho `E3`** (`ACER_max` từ `45,28% → 39,72%`, `ACER_pooled` từ `43,37% → 36,18%`), đồng thời thu hẹp độ lệch chuẩn giữa các seed (`1,36%` với `E3`, `2,80%` với `E1`).
  - Tuy nhiên `ACER_max` vẫn quanh **`39,7–40,8%`** (và `AUC` bất biến quanh `0,673–0,679`); hiệu chỉnh ngưỡng hậu kỳ giúp `E3` thấp hơn nhẹ `E1` ở `2/3` seed (`Δ ACER_max = −1,11 ± 3,85 đ%`, `Δ ACER_pooled = +0,87 ± 1,93 đ%`). Kết quả này cho thấy điều chỉnh ngưỡng trên tập kiểm định đích không giải quyết được toàn bộ suy giảm chéo bộ dữ liệu (`AUC` vẫn bất biến quanh `0,673–0,679` và `ACER_max` quanh `39,7–40,8%`). Khác biệt quy trình cắt ảnh (`112×112` so với `YuNet + eyes`) chỉ được ghi nhận là một khác biệt thiết lập song hành, không khẳng định là nguyên nhân trực tiếp khi chưa có thực nghiệm đối chứng cô lập.

### 5.7. Webcam CPU Probe (Lịch sử thô — đã loại khỏi Paper, Báo cáo & Slide)
Nguồn: [EXPERIMENT_REGISTRY.csv](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/docs/research/EXPERIMENT_REGISTRY.csv) (`round7-webcam-e3-seed43`). Đã loại bỏ hoàn toàn khỏi Paper IEEE, Báo cáo cuối kỳ DUT và Slide bảo vệ vì hội đồng phản biện không yêu cầu hạng mục webcam và người dùng đã chốt gỡ khỏi bộ hồ sơ bảo vệ; giữ bản ghi lịch sử thuần túy trong `reports/round7/WEBCAM_RESULTS.json`.

---

## 6. Ma Trận Công Bằng & Nguyên Tắc So Sánh Phần Cứng / GPU

### 6.1. Tuyên bố ĐƯỢC PHÉP vs Tuyên bố CẤM

| Chủ đề | ĐƯỢC PHÉP nói | CẤM viết / nói |
|---|---|---|
| **Kết quả CASIA 3-seed** | `E3` đạt ACER `3,70 ± 0,64%` so với `E1` `4,32 ± 2,16%` (`−0,62 ± 2,69` đ%, thắng 2/3 seed; tồn tại confound `budget / wd`). | *"E3 vượt trội nhất quán mọi seed trên CASIA."* |
| **Kết quả OULU P1 Nhánh B** | Qua 3 seed `43–45` đối chứng cân bằng 3.000 steps & `wd=5e-5`, `E3_JOINT_BCE` đạt ACER_max `10,42 ± 3,69%` so với `13,06 ± 1,48%` của `E1_CONTINUE` (`Δ = −2,64 ± 4,88` đ%, thắng `2/3` seed và tăng `AUC` ở `3/3` seed từ `0,9606` lên `0,9754`; seed 44 đảo dấu do lệch ngưỡng làm tăng BPCER). | *"CDCN bị thay hoàn toàn trên OULU-NPU"*, *"đây là transfer cross-dataset CASIA → OULU"*, hoặc *"E3 thắng mọi seed không ngoại lệ"*. |
| **OULU P1 Protocol 1** | **Intra-dataset cross-session** (Train/Dev ở Session 1–2; Test ở Session 3 với 20 chủ thể tách biệt). | *"Cross-dataset benchmark"* cho kết quả nội miền OULU-NPU. |
| **Chéo bộ dữ liệu `CASIA → OULU P1` (`NB-2` & Hiệu chỉnh Dev)** | Báo cáo cả `AUC / EER` lẫn `APCER_max / BPCER / ACER_max` tại ngưỡng nguồn khóa (zero-shot) và sau hiệu chỉnh ngưỡng trên 900 video Dev đích (`Target-Dev Calibration`, không sửa trọng số); nêu rõ điều chỉnh ngưỡng giúp giảm lệch cực đoan nhưng `ACER_max` vẫn quanh `39,7–40,8%` (`AUC` bất biến `0,673–0,679`), ghi nhận khác biệt crop (`112×112` vs `YuNet + eyes`) là khác biệt thiết lập song hành, và kết luận trung thực `E3` không vượt `E1` về tách lớp `AUC`. | Gộp kết quả cross-dataset vào cùng bảng xếp hạng nội miền; gọi Target-Dev Threshold Calibration là pure zero-shot; hoặc khẳng định khác biệt quy trình cắt ảnh là nguyên nhân trực tiếp khi chưa có thực nghiệm đối chứng cô lập. |
| **Nhánh C Epoch 200** | Trên tập **Dev (900v)**, ACER đạt `0,5556%`; trên **Test khóa (600v, `score > 0,002553`)**, đạt `ACER_pooled = 2,7083%`, `ACER_max = 2,9167%`, `AUC = 0,9990625` (`VERIFIED`). | **Tuyệt đối cấm** đem `0,5556%` Dev so sánh với **`1,0%` Test ACER** của CDCN CVPR 2020 hoặc dùng kết quả Test để chọn lại checkpoint/ngưỡng. |
| **Chi phí suy luận** | Forward pass GPU A100 FP32 `batch=1`: `+0,0471 ms` p50 (`+0,7961%`) với `+1.265` tham số (`+0,0563%`). | *"Hệ thống realtime 168 FPS trên máy người dùng"* hoặc *"đạt tốc độ web/webcam 6 ms"*. |
| **Gộp 3 nhánh** | Trình bày 3 bảng độc lập tương ứng với 3 nhánh A, B, C kèm chú thích khác biệt giao thức. | Gộp `2,78%` CASIA, `7,08%` OULU 3DDFA và `6,67%` OULU PRNet vào chung 1 bảng xếp hạng. |
| **Ep 250 / Ep 300 L4** | Chỉ nêu sự kiện quan sát được: ep 250/300 & ep 303 dừng ghi nhận trong log, không vượt ep 200, chưa xác minh được thư mục riêng trên `G:\My Drive`. | Tự suy đoán lỗi đồng bộ phần mềm/FUSE khi chưa có log kiểm tra cụ thể. |

### 6.2. Nguyên tắc so sánh phần cứng / GPU (tham khảo tổng hợp nghiên cứu)
- **Không bắt buộc cùng 1 GPU** cho các phép đo **độ chính xác (`APCER`, `BPCER`, `ACER`, `EER`, `AUC`)** khi chuyển `A100-80GB → L4 24GB` giữa mốc Ep 100 và continuation Ep 101–303, miễn là minh bạch phần cứng/precision (`FP32`) và chỉ so sánh Test khóa trên bộ 600 video chuẩn.
- **Bắt buộc cùng 1 GPU & runtime** khi so sánh trực tiếp **độ trễ suy luận (`latency`), thông lượng (`FPS`), thời gian huấn luyện, và bộ nhớ VRAM** — nguyên tắc này đã được tuân thủ tuyệt đối trong `ROUND_6_COST_RESULTS_2026-10-22.json` (`1` A100-40GB, tắt TF32, hoán vị 6 thứ tự).

---

## 7. Ma Trận Góp Ý Phản Biện DG56 (Lần 1 `19/10` & Lần 2 `29/10`)

| Đợt | Trọng tâm góp ý / câu hỏi hội đồng | Bằng chứng & Hướng trả lời chuẩn hóa | Trạng thái |
|---|---|---|---|
| **Lần 1 (`19/10/2026`)** | 1. Tái lập CDCN gốc so với paper (`1,0%` OULU P1 vs kết quả nhóm).<br>2. Định nghĩa `APCER`, tách biệt Dev/Test, độ tin cậy 1 seed `E3`.<br>3. Đề xuất CASIA 5-fold CV. | - Phân tách rõ Nhánh A (CASIA/3DDFA V2), Nhánh B (OULU P1/3DDFA V2), Nhánh C (OULU P1/PRNet+MTCNN Ep 100 Test = `6,67%` pooled / `7,29%` max).<br>- Giải trình minh bạch `sum/sum` trong code gốc vs `mean` trong paper.<br>- Đóng góp tái lập 3 seed `43–45` & Bootstrap 20.000 lượt trên 30 chủ thể.<br>- **CASIA 5-fold:** Nhóm quyết định tạm hoãn thực nghiệm 5-fold trên CASIA-FASD; ghi nhận OULU-NPU P1 (Dev `900` video / `180` video Live, gấp 15 lần CASIA Val) **không thay thế** kiểm chứng 5-fold trên CASIA-FASD, nhưng ưu tiên hoàn thiện đánh giá trên bộ dữ liệu có giao thức tách phiên chuẩn và mẫu kiểm định lớn hơn là phù hợp hơn với mục tiêu trọng tâm hiện tại. | Tách thành **01 bản Giải trình độc lập `19/10`** |
| **Lần 2 (`29/10/2026`)** | 1. Đồng bộ ngân sách huấn luyện (`budget`) & `weight_decay` giữa `E1` và `E3`; đánh giá chéo bộ dữ liệu / đa seed OULU-NPU.<br>2. Thực hiện 5-fold CV trên CASIA-FASD.<br>3. Giải trình `DG61`: *"Paper.docx trong thư mục CV ST4 Nhóm 10 (DG61) là bản sao của bài này"*. | - **Kỹ thuật OULU-NPU P1 3-seed (`NB-4`, `DONE / LOCKED`):** Dẫn trực tiếp **Nhánh B OULU-NPU P1** qua đủ 3 seed `43–45` (cùng init `E1_INIT`, cùng `3.000` updates, `lr=1e-4`, `wd=5e-5`): `E1_CONTINUE` đạt `13,06 ± 1,48%` (`AUC 0,9606 ± 0,0063`) và `E3_JOINT_BCE` đạt `10,42 ± 3,69%` (`AUC 0,9754 ± 0,0124`; `Δ = −2,64 ± 4,88` đ%, thắng `2/3` seed và tăng `AUC` ở cả `3/3` seed).<br>- **Chéo bộ dữ liệu (`CASIA → OULU-NPU P1 Test`, 600v, `NB-2` + Hiệu chỉnh ngưỡng Dev đích `900v`):** Ở zero-shot thuần (`NB-2`), `E1` đạt `AUC 0,6787 ± 0,0246` (`EER 36,53%`, `ACER_max 42,92%`) vs `E3` `AUC 0,6730 ± 0,0058` (`EER 37,26%`, `ACER_max 45,28%`), `E3` không vượt `E1`. Khi hiệu chỉnh ngưỡng trên 900 video Dev đích (không sửa trọng số, không phải pure zero-shot), `ACER_max` giảm còn `40,83 ± 2,80%` (`E1`) và `39,72 ± 1,36%` (`E3`), nhưng `AUC` giữ nguyên (`0,673–0,679`), cho thấy điều chỉnh ngưỡng không giải quyết được toàn bộ suy giảm chéo bộ dữ liệu; khác biệt crop (`112×112` vs `YuNet + eyes`) chỉ được ghi nhận là khác biệt thiết lập song hành, chưa khẳng định là nguyên nhân trực tiếp khi chưa có đối chứng.<br>- **CASIA 5-fold:** Tạm hoãn với cùng lập luận khoa học như Lần 1 (OULU-NPU P1 không thay thế 5-fold trên CASIA-FASD, nhưng việc ưu tiên kiểm chứng độ ổn định trên OULU-NPU với tập Dev `900` video / `180` video Live giúp giải quyết mục tiêu trọng tâm hiện tại thiết thực hơn).<br>- **`DG61` (3–4 câu điềm tĩnh, khách quan):** Xác nhận bản thảo gốc do Nhóm 01 khởi tạo và phát triển xuyên suốt trong lịch sử Git tháng 09–10/2026 kèm dấu vết mã băm SHA-256 của cấu hình và báo cáo kiểm toán; mọi nội dung chuyên môn và số liệu thực nghiệm trong bài được nhóm trực tiếp triển khai và sẵn sàng giải trình trước hội đồng; không sa đà suy đoán hoặc tranh luận về nhóm khác. | Tách thành **01 bản Giải trình độc lập `29/10`** |

---

## 8. Checklist Hồ Sơ Bảo Vệ `29/11/2026`, Cấu Trúc 6 Thư Mục Drive & Nguyên Tắc Repo Tinh Gọn

### 8.1. Checklist sản phẩm nộp & khóa kiểm soát (`AGENTS.md` Rule 6)
- [ ] **1. Báo cáo cuối kỳ DUT (`Report_Final`):** Đúng template DUT, phần nội dung chính `<= 50` trang (Ch1 `<= 15`, Ch2 `<= 25`, Ch3 `<= 20`), bảng đóng góp 2 thành viên có minh chứng Git/tài liệu, đã xóa sạch bôi vàng `#FFF3C4`, đường dẫn nội bộ Drive/Colab, mã băm SHA-256, run ID nội bộ và câu nhật ký AI (`notes/Quy_tac_chuan_hoa_van_phong_va_loc_nhat_ky_AI.md`).
- [ ] **2. Paper IEEE & 02 Bản Giải trình độc lập (`Paper & Giải trình`):** 01 Paper IEEE 2 cột *(nền `Paper_Deep_PAD_DG56.docx` đã chốt)* + 01 Giải trình `19/10` + 01 Giải trình `29/10` (có mục `DG61` 3–4 câu).
- [ ] **3. Bản in PDF gộp (`In_Bao_ve.pdf`):** Báo cáo cuối kỳ trước + Paper ở cuối, **không bìa gương**. *(Chỉ xuất sau khi người dùng duyệt nội dung).*
- [ ] **4. Slide bảo vệ DUT (`Slide`):** Giữ bản `Deep-PAD - Nhóm 01 - Bảo vệ.pptx` (template DUT), `Bao_cao_DeepFace_PAD_Khong_HTML.pptx` (tiến độ Lượt 5), và `artifacts/presentations/DeepFace_PAD_Bao_cao_03-10-2026.pptx`; bản xuất lại PPTX phải cập nhật số Ep 200 Test sau khi người dùng duyệt nội dung.
- [ ] **5. `Paper Tham khảo`**, **`Source Code`**, **`Dataset & Hướng dẫn`**: Kiểm đủ 6 thư mục trên Drive Nhóm 01.

### 8.2. Nguyên tắc tổ chức repository tinh gọn (tham khảo quy chuẩn 3 lớp)
Tham khảo mô hình tối giản 3 lớp cho dự án nghiên cứu đang hoàn thiện — **tận dụng cấu trúc sẵn có, không tạo tệp mẫu trùng lặp**:
1. **Lớp Điều phối (`Root`):** `AGENTS.md` (quy tắc agent) + `README.md` (tóm tắt ngắn gọn, điều hướng).
2. **Lớp Sự thật chuẩn hóa (`docs/research/`):** Chỉ giữ **`SOURCE_OF_TRUTH.md` + `SOURCE_OF_TRUTH.json`** làm đầu mối số liệu & kết luận chuẩn duy nhất (kèm `tests/test_source_of_truth.py` bảo vệ tự động).
3. **Lớp Thực thi & Bằng chứng (`src/`, `configs/`, `scripts/`, `tests/`, `notebooks/`, `reports/`, `evidence/`):** Gom/chuyển các bản nháp lỗi, bản trùng, file preview/render cũ sang `D:\DeepFace-PAD-Quarantine\...` có đối chiếu SHA-256 trước/sau, bảo toàn **100%** chứng cứ thực nghiệm đã khóa.

---

## 9. Bản Đồ Bằng Chứng Gốc, Mã Băm SHA-256 & Quy Trình Cập Nhật Ep 200 Test

### 9.1. Khóa chứng cứ Repo & Epoch 200
- Round 5 Seed 42: `reports/ROUND_5_TEST_RESULTS_2026-10-16.json` (`source_commit`: `525c80889106c06525f5b758e8725c8ac9cee856`)
- Round 6 3-Seed: `reports/ROUND_6_RESULTS_2026-10-22.json` (`freeze_sha256`: `1a669e3878c561abfcd245a12eb2d4d8edb434af1a8854aecc1bcdd89a0e43a1`)
- Round 6 A100 Cost: `reports/ROUND_6_COST_RESULTS_2026-10-22.json` (`results_sha256`: `500a7a1a5a789e4de17326fd7b5b4aa3a3da29f031d3c64aa156ae56347a78f4`)
- Cluster Bootstrap 20.000x: `reports/defense_20261115/KHOANG_BOOTSTRAP.json` (`rng_seed`: `20261113`, `replicates`: `20000`)
- Branch C Ep 100 Audit: `outputs/oulu_prnet_p1_20261122/audit/audit.json` (`test_metrics.json` sha256: `aabf8668c95c6e85fbe47c3a77f4a5589c93236c819f18850309062d263be490`)
- **Branch C Ep 200 Locked Test (`attempt-1795853596942624587`, `VERIFIED`):**
  - Notebook chạy Colab GPU: [Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb)
  - Cache Test read-only (600/600 ZIPs): `G:/My Drive/face-pad/cdcn-prnet-train-pilot-p1/test-cache/0b7b46e9586477eb911e`
  - `checkpoint.pt` SHA-256: `cd909ab81d348daf2b4b972f2f11dc5c0cd4ba7053ff68fb8a2c72d754483903`
  - `pilot_result.json` SHA-256: `574098fe9e3f31d90fde1931ee656944d333cb0022185b50dd2ed31973be3ff8`
  - `assets_manifest_sha256`: `5fb7ca14a195e4fd6347475574519e4f1c59f79fda5890b9ee833a1586a4357d`
  - `protocol_sha256`: `efb3ada89450c8c1d447fa947c68d164e4e73001e24d06afbb16034f0da73d6d`
  - `threshold_from_dev`: `0.0025530895218253136`
  - Đầu ra Drive (`1795891049402413932`): `G:/My Drive/face-pad-lab/cdcn-prnet-train-pilot-p1/locked-test-p1/epoch-0200-attempt-1795853596942624587/1795891049402413932/test/test_metrics.json`
  - Bản sao đối chiếu cục bộ: `outputs/oulu_prnet_p1_ep200_20261129/test_metrics.json` (`test_scores.csv` SHA-256: `1add241362b69cf1b79952630490e5f314942f26b2f73663fa211f9fdf2de285`; `test_assets_manifest_sha256`: `3039bbbc4add68ede678ca6c7099d1c034462f390f305ba9dac312d40e07fa6f`)
- **Cross-Dataset Zero-Shot `CASIA → OULU-NPU P1 Test` (`c2o-1795897765479548222`, `DONE / LOCKED`):**
  - Notebook chạy Colab GPU: [Face_PAD_CrossDataset_CASIA_to_OULU_P1_Eval.ipynb](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/notebooks/Face_PAD_CrossDataset_CASIA_to_OULU_P1_Eval.ipynb)
  - `test_manifest_sha256`: `0a514b83c5e58465d767c597d9098282e829202d177ba37612c92cf0de71cb34`
  - Nguồn Drive & bản sao đối chiếu cục bộ: `G:/My Drive/face-pad-lab/cross-dataset-c2o/c2o-1795897765479548222/c2o_metrics.json` → `outputs/cross_dataset_c2o_20261129/c2o_metrics.json` (kèm `c2o_summary.csv` và 7 tệp `scores/*.csv` đã kiểm SHA-256)
- **Cross-Dataset Target-Dev Threshold Calibration (`c2o-cal-1795904451995964248`, `DONE / LOCKED`):**
  - Notebook chạy Colab GPU: [Face_PAD_CrossDataset_CASIA_to_OULU_P1_Threshold_Calibration.ipynb](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/notebooks/Face_PAD_CrossDataset_CASIA_to_OULU_P1_Threshold_Calibration.ipynb)
  - `val_manifest_sha256`: `cb749e10d8547e5e2dd6715250e359993da7b0d32df76013edd9a9acaa32df6d`
  - Nguồn Drive & bản sao đối chiếu cục bộ: `G:/My Drive/face-pad-lab/cross-dataset-c2o-calibrated/c2o-cal-1795904451995964248/c2o_calibrated_metrics.json` → `outputs/cross_dataset_c2o_calibrated_20261129/c2o_calibrated_metrics.json` (kèm `c2o_calibrated_summary.csv` và 7 tệp `dev_scores/*.csv` đã kiểm SHA-256)
- **OULU-NPU P1 / 3DDFA V2 Multi-Seed (`NB-4`, `DONE / LOCKED`, seeds `44 & 45`):**
  - Notebook chạy Colab GPU BF16: [Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/notebooks/Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb)
  - Seed 44 (L4 BF16): `G:/My Drive/face-pad-lab/oulu-fast-p1/cdcn-pair-p1/seed44-1795897684814563755` (`E1 11,46%` vs `E3 14,38%`)
  - Seed 45 (A100 BF16): `G:/My Drive/face-pad-lab/oulu-fast-p1/cdcn-pair-p1/seed45-1795900468748215302` (`E1 14,38%` vs `E3 9,79%`)
  - Bản tổng hợp 3 seed (`43–45`) & bản sao SHA-256 cục bộ: [multiseed_summary.json](file:///c:/Users/LAPTOP%20T&T/VIOLETTA/Documents/DeepFace-PAD/outputs/oulu_pair_multiseed_20261129/multiseed_summary.json)

### 9.2. Trạng thái hoàn tất cập nhật Ep 200 Test (`VERIFIED`)
1. Đã tải và xác minh `test_metrics.json`, `test_scores.csv` và `test_lock.json` từ Drive (`1795891049402413932`), tính lại khớp 600/600 video và SHA-256 `1add241362b69cf1b79952630490e5f314942f26b2f73663fa211f9fdf2de285`.
2. Đã cập nhật `branches.branch_c_oulu_prnet.locked_test_ep200` trong `SOURCE_OF_TRUTH.json` sang `"VERIFIED"` và đồng bộ Bảng Mục 5.4 trong `SOURCE_OF_TRUTH.md`.
3. Chạy `pytest tests/test_source_of_truth.py` và hoàn thiện bộ hồ sơ Giai đoạn B chờ người dùng duyệt nội dung trước khi xuất `.pdf`/`.pptx`.
