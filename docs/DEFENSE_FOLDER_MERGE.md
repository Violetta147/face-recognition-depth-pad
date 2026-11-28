# Hợp nhất bộ tài liệu Nhóm 01

Ngày 28/11/2026, người dùng duyệt gom nội dung ba thư mục `In`, `Nhom 01`
và `Nộp trước bảo vệ/Nhóm 01` thành một bộ. Tệp trùng nội dung chỉ giữ một
bản; các phiên bản khác nội dung không bị loại chỉ vì cùng tên.

## Bộ hợp nhất đã kiểm tra

Vị trí: `outputs/defense_20261115/Nhóm 01 hợp nhất/`.
Mở `README.md` bên trong để tìm báo cáo, paper, giải trình, slide DUT và source.

- 45 tệp nguồn, tổng 350.169.703 byte.
- 36 nội dung khác nhau, tổng 336.676.702 byte.
- 9 bản sao byte-identical được gom về bản đích tương ứng.
- Giữ nguyên nội dung Word, PDF, PowerPoint, CSV và ZIP; không xuất lại tài liệu.
- Thêm hai tệp quản lý: README và `MANIFEST_HOP_NHAT.json`. Bộ hợp nhất có
  38 tệp tính cả hai tệp này, không có nội dung nguồn bị bỏ mất.

Hai ZIP source khác nhau nên giữ cả hai cùng hướng dẫn của chính nó.
Bản 312.609.900 byte có 722 mục, trong đó 35 checkpoint. Bản 1.344.154 byte
có 195 mục, không có checkpoint. CRC của cả hai đã được kiểm tra, không lỗi.
Các báo cáo/giải trình cũ khác nội dung cũng được giữ rõ phiên bản.

## Trạng thái bước gỡ nguồn

Bộ hợp nhất đã sao chép và đối chiếu SHA-256 cho toàn bộ 45 ánh xạ nguồn–đích.
45 tệp nguồn còn được sao lưu nguyên cấu trúc và kiểm SHA-256 tại:

`D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f\archives\defense-packages-before-merge`

**Chưa gỡ ba thư mục nguồn khỏi C.** Bộ kiểm duyệt công cụ chặn lệnh có bước
gỡ nguồn/thư mục cũ trước khi thực thi, với thông báo `blocked by policy`.
Agent chỉ thực hiện phương án sao chép và xác minh, không tìm cách gỡ nguồn
bằng công cụ khác. Không báo đã hoàn tất việc loại các thư mục cũ.

Nhật ký cục bộ ở `D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f`:

- `defense-merge-plan.json`: ánh xạ 45 tệp nguồn đến 36 bản đích.
- `defense-merge-completed.json`: trạng thái bản hợp nhất đã kiểm, nguồn còn giữ.
- `defense-originals-backup.json`: trạng thái bản sao lưu nguyên nguồn trên D.

## Phạm vi mã và tham chiếu

`scripts/plan_defense_merge.py` chỉ đọc và in kế hoạch JSON; không tự chuyển,
xóa, sửa tài liệu hoặc chạy builder. Nếu thư mục đích đã tồn tại, script từ
chối lập lại kế hoạch để tránh ghi đè. `tests/test_defense_merge.py` kiểm
gom hash, giữ ZIP/hướng dẫn khác phiên bản, xung đột tên và chống ghi đè.

README trong bộ hợp nhất liên kết đúng các bản đã giữ. Hướng dẫn ngày 15/11
giữ nguyên byte trong mục phiên bản trước; các tên thư mục cũ bên trong là
lịch sử. Builder cũ vẫn có đường output của gói cũ, không phải công cụ tạo
bộ hợp nhất; không chạy lại chúng để tái tạo hoặc ghi đè tài liệu đã duyệt.
Các hồ sơ kiểm toán gốc vẫn ghi vị trí thu thập tại thời điểm kiểm toán.
Tra manifest hợp nhất để tìm vị trí mới, không viết lại bằng chứng lịch sử.

Chưa upload Drive, chưa push GitHub và chưa tạo slide, báo cáo hoặc paper mới.
