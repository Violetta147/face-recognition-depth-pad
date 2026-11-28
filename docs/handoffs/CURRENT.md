# Bàn giao hiện tại — DeepFace-PAD

- **Nguồn sự thật duy nhất (SSOT):** Đọc [SOURCE_OF_TRUTH.md](../research/SOURCE_OF_TRUTH.md) và [SOURCE_OF_TRUTH.json](../research/SOURCE_OF_TRUTH.json) (được kiểm chứng tự động qua `tests/test_source_of_truth.py`).

## Trạng thái sau Giai đoạn A (29/11/2026)

1. **Đã hoàn tất tinh gọn repository theo 3 lớp tối giản:**
   - Toàn bộ phần dư (runtime Marp `node_modules`, bản build/slide HTML cũ, render/QA/preview cũ, runtime dump, hình trùng/preview, ZIP lịch sử, smoke runs, `E1-Lite` vật lý trong `artifacts/`, phiên bản cũ trong `Nhóm 01 hợp nhất`, và các tài liệu trạng thái/handoff trùng lặp) đã được chuyển kiểm **SHA-256 100%** sang `D:\DeepFace-PAD-Quarantine\consolidate-20261129-phaseA\`.
   - Ba thư mục nguồn bảo vệ trước đây (`In`, `Nhom 01`, `Nộp trước bảo vệ`) đã được lưu trữ tại `D:\DeepFace-PAD-Quarantine\goi-nguon-sau-hop-nhat-20261129-000257`, không còn trên ổ C.
   - Bảo toàn 100% bằng chứng chuẩn tại `evidence/face-pad/runs/`, `artifacts/` đã khóa, `reports/*.json`, và 21 mục Git đang dở sẵn (6 staged + 15 untracked).

2. **Trạng thái thực nghiệm & hồ sơ bảo vệ (Chờ bước sang Giai đoạn B):**
   - **Colab Locked Test Epoch 200** (`notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb`, `attempt-1795853596942624587`): đang chờ kết quả `test_metrics.json` & `test_scores.csv` mới từ `G:\My Drive\face-pad-lab\cdcn-prnet-train-pilot-p1\locked-test-p1\epoch-0200-attempt-1795853596942624587\`.
   - **Chọn bản Paper IEEE gốc:** chờ người dùng xác nhận chọn bản nào làm nền biên tập (`outputs/defense_20261115/Nhóm 01 hợp nhất/Paper & Giải trình/Paper_Deep_PAD_DG56.docx` vs `reports/round8_documents_20261023/Nhom1_Paper_CDCN_IEEE_VI_20261023.docx` vs `reports/paper_round5/Nhom1_Paper_CDCN_E0_E4_20261016.docx`).
   - **Rào cản xuất bản (`AGENTS.md` Rule 6):** Không tự xuất `.pdf` hay `.pptx` trước khi người dùng duyệt nội dung tương ứng.
