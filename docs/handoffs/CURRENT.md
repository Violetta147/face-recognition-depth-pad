# Bàn giao hiện tại — DeepFace-PAD

- **Nguồn sự thật duy nhất (SSOT):** Đọc [SOURCE_OF_TRUTH.md](../research/SOURCE_OF_TRUTH.md) và [SOURCE_OF_TRUTH.json](../research/SOURCE_OF_TRUTH.json) (được kiểm chứng tự động qua `tests/test_source_of_truth.py`).

## Trạng thái hiện tại (29/11/2026)

1. **Đã hoàn tất Giai đoạn A (tinh gọn repository 3 lớp tối giản):**
   - Các phần dư đã được chuyển kiểm **SHA-256 100%** sang `D:\DeepFace-PAD-Quarantine\consolidate-20261129-phaseA\`, giữ nguyên 100% bằng chứng chuẩn và 21 mục Git đang dở sẵn.
   - Ba thư mục nguồn bảo vệ cũ đã nằm tại `D:\DeepFace-PAD-Quarantine\goi-nguon-sau-hop-nhat-20261129-000257`.

2. **Đã xác minh & khóa kết quả Locked Test Epoch 200 (Branch C — OULU-NPU P1 / PRNet + `mtcnn`):**
   - Kiểm chứng trực tiếp `test_metrics.json` & `test_scores.csv` (`600` video, ngưỡng Dev `0,002553`, quy tắc `score > ngưỡng`) tại `outputs/oulu_prnet_p1_ep200_20261129/`:
     - `APCER_pooled = 0,4167%` (`2/480`: print `2/240 = 0,8333%`, replay `0/240 = 0,0000%`), `BPCER = 5,0000%` (`6/120`), **`ACER_pooled = 2,7083%`**, **`ACER_max = 2,9167%`**, **`Test AUC = 0,9990625`**.

3. **Đang triển khai Giai đoạn B (Chờ duyệt nội dung trước khi xuất `.pdf`/`.pptx`):**
   - Nền Paper đã chốt: `Paper_Deep_PAD_DG56.docx` (cùng 7 tinh chỉnh DG56 có chỉnh mục IV.A, xóa bôi vàng `#FFF3C4`, lọc nhật ký AI, bổ sung Nhánh B & Nhánh C Ep 100/Ep 200 theo phong cách Plain Language).
   - Quy tắc bắt buộc (`AGENTS.md` Rule 6): Không xuất `.pdf` hay `.pptx` trước khi người dùng duyệt nội dung tương ứng.
