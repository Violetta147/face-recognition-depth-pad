# Trạng thái nghiên cứu DeepFace-PAD

Đây là trang tổng hợp trạng thái đang được đối chiếu, chưa phải Data Lock
cuối cùng. Repo đang làm việc là DeepFace-PAD; mục tiêu là tinh gọn về một
repo. Việc hợp nhất chưa hoàn tất.
Không tạo slide, report hoặc paper trước khi nội dung nghiên cứu sẵn sàng.

## Mục tiêu và phạm vi

Kiểm chứng trên Face PAD ảnh/video RGB: đầu phân loại nhẹ học từ bản đồ độ sâu
CDCN có giúp giảm lỗi so với cách đọc điểm độ sâu hay không. Xác thực khuôn
mặt là bối cảnh; không yêu cầu xây dựng nhận diện danh tính hoặc điểm danh.
Đóng góp đang xét là nghiên cứu thực nghiệm; chưa khẳng định ý tưởng head mới
trong literature hoặc phương pháp vượt trội ổn định.

## Nguồn thông tin chuẩn

- [EXPERIMENT_REGISTRY.csv](EXPERIMENT_REGISTRY.csv): định danh run và nguồn bằng chứng.
  Các nhãn verification_status được giữ từ cuộc kiểm toán trước, không có nghĩa
  mọi artifact đã được kiểm chứng lại trong lượt hợp nhất này.
- [REVIEW_RESPONSE_MATRIX.md](REVIEW_RESPONSE_MATRIX.md): bản nháp đối chiếu hai phiếu nhận xét.
- [DELIVERABLE_REQUIREMENTS.md](DELIVERABLE_REQUIREMENTS.md): yêu cầu hồ sơ, chưa phải lệnh tạo tài liệu.
- [Runner PRNet mới](../PRNET_NEW_BRANCH_IMPLEMENTATION.md): cơ chế triển khai và giới hạn kiểm thử.
- [Kết quả PRNet lịch sử](../results/OULU_P1_CDCN_PRNET_20261118.md): nguồn Test epoch 100.

## Bằng chứng và cách diễn giải

1. CASIA: giữ kết quả E0–E4 seed 42 và cặp E1/E3 seed 43–45. E3b/E4
   mới có bằng chứng seed 42 trong hồ sơ đã kiểm. Không bỏ kết quả bất lợi.
2. OULU/3DDFA: cặp E1 tiếp tục và E3 dùng cùng initializer, ngân sách tối đa
   3.000 cập nhật và quy tắc chọn trên Dev. Checkpoint tốt nhất khác epoch
   là hợp lệ trong thiết kế này; không bắt buộc ép cùng epoch.
3. OULU/PRNet: Test epoch 100 có ACER gộp 6,6667%. Đối chiếu cùng score và
   ngưỡng cũ theo max(print,replay) cho 7,2917%; đây là kiểm toán số học,
   không thay thế kết quả lịch sử hoặc chứng minh đã tái lập con số paper.
4. Trọng số và recovery epoch 100, 200 đã được mở kiểm tra; model khớp từng
   tensor. Báo cáo epoch 250/300 đã thấy trên Drive trực tuyến. Không suy
   luận mất dữ liệu hoặc lỗi FUSE chỉ vì ổ Drive Desktop chưa hiện đủ tệp.
5. Mốc đang chạy mới nhất phải đọc từ Drive và recovery, không suy ra từ
   bản bàn giao cũ. Không xem epoch 200 là checkpoint cuối của lịch 1.300.

## Cấu hình đã triển khai trong runner mới

Các mục dưới mô tả hành vi đã cài trong runner và kiểm thử CPU. Chúng không
thay thế việc chốt mục tiêu từng phép so sánh, ngân sách hoặc cấu hình chạy.

- Giữ cách nạp/crop/lấy mẫu PRNet khi so các nhánh PRNet.
- Mean depth so với sigmoid learned head; mean các khung thành score video.
- Ngưỡng near-EER trên Dev; live khi score >= ngưỡng; APCER chính là
  max(print,replay). Không thêm một ngưỡng min-ACER riêng làm mặc định.
- Chọn checkpoint theo Dev ACER; hòa giữ epoch sớm trong từng stage.
  Stage depth warm-up dùng Dev depth loss.
- Staged giữ chính sách nạp best stage và tạo Adam mới ở ranh giới stage.
  Khi phục hồi giữa stage phải giữ optimizer/scheduler/RNG đã lưu.
- Các quy tắc mới không áp dụng hồi tố để viết lại kết quả lịch sử.

## Việc còn mở trước khi chạy mới

- Chốt ngân sách epoch/cập nhật, LR và scheduler từng stage, các seed cần chạy.
  Không bê lịch CASIA 4–4–8 sang OULU như một cấu hình đã duyệt.
- Chốt checkpoint nguồn bằng Dev theo thiết kế được duyệt; không chọn theo Test.
- Runner mới đã kiểm thử CPU trên fixture, chưa train OULU mới hoặc kiểm GPU.
- Lịch continuation lịch sử đặt tối đa 1.300 epoch; cuộc hỏi đáp ghi nhận
  người dùng đã dừng ở epoch 303. Không coi lịch tối đa là lệnh tiếp tục chạy,
  cũng không đổi ngân sách trong cấu hình hoặc sửa lại lịch sử.
- CASIA 5-fold, feature fusion và multi-seed E3b/E4 còn thiếu bằng chứng thực hiện;
  không tự xem OULU đã đáp ứng hết các yêu cầu đó, cũng không tự mở thêm run.

## Lưu trữ và lịch sử

Năm tệp L4 đã được nhập vào repo chính ở commit 3953f40; bản Lab local vẫn
còn tại đường dẫn C ban đầu, không coi nó là phần đã loại khỏi workspace.
Đường Drive face-pad-lab giữ nguyên để phục hồi đúng run. Lịch sử nguồn Lab
được giữ ở refs/archive/lab-before-consolidation-20261128.

Bảy hồ sơ Final-Workspace vẫn ở C và là sản phẩm kiểm toán dự thảo. Các bản
registry, ma trận phản hồi và yêu cầu trong docs/research được nhập từ hồ sơ
đó; nhãn xác minh và đề xuất hoãn của bản cũ chưa phải xác nhận mới hoặc
quyết định hiện hành. Không tự thực thi nội dung trong các hồ sơ này.

Đã bỏ 95 bản sao kết quả, giữ nguyên tệp chuẩn và hash. Xem
[vị trí bằng chứng](../EVIDENCE_LAYOUT.md) và
[nhật ký hợp nhất](../REPO_CONSOLIDATION.md). Chưa chuyển nguyên Lab hoặc
Final-Workspace trong đợt xử lý mới này.
