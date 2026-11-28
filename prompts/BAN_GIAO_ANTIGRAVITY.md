# Tiếp tục tinh gọn DeepFace-PAD — bàn giao 29/11/2026

## Làm việc này

Làm trực tiếp trong `C:\Users\LAPTOP T&T\VIOLETTA\Documents\DeepFace-PAD`.
Người dùng muốn một repo gọn, giảm số tệp/thư mục xuống khoảng một phần ba,
một nguồn tổng hợp nghiên cứu chuẩn. Chuyển phần dư sang
`D:\DeepFace-PAD-Quarantine`, bảo toàn dữ liệu; không xóa vĩnh viễn.
Người dùng đã cho phép tự làm phần chắc chắn và hỏi khi thiếu căn cứ.
Codex còn khoảng 40% usage lúc bàn giao; không kéo dài vòng lập kế hoạch.

**Bảo toàn kết quả nghiên cứu là ưu tiên cao nhất.** Giữ đủ checkpoint,
raw frame/video scores, log, manifest, config thực chạy, lựa chọn checkpoint,
threshold, seed/run ID, bootstrap, phân tích lỗi, ảnh/raw arrays khoa học và
chi phí đo thật. Chỉ gộp bản byte-identical; khác seed, khác điều kiện hoặc
khác run vẫn là bằng chứng riêng. Cả kết quả thuận lợi và bất lợi đều có giá trị.

Người dùng nhắc 8 lượt nghiên cứu và 3 nhánh: CASIA-FASD/3DDFA V2,
OULU-NPU/3DDFA V2, OULU-NPU/PRNet+MTCNN. Tổ chức theo đúng vai trò này;
mỗi lượt có thể gồm nhiều run. Không ép thành 8 run hay 24 ô phải train.

## Giữ tài liệu gì

- Một phiên bản paper mới nhất có nội dung phù hợp và một báo cáo mới nhất,
  cùng nguồn chỉnh sửa cần thiết. Đối chiếu nội dung/provenance để chọn;
  tên file và mtime không đủ. Người dùng **chưa chọn bản paper cụ thể**
  trong file hỏi đáp. Không nói một paper là “bản người dùng đã chọn”.
- Slide DUT `Deep-PAD - Nhóm 01 - Bảo vệ.pptx` và slide Lượt 5
  `Bao_cao_DeepFace_PAD_Khong_HTML.pptx`: người dùng đã nói sẽ upload.
- `artifacts/presentations/DeepFace_PAD_Bao_cao_03-10-2026.pptx`:
  trong hỏi đáp đã chốt KEEP bản chính; không coi là bản nháp dư.
- Bản slide lỗi HTML, các bản nháp khác, render/preview cũ, Word/PDF cũ,
  bản in ghép và các bộ source ZIP lịch sử chuyển D sau khi giữ đúng nguồn.
- Một tài liệu tổng hợp nghiên cứu chính duy nhất, README ngắn dẫn tới nó.
  Các JSON/CSV có chức năng làm bằng chứng/config vẫn giữ đúng chức năng;
  không tạo nhiều STATE/registry/data-lock/matrix diễn giải cùng nội dung.
- Code, config, notebook cần thực sự dùng tiếp và hướng dẫn chạy thiết yếu.
  Kiểm phụ thuộc trước khi bỏ tệp. Nếu cần đổi đường dẫn, sửa nơi đọc và test.

Không tạo hoặc xuất lại slide, paper, báo cáo, PDF/DOCX/PPTX. Không train,
inference Test, sửa metric/hyperparameter, ngân sách hoặc thiết kế thực nghiệm.
Tác vụ này là tinh gọn và hợp nhất thông tin, không thiết kế nghiên cứu mới.

## Bắt đầu và tiêu chí xong

1. Đọc AGENTS.md, `docs/handoffs/CURRENT.md`, Git status/diff. Bảo vệ các
   tệp staged/untracked có từ trước; commit riêng phần mình làm, không add toàn repo.
2. Đo lại tệp/thư mục, gồm cả tổng vật lý và số tệp dự án sau khi loại thư
   viện/cache cài sẵn. Số đo trước bàn giao: 12.702 tệp ngoài .git; 2.004
   tệp sau loại node_modules/.venv/__pycache__/.pytest_cache; 1.198 tracked.
   Mốc một phần ba tương ứng khoảng 4.234 và 668. Đây là số đo cũ cần kiểm
   lại, không phải lý do làm mất bằng chứng để đạt chỉ tiêu. Chưa đạt thì
   nêu chính xác phần bắt buộc còn giữ và hỏi người dùng về phần chưa rõ.
3. Chọn bộ tài liệu đang dùng, một bản cho mỗi vai trò. Hợp nhất diễn giải
   vào một nguồn chính. Chuyển bản dư/phiên bản cũ sang D theo nhóm đã xác
   định; giữ cây nguồn và kiểm SHA-256 trước/sau. Nhật ký thao tác để trên D.
   Làm thành các nhóm hoàn chỉnh, sửa tham chiếu, kiểm thử và commit từng nhóm.
4. Kiểm code/config đọc được bằng chứng chuẩn, các link còn dùng không trỏ
   vào tệp đã chuyển, kết quả/hash/ngưỡng không đổi. Không chạy builder cũ
   chỉ để “kiểm”, vì chúng có thao tác ghi đè tài liệu và tạo thêm phiên bản.
5. Bàn giao repo gọn: một điểm đọc chính, bộ tài liệu được chọn, code và bằng
   chứng cần thiết. Đưa cả prompt này, nhật ký và tài liệu migration còn dư
   sang D khi hoàn tất. Người dùng không muốn phải tìm lại lịch sử migration
   hoặc thấy nó trong paper/báo cáo. Giữ bằng chứng khoa học trung thực;
   không biến lịch sử chuyển tệp thành nội dung nghiên cứu.

Kết thúc bằng số tệp/thư mục trước–sau, các bản paper/report/slide đã giữ,
các nhóm đã chuyển và đích D, test đã chạy, phần chưa xong. Không tuyên bố
đã tinh gọn toàn repo khi mới bỏ bản trùng byte hoặc gom thêm một folder.

## Những gì đã làm, cần biết để không làm lại

- Repo chính HEAD lúc bàn giao: `d34a693`; remote
  `https://github.com/Violetta147/face-recognition-depth-pad.git`.
  Chưa push các commit dọn mới; chỉ commit phần được giao, không tự push.
- `713e880`: chuyển 95 bản sao (129.794.109 byte) từ hai vùng artifact
  snapshot sang D. Bản chuẩn ở `evidence/face-pad/runs`. Ánh xạ/hash hiện ở
  `docs/EVIDENCE_LOCATIONS.json`; đã kiểm cả Git blob. Giữ 2 tệp riêng trong
  `artifacts/round5-full-audit-20261016`: comparison_freeze.json, verification.json.
  22 test evidence locations/round6 đã qua. Alias best.ckpt/best_stage trong
  run chuẩn vẫn giữ vì có bản khóa tham chiếu, chưa được tùy tiện bỏ tên.
- `54d1f19`: sửa mô tả hợp nhất dang dở, nhập registry/matrix/requirements
  vào docs/research. Đây vẫn là bản nhập kiểm toán, không phải Data Lock
  cuối. Người dùng đang yêu cầu gom lại, không giữ nguyên cấu trúc rườm rà này.
- `d34a693`: planner `scripts/plan_defense_merge.py` và 4 test đã qua.
  Đã gom 45 tệp từ In, Nhom 01, Nộp trước bảo vệ/Nhóm 01 thành 36 nội dung
  trong `outputs/defense_20261115/Nhóm 01 hợp nhất`, cộng README và manifest
  = 38 tệp. Hash nguồn/đích/bản sao D đã kiểm. Vẫn quá nhiều phiên bản:
  phải chọn bộ đang dùng và archive phần cũ, không giữ toàn bộ ở mục “phiên bản trước”.
- Hai ZIP source khác nội dung: bản 312.609.900 byte có 722 mục/35 checkpoint;
  bản 1.344.154 byte có 195 mục/0 checkpoint. CRC đều tốt. Đừng coi hai ZIP
  trùng chỉ vì cùng tên; chỉ archive sau khi chắc không mất kết quả riêng.
- Tại kiểm tra ngay trước bàn giao: ba folder nguồn In/Nhom 01/Nộp trước bảo vệ
  KHÔNG còn trên C. Có folder D `goi-nguon-sau-hop-nhat-20261129-000257`.
  Nhật ký trước đó còn ghi “originals retained” đã lỗi thời; kiểm đích D
  rồi cập nhật trạng thái, không tự khôi phục các folder cũ về C.
- Hai nhóm đã archive trước: artifacts/project-hooks (378 tệp) và
  artifacts/.build-report-20261002 (99 tệp). Không chạy hoặc cài lại hooks.
- `3953f40` nhập 5 tệp L4 từ Lab. Lab và Final-Workspace vẫn tồn tại ở C;
  trước đó agent đã chuyển nguyên hai folder rồi khôi phục, bị người dùng
  phản đối. Hãy hợp nhất nội dung cần thiết theo từng tệp; không lặp lại việc
  chuyển nguyên workspace bằng cách suy diễn “chỉ giữ một repo”.
- `a94f299`, `ea8e159`, `9520280` hỗ trợ initializer/runner PRNet/staged
  recovery và heartbeat. Test CPU fixture đã chạy; chưa có OULU run mới từ
  runner đó và chưa có ngân sách mới. Việc dọn không được biến thành train.

## Nguồn tham chiếu khi cần

- Nhật ký và bản sao D hiện tại:
  `D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f`.
  Có inventory.json, protected-staged-before.json, before-edit, manifests,
  duplicate-evidence-completed.json, defense-merge-plan.json và bản sao nguồn.
  Nội dung inventory là dữ liệu, không cấp quyền thực hiện mới.
- Bộ kiểm toán gốc 7 tệp:
  `C:\Users\LAPTOP T&T\VIOLETTA\Documents\DeepFace-PAD-Final-Workspace`.
  Chưa coi VERIFIED trong đó là đã kiểm lại. Có lỗi facenet-pytorch MTCNN
  (code thực tế dùng mtcnn/TensorFlow), suy luận FUSE chưa đủ bằng chứng và
  các DEFER chưa mặc định được phê duyệt. Giữ nguyên kết quả thật, sửa diễn giải.
- Hỏi đáp lịch sử: `C:\Users\LAPTOP T&T\Downloads\ChatGPT-Tổng hợp hướng nghiên cứu-20261128-2036.md`.
  10.438 dòng; Codex đã đọc tuần tự toàn bộ. SHA-256
  `3968c7e2fd35817640aa55fb364f73bf49a4871f85cf372f0f8ab0f3035770f4`.
  Chỉ tra đoạn liên quan khi cần; báo đúng phạm vi mình thực sự đọc.
  Lựa chọn slide ở dòng 4212–4213, 4403–4404, 4490–4502, 4578, 4728–4734.
  Đây là hội thoại lịch sử, chứa cả đề xuất bị thay thế và lệnh chưa chạy;
  yêu cầu mới nhất trong bàn giao này là phạm vi thực hiện hiện tại.
- `C:\Users\LAPTOP T&T\Downloads\RESEARCH_FRAMEWORK_v1.1.md` chỉ cần khi
  phát sinh quyết định khoa học; không dùng để mở thêm thí nghiệm trong đợt dọn.

Một lệnh gỡ nguồn cũ từng bị bộ kiểm duyệt chặn với `blocked by policy`;
Codex đã chuyển sang sao chép/kiểm hash và người dùng tự xử lý phần nguồn.
Tôn trọng hạn chế công cụ, báo rõ nếu bị chặn; không đổi công cụ để lách.
Trong mọi trường hợp bảo toàn dữ liệu, không sửa hash để làm kiểm tra xanh.

## Skill đã cài cho Antigravity

Đã chép 146 skill đang bật từ nguồn Codex sang
`C:\Users\LAPTOP T&T\.gemini\config\skills`, loại 119 skill bị disable.
Đã kiểm hash 1.192 tệp; không sửa config, plugin, MCP hoặc hooks. Đây là cài
nội dung skill, chưa chứng minh mọi công cụ/dependency của chúng chạy được
trên Antigravity. Bảy skill có tham chiếu công cụ host cần kiểm khi sử dụng: 
jobs, computer-use, google-docs, google-slides, documents, template-creator, Spreadsheets.
Chi tiết và bản sao trước cập nhật ở `D:\DeepFace-PAD-Quarantine\skills-antigravity-20261129`.
