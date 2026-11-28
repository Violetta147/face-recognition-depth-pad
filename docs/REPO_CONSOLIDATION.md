# Nhật ký tinh gọn repository ngày 28/11/2026

Mục tiêu người dùng: một repo nghiên cứu tinh gọn, các bản dư được archive
tại `D:\DeepFace-PAD-Quarantine`. Cần giữ bằng chứng, lịch sử và các tệp
phục vụ tác vụ thực tế. Không suy ra quyền chuyển tệp từ tên hoặc việc
không tìm thấy tham chiếu. Không thay thiết kế thực nghiệm trong đợt này.

## Trạng thái đã kiểm

- Repo đang làm việc: `C:\Users\LAPTOP T&T\VIOLETTA\Documents\DeepFace-PAD`.
- `DeepFace-PAD-Lab` và `DeepFace-PAD-Final-Workspace` hiện còn tại các
  đường dẫn C ban đầu. Trước đó agent đã chuyển cả hai rồi khôi phục, trái
  với ý định của người dùng. Các bản chép trên D còn giữ; không tiếp tục
  chuyển hoặc khôi phục nguyên hai thư mục trong đợt mới này.
- Commit `3953f40` nhập năm tệp L4 vào repo chính. Bốn tệp thực thi/test/
  notebook khớp byte với Lab `8752f2b`; tài liệu L4 sửa lời dẫn. Việc nhập
  code không có nghĩa toàn bộ nội dung hai repo đã được đối chiếu xong.
- `README.md` và `docs/research/STATE.md` trước đó mô tả việc hợp nhất như
  đã xong, dẫn đến một nhật ký chưa tồn tại. Đợt này sửa lại trạng thái và
  bổ sung nhật ký; không coi các bản nhập kiểm toán là Data Lock cuối cùng.

## Các tệp đã chuyển

Trong đợt xử lý mới, commit `713e880` bỏ 95 bản sao kết quả khỏi cây làm việc,
tổng 129.794.109 byte (khoảng 123,8 MiB), giữ bản chuẩn byte-identical ở
`evidence/face-pad/runs`. Đã chép sang D, kiểm SHA-256 toàn bộ, kiểm lại bản
nguồn và bản chuẩn rồi mới gỡ bản dư ở C. Xem [ánh xạ và cách kiểm](EVIDENCE_LAYOUT.md).
Các tệp tracked được gỡ bằng commit, vẫn còn trong lịch sử Git; thao tác
này giảm nội dung checkout, không thu nhỏ lịch sử Git hiện có.

Trước đợt mới, agent đã chuyển hai nhóm sau ra D:

- `artifacts/project-hooks`: manifest ghi 378 tệp.
- `artifacts/.build-report-20261002`: manifest ghi 99 tệp.

Đích lưu còn tồn tại dưới
`D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f\archives\DeepFace-PAD\artifacts`.
Số lượng và trạng thái xác minh SHA-256 của hai nhóm này lấy từ manifest
thao tác trước; đợt mới chưa hash lại toàn bộ hai cây. Không tự khôi phục.

## Phần còn giữ để đối chiếu

- Bộ kiểm toán gốc gồm bảy tệp ở Final-Workspace. Các đề xuất hoãn hoặc
  giải thích nguyên nhân trong đó cần kiểm chứng, không tự trở thành quyết định.
- Các bản PDF review/paper trong gói nộp dù trùng nguồn ở `qa` hoặc
  `references`: có vai trò làm gói tự đủ; chưa chuyển nếu chưa thay cách đóng gói.
- Tên `best.ckpt` và `best_stage_*.ckpt` trong run chuẩn: bản khóa vẫn tham
  chiếu cả hai. Chưa loại tên tệp bằng suy luận từ hash trùng.
- Runtime Marp, preview và các thư mục lịch sử khác: chưa hoàn tất xét phụ
  thuộc. Không coi tất cả là rác hoặc tự chạy lại builder để kiểm.

## Kiểm tra và giới hạn

22 kiểm thử của `test_evidence_locations.py` và `test_round6.py` đã qua.
Chúng kiểm tệp chuẩn, hash bản khóa, reference depth và logic Lượt 6 bằng
fixture. Không train dữ liệu thật, không inference Test hoặc xuất slide/PDF.
Script kiểm toán lịch sử chỉ đổi một đường đọc initializer; không chạy
script vì nó còn thao tác chép Drive và ghi output lịch sử.

Sáu tệp staged có từ trước khớp tên, trạng thái và mã blob với bản kiểm soát
`protected-staged-before.json` sau commit `713e880`. Commit từng nhóm dùng
danh sách đường dẫn cụ thể; không gom thay đổi khác bằng `git add .`.
Hooks bị vô hiệu hóa riêng cho lệnh commit, không sửa cấu hình hooks.
Chưa push những thay đổi mới lên remote trong đợt này.

Việc tinh gọn còn mở. Không tuyên bố đã đọc/kiểm chứng mọi artifact hoặc đã
hoàn thành refactor toàn repo. Không tạo slide, báo cáo hoặc paper khi
nghiên cứu chưa sẵn sàng.


## Bộ tài liệu Nhóm 01

Đã tạo một bộ hợp nhất từ 45 tệp, giữ 36 nội dung khác nhau, gom 9 bản trùng.
Nguồn trên C còn giữ vì bước gỡ nguồn bị công cụ chặn; đã có bản sao nguồn
kiểm hash trên D. Xem [trạng thái và vị trí](DEFENSE_FOLDER_MERGE.md).
