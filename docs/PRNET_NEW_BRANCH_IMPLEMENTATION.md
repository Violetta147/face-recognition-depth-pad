# Triển khai nhánh đối chứng PRNet mới

Phạm vi đã duyệt: dùng bộ nạp dữ liệu PRNet cho các nhánh mới, hỗ trợ định
dạng checkpoint, dùng evaluator OULU đã thống nhất, hỗ trợ các giai đoạn
và trạng thái phục hồi. Chưa phê duyệt thêm ngân sách huấn luyện.

## Trạng thái triển khai

- Đã hỗ trợ khởi tạo trọng số trong `load_initial_weights` từ state_dict
  trực tiếp (`checkpoint.pt` PRNet) hoặc dictionary có trường `model`.
  Các tensor backbone, gồm trạng thái BatchNorm, được giữ nguyên; đầu phân
  loại mới giữ khởi tạo của nó. Trọng số thiếu hoặc metadata giả trọng số
  phải bị từ chối.
- Đây là khởi tạo trọng số, không khôi phục optimizer, scheduler hoặc RNG.
  Đường tiếp tục lịch sử vẫn dùng `resume.pt` và bộ đọc phục hồi riêng.
- Chưa ghép bộ nạp PRNet, evaluator mới và phục hồi theo giai đoạn thành
  runner mới. Không sử dụng trainer chung nguyên trạng cho dữ liệu PRNet:
  cách lấy mẫu, crop và chuẩn hóa target của hai bộ nạp khác nhau.
- Chưa chạy huấn luyện hoặc Test mới; chưa thay notebook lịch sử hay ngân
  sách baseline 1.300 epoch. Không tạo slide, report hoặc paper.

Kiểm thử định dạng trọng số: `python -m pytest tests/test_prnet_weight_initialization.py`.
