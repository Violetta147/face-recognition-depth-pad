# DeepFace-PAD

Nghiên cứu phát hiện tấn công trình diện khuôn mặt (Face PAD) trên ảnh/video
RGB, dùng giám sát giả độ sâu và mạng CDCN. Nhóm kiểm tra khả năng đọc score
bằng đầu phân loại nhẹ so với cách đọc điểm độ sâu.

## Bắt đầu tại đây

1. [Trạng thái nghiên cứu, triển khai và những điểm còn mở](docs/research/STATE.md).
2. [Danh mục thực nghiệm và nguồn bằng chứng](docs/research/EXPERIMENT_REGISTRY.csv).
3. [Cài đặt](docs/SETUP.md) và [dữ liệu ngoài Git](docs/DATA_ASSETS.md).

## Chạy và kiểm thử

- [Runner PRNet đối chứng mới](docs/PRNET_NEW_BRANCH_IMPLEMENTATION.md):
  mặc định chỉ preflight; chưa có ngân sách mới được duyệt để tự chạy train.
- [Continuation L4 đã hợp nhất](docs/OULU_NPU_LAB_L4.md).
- [Notebook continuation A100](notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev.ipynb).
- [Kết quả PRNet epoch 100 và giới hạn đối chiếu paper](docs/results/OULU_P1_CDCN_PRNET_20261118.md).

Giữ nguyên code và bằng chứng lịch sử. Không dùng kết quả Test để đổi checkpoint,
ngưỡng hoặc phương pháp rồi báo lại như một phép đánh giá chưa từng quan sát.
Fixture kiểm thử không phải kết quả benchmark.

## Cấu trúc làm việc

| Thư mục | Nội dung |
| --- | --- |
| src, scripts | Mã mô hình, chuẩn bị dữ liệu, train và đánh giá |
| configs, notebooks | Cấu hình và cách chạy; Executed lưu bằng chứng lịch sử |
| tests | Kiểm thử triển khai |
| docs/research | Điểm đọc duy nhất cho trạng thái, registry và phản biện |
| artifacts, evidence, data | Bằng chứng có chọn lọc và manifest; không xóa theo tên |
| reports, outputs | Tài liệu và sản phẩm lịch sử còn được tham chiếu |
| references | Tài liệu tham khảo |

Repo đang được tinh gọn; chưa hoàn tất việc hợp nhất thông tin. Đã chuyển
95 bản sao kết quả sang D:\DeepFace-PAD-Quarantine sau khi kiểm SHA-256,
giữ nguồn chuẩn tại evidence/face-pad/runs. Lab và Final-Workspace hiện
vẫn ở đường dẫn C ban đầu. Xem [nhật ký hợp nhất](docs/REPO_CONSOLIDATION.md)
và [vị trí bằng chứng](docs/EVIDENCE_LAYOUT.md).
Không tạo slide, report hoặc paper mới cho đến khi nghiên cứu sẵn sàng.
