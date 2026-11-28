# Vị trí bằng chứng sau khi bỏ bản sao

Ngày 28/11/2026, đã đối chiếu SHA-256 và chuyển 95 bản sao (129.794.109 byte)
ra khỏi cây làm việc. Tệp chuẩn giữ tại `evidence/face-pad/runs/<run_id>/`.
Không thay nội dung checkpoint, CSV, config đã chạy, ngưỡng hoặc số liệu.

Ánh xạ từng đường dẫn cũ, đường dẫn chuẩn, số byte và SHA-256 nằm trong
[EVIDENCE_LOCATIONS.json](EVIDENCE_LOCATIONS.json). Đây là danh mục vị trí,
không phải một bộ kết quả mới hoặc phê duyệt thiết kế thực nghiệm.

## Các nhóm đã xử lý

- `artifacts/round5-full-audit-20261016`: chuyển 52 tệp run trùng byte với
  nguồn chuẩn. Giữ nguyên `comparison_freeze.json` và `verification.json`.
- `artifacts/research-audit-20261016/drive-snapshot/runs`: chuyển 43 tệp run
  trùng byte với nguồn chuẩn. Các tệp khác, gồm hồ sơ smoke, vẫn ở nguyên chỗ.
- Giữ tên `best.ckpt` và `best_stage_*.ckpt` trong run chuẩn khi bản khóa
  tham chiếu cả hai. Chưa loại những tên này chỉ vì chúng cùng nội dung.

Các bản chuyển nằm tại
`D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f\archives\duplicate-evidence`,
giữ cấu trúc đường dẫn cũ. Nhật ký hoàn tất ở
`D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f\duplicate-evidence-completed.json`.
Quy trình đã chép toàn bộ, kiểm hash, kiểm lại nguồn và bản chuẩn rồi mới
gỡ các bản dư khỏi C. Không xóa vĩnh viễn bản lưu trữ trên D.

## Truy xuất và kiểm lại

`configs/round6/depth_reference.json` và bản đồ bằng chứng CASIA trỏ tới
nguồn chuẩn. Giá trị hash và nội dung depth snapshot không đổi.
Script kiểm toán full validation cũ đọc initializer E1 từ nguồn chuẩn;
đường output lịch sử của script giữ nguyên. Không chạy script đó trong đợt
dọn này vì nó có thao tác chép từ Drive và ghi lại hồ sơ kiểm toán cũ.

Các đường snapshot trong báo cáo lịch sử ghi nơi thu thập bằng chứng ban
đầu. Dùng danh mục ánh xạ để tìm tệp hiện nay; không viết lại thời điểm,
phương pháp hoặc kết quả của run cũ. Gói source cũ đã xuất vẫn là bản lịch sử.

Kiểm tra chỉ đọc, không train hoặc inference:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location).Path 'src'
python -m pytest tests/test_evidence_locations.py tests/test_round6.py -q
```

Các phép kiểm so hash tệp chuẩn với danh mục di chuyển, hash checkpoint và
metadata với bản khóa Lượt 5, depth snapshot với reference Lượt 6 và đường
CSV validation trong bản đồ bằng chứng. Chúng không chứng minh lại chất
lượng mô hình hoặc thay thế kiểm toán khoa học.
