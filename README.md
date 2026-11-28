# DeepFace-PAD

Nghiên cứu thực nghiệm phát hiện tấn công giả mạo khuôn mặt (**Face Presentation Attack Detection — Face PAD**) trên ảnh/video RGB, đánh giá tác động của một đầu phân loại nhẹ (`DepthHead`, +1.265 tham số) học trực tiếp trên bản đồ độ sâu `32×32` do CDCN dự đoán so với cách đọc điểm độ sâu truyền thống.

Repository được tổ chức theo cấu trúc **3 lớp tối giản**:

## Lớp 1 — Điều phối (Root)

- [AGENTS.md](AGENTS.md): Quy tắc làm việc, kiểm thử, commit và ranh giới xuất bản (`Rule 6`: chỉ xuất `.pdf`/`.pptx` sau khi người dùng duyệt nội dung).
- [README.md](README.md): Điểm điều hướng chính của repository.

## Lớp 2 — Nguồn Sự Thật Chuẩn Hóa (`docs/research/`)

- [SOURCE_OF_TRUTH.md](docs/research/SOURCE_OF_TRUTH.md) & [SOURCE_OF_TRUTH.json](docs/research/SOURCE_OF_TRUTH.json): Kho số liệu, quyết định khóa cứng và kết luận chuẩn duy nhất cho cả 3 nhánh thực nghiệm (CASIA-FASD/3DDFA V2, OULU-NPU P1/3DDFA V2, OULU-NPU P1/PRNet+MTCNN), được bảo vệ tự động bởi [test_source_of_truth.py](tests/test_source_of_truth.py).
- [EXPERIMENT_REGISTRY.csv](docs/research/EXPERIMENT_REGISTRY.csv) & [REVIEW_RESPONSE_MATRIX.md](docs/research/REVIEW_RESPONSE_MATRIX.md): Danh mục run và ma trận đối chiếu phản biện.
- [CURRENT.md](docs/handoffs/CURRENT.md): Bàn giao trạng thái ngắn gọn hiện hành.

## Lớp 3 — Thực Thi, Cấu Hình & Bằng Chứng

| Thư mục | Vai trò | Tài liệu hướng dẫn |
|---|---|---|
| `src/`, `scripts/`, `configs/` | Mã nguồn mô hình, huấn luyện, đánh giá và cấu hình thực nghiệm | [SETUP.md](docs/SETUP.md) |
| `tests/` | Kiểm thử tự động hóa cho code, pipeline và SSOT | [PRNET_NEW_BRANCH_IMPLEMENTATION.md](docs/PRNET_NEW_BRANCH_IMPLEMENTATION.md) |
| `notebooks/` | Notebook thực nghiệm Colab (gồm bản clean và `*_Executed.ipynb` lịch sử) | [OULU_NPU_LAB_L4.md](docs/OULU_NPU_LAB_L4.md) |
| `evidence/`, `artifacts/` | Checkpoint chuẩn, raw scores, figures, manifests và hash khóa | [DATA_ASSETS.md](docs/DATA_ASSETS.md), [EVIDENCE_LAYOUT.md](docs/EVIDENCE_LAYOUT.md) |
| `reports/`, `outputs/` | Hồ sơ báo cáo, paper, giải trình, slide và các JSON/CSV kiểm toán | [OULU_P1_CDCN_PRNET_20261118.md](docs/results/OULU_P1_CDCN_PRNET_20261118.md) |
| `references/`, `diagrams/` | Bài báo tham khảo và sơ đồ kiến trúc | — |

> [!NOTE]
> Giữ nguyên code và bằng chứng lịch sử; tuyệt đối không dùng kết quả Test để chọn checkpoint hoặc ngưỡng, và không gộp chung 3 nhánh thực nghiệm khác giao thức vào cùng một bảng xếp hạng.
