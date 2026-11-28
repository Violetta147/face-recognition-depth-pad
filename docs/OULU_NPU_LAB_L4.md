# Hướng dẫn chạy tiếp OULU-NPU CDCN–PRNet trên Colab GPU L4 (Lab cô lập)

Notebook continuation L4 đã được hợp nhất vào repo DeepFace-PAD:
- **Notebook:** `notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev_Lab_L4.ipynb`
- **File local:** [notebook L4](../notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev_Lab_L4.ipynb). Có thể tải file này lên Colab. Liên kết GitHub của repo chính chỉ dùng sau khi thay đổi hợp nhất đã được push.

## Cô lập dữ liệu & Google Drive

| Thành phần | Đường dẫn | Chế độ |
| --- | --- | --- |
| Dataset & Protocol gốc | `/content/drive/MyDrive/face-pad/datasets/OULU-NPU` | **Chỉ đọc** |
| Cache 36.000 khung (`2ad5513b906345a4a471`) | `/content/drive/MyDrive/face-pad/cdcn-prnet-train-pilot-p1/full-cache/2ad5513b906345a4a471` | **Chỉ đọc** (`readonly-restore`, chặn ghi ngược) |
| Checkpoint epoch 100 (`resume.pt`) | `/content/drive/MyDrive/face-pad/cdcn-prnet-train-pilot-p1/full-runs/1794972293512067663/train-1794973542248985819` | **Chỉ đọc** |
| Logs & source bundle Lab | `/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/dev-continuation-logs` | **Ghi cô lập** |
| Kết quả smoke test & mode đã kiểm | `/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/l4-smoke` | **Ghi cô lập** |
| Checkpoint 5 epoch & Dev 50 epoch (`100 → 1300`) | `/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/dev-continuation-p1/from100-seed43-to1300-every50` | **Ghi cô lập** |

## Quy trình chạy tối thiểu

1. Chọn runtime **GPU L4** trên Google Colab.
2. **Lần đầu:** Chạy lần lượt **Cell 1 → 2 → 3 → 4**.
   - Cell 4 tự kiểm tra bước 1 (`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,max_split_size_mb:128` với `batch=56, FP32`), tự động chuyển sang Phương án 1A (`Activation Checkpointing` bảo toàn `BatchNorm2d`) kèm kiểm chứng tương đương số học nếu gặp OOM, rồi chạy smoke test 2 epoch (`100 → 102`) + chấm Dev để đo VRAM, giây/epoch và ước tính CU.
   - Xác nhận dòng **`L4_SMOKE_PASS`** trước khi chạy dài.
3. **Huấn luyện chính thức:** Chạy **Cell 5** để tiếp tục từ `resume.pt` epoch 100 tới tổng `1.300` epoch (chấm Dev mỗi `50` epoch, lưu `resume.pt` mỗi `5` epoch).
4. **Dừng / Nối phiên Colab:** Chờ dòng `RECOVERY_CHECKPOINT` rồi dừng Cell 5. Khi mở runtime mới, chạy **Cell 1 → 2 → 3 → 5** — notebook tự nạp `latest_verified_mode.json` và khôi phục từ mốc `resume.pt` mới nhất trong thư mục Lab.
# Hợp nhất workspace ngày 28/11/2026

Code và notebook L4 bên dưới đã được nhập vào repo chính DeepFace-PAD từ
commit Lab `8752f2b`. Lịch sử nguồn giữ ở ref
`refs/archive/lab-before-consolidation-20261128`. Đường Drive `face-pad-lab`
vẫn giữ nguyên để phục hồi đúng các lượt đã chạy; tên đường dữ liệu này
không yêu cầu duy trì một repo local Lab thứ hai. Không đổi scoring,
hyperparameter hoặc trạng thái phục hồi trong bước hợp nhất này.

## Chấm Locked Test cho Checkpoint Epoch 200

- **Notebook:** `notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb` (build từ `scripts/build_cdcn_prnet_locked_test_ep200_colab.py`, chạy qua `scripts/cdcn_prnet_locked_test_ep200.py`).
- **Đầu vào chỉ đọc:** checkpoint `epoch-0200/attempt-1795853596942624587/checkpoint.pt` (SHA-256 `cd909ab81d348daf2b4b972f2f11dc5c0cd4ba7053ff68fb8a2c72d754483903`, ngưỡng Dev `0.0025530895218253136`) và bộ 600 ZIP Test cache `test-cache/0b7b46e9586477eb911e` (`--restore-only`).
- **Đầu ra cô lập:** `/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1/locked-test-p1/epoch-0200-attempt-1795853596942624587/` (`test_scores.csv` và `test_metrics.json` gồm cả `test` pooled và `test_oulu_max_audit` + `AUC`).
- **Cách chạy Colab:** chọn runtime **GPU** (T4/L4/A100) và chạy tuần tự **Cell 1 → 2 → 3 → 4** trong một lượt (~5–8 phút).

