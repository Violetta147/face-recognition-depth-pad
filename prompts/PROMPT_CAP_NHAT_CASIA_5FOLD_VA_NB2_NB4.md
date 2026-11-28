# Prompt Cập Nhật Quyết Định Tạm Hoãn CASIA 5-Fold & Nạp Kết Quả NB-2 / NB-4

> Gửi cho session đang giữ **Giai đoạn B** (`outputs/defense_20261129_final/`) để cập nhật đồng bộ trước khi người dùng duyệt xuất `.pdf` / `.pptx`.

---

## 1. Cập nhật ngay lập tức (KHÔNG cần chờ Colab) — Quyết định tạm hoãn CASIA 5-Fold (Plain Language)

Cập nhật mục **CASIA 5-Fold** trong `docs/research/SOURCE_OF_TRUTH.md`, Báo cáo cuối kỳ, Paper IEEE và **02 bản Giải trình độc lập (`19/10` & `29/10`)** theo đúng lập luận khoa học sau (**không dùng lý do thiếu thời gian làm lý do khoa học chính**):

> **Nội dung chuẩn để dùng trực tiếp (Plain Language):**
> Nhóm quyết định tạm hoãn thực nghiệm 5-fold cross-validation trên CASIA-FASD và giữ trong hướng nghiên cứu tiếp theo. Ban đầu, mục đích của 5-fold là kiểm tra xem kết quả có phụ thuộc vào cách chia tập Validation nhỏ trên CASIA-FASD hay không (mỗi fold 16 chủ thể Train và 4 chủ thể Val, chỉ 12 video Live nên sai thêm 1 video làm BPCER nhảy `8,33` điểm %). Hiện tại, nhóm đã có quyền truy cập và hoàn thành đánh giá trên bộ dữ liệu chính thức **OULU-NPU (Protocol 1)** vốn có giao thức tách phiên chuẩn quy định sẵn và tập Dev lớn hơn nhiều (`900` video với `180` video Live, gấp 15 lần CASIA Val). Nhóm ghi nhận rõ OULU-NPU **không thay thế** cho kiểm chứng 5-fold trên CASIA-FASD, nhưng xét mục tiêu trọng tâm ở giai đoạn hiện tại là kiểm chứng độ ổn định của phương pháp trên bộ dữ liệu có giao thức chuẩn và mẫu kiểm định lớn hơn, việc quay lại chạy 5-fold trên CASIA không còn cấp thiết bằng việc ưu tiên hoàn thiện đánh giá trên OULU-NPU.

Đồng thời bổ sung **Bảng Ma trận Trạng thái Thực nghiệm (`Methods × Seeds × Datasets`)** vào phần mở đầu của `docs/research/SOURCE_OF_TRUTH.md` theo cấu trúc chuẩn: `Nhánh / Phương pháp | Tập dữ liệu | Seed 42 / 43 / 44 / 45 | Kết quả Test chính | Trạng thái`.

---

## 2. Khi người dùng báo NB-2 và/hoặc NB-4 chạy xong trên Colab

Đọc kết quả JSON mới được lưu cô lập trên Google Drive (không đụng `face-pad/`):

1. **NB-2 — Cross-Dataset Zero-Shot `CASIA-FASD → OULU-NPU P1 Test (600v)` (`T4` / `L4`):**
   - Vị trí Drive: `G:\My Drive\face-pad-lab\cross-dataset-c2o\c2o-<timestamp>\c2o_metrics.json` (và `c2o_summary.csv`).
   - Đọc `three_seed_e1_vs_e3` (`E1 vs E3` trên 3 seed `43, 44, 45`), `E4_42`, cùng `protocol_note` nêu rõ khác biệt ảnh crop giữa nguồn CASIA Kaggle (`112×112 → 256×256`) và đích OULU YuNet+eyes (`8 frames/video`).
   - Đưa vào `SOURCE_OF_TRUTH.{md,json}`, Paper, Báo cáo và **Giải trình Review 2 (`RV2-P1` Cross-dataset)**.

2. **NB-4 — OULU-NPU P1 / 3DDFA V2 Đối chứng cân bằng Seed 44 & Seed 45 (`L4` BF16):**
   - Vị trí Drive: `G:\My Drive\face-pad-lab\oulu-fast-p1\cdcn-pair-p1\seed44-<timestamp>\locked-test\{E1_CONTINUE,E3_JOINT_BCE}\test_metrics.json` và `seed45-<timestamp>\locked-test\...`.
   - Tổng hợp cùng **seed 43** đã khóa (`13,33%` vs `7,08%`) thành bảng **3 seed `43–45` (`mean ± SD`, `ddof=1`)** trên cặp đối chứng `3.000` bước & `wd=5e-5`!
   - Đưa vào `SOURCE_OF_TRUTH.{md,json}`, Ma trận Trạng thái, Paper, Báo cáo, Slide 10 và **Giải trình Review 2 (`RV2-P1` `>= 3` seed + `RV2-P3b` đồng bộ budget/wd)**.

3. Chạy lại kiểm tra khóa `tests/test_source_of_truth.py`, QA bản thảo và trình người dùng duyệt nội dung cuối trước khi xuất `.pdf` / `.pptx`.
