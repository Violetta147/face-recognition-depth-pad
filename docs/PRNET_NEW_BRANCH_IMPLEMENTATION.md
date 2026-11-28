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
- Runner mới ở `scripts/cdcn_prnet_branches.py` dùng trực tiếp các hàm
  `load_videos`, `sample_training_frame`, `load_frame`, `normalized_rgb` của
  pipeline PRNet. Mỗi epoch vẫn lấy một khung cho mỗi video, giữ crop,
  augmentation và target live chia 255, attack bằng không. Cách dùng seed
  của nhánh song song giữ theo loader PRNet hiện có.
- Chưa chạy huấn luyện hoặc Test mới; chưa thay notebook lịch sử hay ngân
  sách baseline 1.300 epoch. Không tạo slide, report hoặc paper.

Kiểm thử định dạng trọng số: `python -m pytest tests/test_prnet_weight_initialization.py`.

## Phạm vi runner mới

Runner hỗ trợ CDCN đọc mean depth và CDCN có DepthHead, tương ứng nhánh
tiếp tục học độ sâu, head-only, joint BCE, staged BCE và staged Focal.
Baseline RGB hiện có giữ riêng; runner này không thay hay xóa nó khỏi
thiết kế nghiên cứu. Không tự tái lập tất cả biến thể chỉ vì chúng được hỗ trợ.

Các lịch được chấp nhận: depth model có `joint`; head model có `head`,
`joint`, hoặc `depth -> head -> joint`. Tại ranh giới stage, nạp best stage
rồi tạo Adam mới. Cả scheduler và số epoch của stage phải khai báo rõ;
không có ngân sách mặc định. Đây là chính sách tối ưu của chiến lược staged,
không phải khẳng định reset optimizer tốt hơn giữ nguyên.

## Cấu hình và chế độ kiểm tra

Cấu hình JSON cần đủ các trường sau:

- `profile`: full cho thực nghiệm P1; pilot/expanded chỉ để kiểm tra pipeline.
- `assets`: thư mục PRNet có `smoke_summary.json` và tài sản đã khôi phục.
  Nên khôi phục vào ổ cục bộ Colab trước khi kiểm hash và train; output lưu
  riêng trên Drive. Runner không cần đọc lại các TAR video hoặc dựng lại depth.
- `protocol`: đường dẫn Protocols.tar, bắt buộc với profile full.
- `initial_checkpoint` và `initial_checkpoint_sha256`: trọng số nguồn đã khóa.
- `model`: depth hoặc head; `seed`, `batch`, `workers` là số nguyên khai báo rõ.
- `dev_every`, `checkpoint_every`: khoảng đánh giá/lưu, tính theo epoch trong stage.
- `stages`: mỗi stage có `name`, `epochs`, `lr`, `weight_decay`, `scheduler`.
  Scheduler là null hoặc object gồm `step_size`, `gamma` của StepLR.
- `loss`: `implementation=official_cdcn`, `classification=bce` hoặc focal,
  cùng `lambda_abs`, `lambda_contrast`, `lambda_cls`; Focal thêm alpha và gamma.

Chưa có plan số epoch cho các nhánh mới được phê duyệt. Vì vậy chưa phát hành
một cấu hình train đầy đủ với các con số tự chọn hoặc notebook Run all.
Kiểm tra cấu hình đã được điền bằng môi trường cài dự án theo `docs/SETUP.md`:

```powershell
python scripts/cdcn_prnet_branches.py --config plan.json
```

Lệnh trên chỉ kiểm đầu vào, hash toàn bộ RGB/depth/bbox Train và Dev, và in
tổng số cập nhật dự kiến; không tạo output hoặc chạy mô hình. Nó có tiến độ
định kỳ, elapsed và ETA cho bước đọc tài sản. Không dựng lại PRNet hay đọc Test.

Chỉ sau khi cấu hình thực nghiệm được duyệt mới dùng `--execute`, kèm
`--output` và `--device cpu` hoặc `--device cuda`. Thư mục mới phải chưa tồn tại.
Để tiếp tục cùng run, dùng lại cấu hình và output với `--execute --resume`.
Không được dùng chế độ này để nối tiếp resume.pt của pipeline lịch sử:
runner mới có định dạng recovery riêng.

## Đánh giá và phục hồi

- Dev score là mean depth hoặc sigmoid head, rồi lấy trung bình các khung
  trong mỗi video. Depth warm-up dùng mean depth để ghi điểm, không dùng
  head chưa được học.
- Ngưỡng near-EER từ Dev, live nếu score >= threshold; APCER chính là
  max(print, replay). Chọn min Dev ACER, hòa giữ epoch sớm trong từng stage.
  Depth warm-up của head model chọn bằng Dev depth loss.
- Lưu weights, frame/video scores và metrics tại mỗi mốc Dev. Cuối mỗi
  stage vẫn đánh giá dù chưa đến khoảng dev_every.
- Recovery gồm stage, epoch, best stage, lịch sử, selections, model, Adam,
  StepLR, RNG NumPy/Python/Torch/CUDA. Phục hồi giữa stage không tạo optimizer
  trắng; chuyển stage theo thiết kế mới tạo optimizer trắng.
- Ghi file tạm rồi thay nguyên tử, kiểm hash khi chép recovery lên output.
  Bước lưu checkpoint có heartbeat định kỳ và elapsed khi I/O chậm.
  Giữ bản recovery cục bộ nếu chép lên Drive thất bại; đường dẫn nằm trong
  thông báo lỗi. Các bản cục bộ này không phải một bản sao bền vững sau khi
  Colab mất runtime: cần chép thành công lên Drive trước khi ngắt kết nối.
  Cấu hình, code và nội dung tài sản khác phải bị từ chối khi resume.
  Phiên bản thư viện, tên GPU và TF32 được ghi lại để truy vết, không ép cùng
  tên GPU. Kiểm thử CPU không chứng minh bitwise trên mọi GPU/môi trường.
- `result.json`, `dev_scores.csv`, `stage-XX-best.pt` và `recovery.pt` là đầu ra
  của runner. Không có lệnh chọn mô hình hay ngưỡng bằng Test.
  Chỉ chạy một tiến trình ghi vào mỗi thư mục output tại một thời điểm.

## Kiểm thử

Trong môi trường đã cài package dự án:

```powershell
python -m pytest tests/test_cdcn_prnet_branches.py tests/test_prnet_weight_initialization.py tests/test_training_stages.py -q
```

Các fixture dùng ảnh nhân tạo và mô hình rất nhỏ để kiểm tra sampler,
target, metric, đóng băng, chuyển stage và phục hồi sau ngắt. Không được
đưa loss, ACER hoặc tốc độ của fixture vào kết quả nghiên cứu.

Ngày 28/11/2026: 62 kiểm thử đã qua trên CPU (nhánh mới, định dạng trọng số,
staged trainer, PRNet pilot, continuation và locked-test lịch sử). Sau khi
cho phép loss độ sâu bằng không ở lịch head-only, chạy lại toàn bộ module
kiểm thử runner mới: 18 ca qua. Sau khi thêm heartbeat cho checkpoint, ba ca
liên quan đến publish và phục hồi đều qua. Chưa kiểm chứng trên Colab/GPU
hoặc huấn luyện OULU mới.
