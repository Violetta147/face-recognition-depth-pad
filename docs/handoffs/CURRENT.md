# Bàn giao hiện tại của DeepFace-PAD

**Phạm vi cập nhật 26/11/2026.** Dự án nghiên cứu Face PAD. Xác thực sinh trắc học khuôn mặt là bối cảnh ứng dụng. [Quyết định phạm vi](../reviews/defense_readthrough_20261114/QUYET_DINH.md).

## Bộ tài liệu Nhóm 01 đã gom bản sao — 28/11/2026

Bộ hợp nhất ở `outputs/defense_20261115/Nhóm 01 hợp nhất`, có 36 tệp nguồn
khác nội dung từ 45 tệp ban đầu, thêm README và manifest. Đã kiểm hash và
sao lưu 45 bản nguồn sang D. Ba thư mục nguồn trên C chưa gỡ do công cụ chặn.
[Vị trí và giới hạn](../DEFENSE_FOLDER_MERGE.md). Không chạy lại builder cũ
hoặc coi các tài liệu lịch sử này là hồ sơ cuối kỳ mới đã được duyệt.

## Cập nhật tinh gọn bằng chứng — 28/11/2026

Đã chuyển 95 bản sao kết quả sang D, giữ nguyên hash và các run chuẩn ở
`evidence/face-pad/runs`. [Vị trí và ánh xạ](../EVIDENCE_LAYOUT.md).
Không đổi số liệu, checkpoint selection, threshold hoặc hyperparameter.
Đã kiểm hash với bản khóa Lượt 5 và reference Lượt 6; 22 test liên quan qua.

Việc hợp nhất thông tin chưa hoàn tất. Lab và Final-Workspace vẫn ở đường
C ban đầu. [Nhật ký trạng thái](../REPO_CONSOLIDATION.md) phân biệt việc đã
làm với phần còn mở. Trang [trạng thái](../research/STATE.md) đang đối chiếu,
không phải Data Lock cuối cùng. Không chạy thêm thực nghiệm hoặc tạo hồ sơ
nộp từ các đề xuất trong tài liệu kiểm toán.

## Cập nhật triển khai nhánh đối chứng — 28/11/2026

Đã thêm [runner PRNet mới và hướng dẫn](../PRNET_NEW_BRANCH_IMPLEMENTATION.md)
cho depth/head và ba giai đoạn, evaluator Dev đã thống nhất, checkpoint
hai định dạng và phục hồi theo stage. Đã kiểm thử CPU bằng fixture tổng hợp;
chưa chạy OULU mới hoặc GPU. CLI mặc định chỉ preflight; phải khai báo ngân
sách từng stage rồi dùng cờ execute rõ ràng mới train. Chưa có ngân sách
nhánh mới được duyệt. Giữ riêng continuation/evaluator lịch sử bên dưới.

Người dùng yêu cầu chưa tạo slide, report hoặc paper cho đến khi mọi thứ
sẵn sàng. Không mở thêm thực nghiệm hoặc đổi quy tắc của run lịch sử.
Thông tin tiến độ continuation bên dưới là mốc 26/11; cần đọc Drive hiện tại
trước khi tư vấn mốc phục hồi, không mặc định vẫn chỉ có epoch 100.

## Bàn giao continuation tại mốc 26/11/2026

OULU-NPU P1, CDCN–PRNet seed 43, batch 56, 100 epoch đã hoàn tất
Test với ngưỡng Dev khóa. Kiểm lại CSV và JSON trên Drive cho APCER
gộp 3,33%, BPCER 10,00%, ACER gộp 6,67%. [Kết quả và nguồn](../results/OULU_P1_CDCN_PRNET_20261118.md).

Bước kế tiếp đã chuẩn bị là tiếp tục từ `resume.pt` epoch 100 tới
tổng 1.300 epoch, chấm Dev mỗi 50 và lưu phục hồi mỗi năm epoch.
Chạy cell 1–4 trong [notebook tiếp tục](../../notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev.ipynb)
trên A100 40 GB hoặc 80 GB theo bốn thay đổi tối thiểu người dùng đã duyệt.
Tự khôi phục các mốc đang dở trong `from100-seed43-to1300-every50`. Kế hoạch cố định và
checkpoint tốt nhất theo Dev lưu trong `dev-continuation-p1` trên
Drive. Ngày 26/11 đã kiểm Drive, chưa có thư mục tiến độ của lượt tiếp tục.
Ước lượng tham khảo 7,05 giờ trước I/O, dự trù 8–10 giờ tương đương
65,3–81,6 CU ở mức người dùng cung cấp 8,16 CU mỗi giờ. Ngân sách còn
307,65 CU. [Kế hoạch OULU và nguồn thời gian](../KE_HOACH_OULU_NPU.md).

[Rà soát phần cứng ngày 26/11](../reviews/A100_CONTINUATION_20261126.md)
ghi việc 40 GB đã đo chạy được batch 56 nhưng chưa đối chiếu kết quả
huấn luyện với 80 GB. Đã gỡ điều kiện trùng tên GPU. Môi trường được
ghi thành lịch sử, tách khỏi kiểm thiết kế để tiếp tục cùng trạng thái
trên 40 GB. Batch, loss, optimizer, seed và quy tắc chọn trên Dev giữ
theo kế hoạch trước đó.

## Nhánh CASIA và giải trình trước đó

Bắt đầu từ câu hỏi dùng BCE khi mô hình được huấn luyện bằng Focal.
Đối chiếu [ghi chú E3 và Focal](../reviews/defense_readthrough_20261114/CHON_E3_VA_FOCAL.md)
và [kết quả rà soát BCE–Focal](../reviews/fair_comparison_20261030/KET_QUA.md).
Xử lý từng câu hỏi một.

Người dùng yêu cầu làm lại phép so sánh E1–E3 có kiểm soát số bước cập nhật
và weight decay sau khi nắm lại trạng thái dự án. Kết quả Lượt 6 vẫn là bằng
chứng lịch sử. Lần rà soát này chưa xác minh được kết quả của phép thử thay thế.

## Nguồn khi cần tra cứu

- [Bàn giao kỹ thuật 30/10](review_20261030/BAN_GIAO_HOP_NHAT_DEEPFACE_PAD_20261030.md).
- [Kế hoạch và trạng thái hồ sơ bảo vệ](../../reports/defense_20261115/KE_HOACH_BAO_VE.md).
- [Bàn giao Lượt 8 lưu trữ](BAN_GIAO_LUOT_8_LICH_SU.md). Tài liệu ghi lại trạng thái tại mốc 24/10.
- [Cài đặt](../SETUP.md) và [tài sản dữ liệu](../DATA_ASSETS.md).
