# Prompt Khởi Động Session Mới — Antigravity (DeepFace-PAD, 29/11/2026)

> Copy toàn bộ prompt dưới đây dán vào session Antigravity mới (có thể đính kèm thêm `prompts/BAN_GIAO_ANTIGRAVITY.md` nếu cần đối chiếu lịch sử dọn dẹp trước đó).

---

## 0. Bối cảnh ngay lúc mở phiên (29/11/2026 — Ngày bảo vệ, Tiết 6, Phòng F310)

Làm trực tiếp trong repository:
`C:\Users\LAPTOP T&T\VIOLETTA\Documents\DeepFace-PAD` (**chỉ commit phần bạn làm bằng `git commit --only`, không tự `git push`**).

Hiện tại người dùng đang chạy song song trên Google Colab notebook **`notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb`** để chấm Locked Test cho checkpoint **Epoch 200** (`attempt-1795853596942624587`, kết quả sẽ ghi cô lập về `G:\My Drive\face-pad-lab\cdcn-prnet-train-pilot-p1\locked-test-p1\epoch-0200-attempt-1795853596942624587\<run_id>\test\test_metrics.json`).

**Kho sự thật chuẩn hóa (SSOT) đã dựng sẵn trong repo:** Đọc trước **`docs/research/SOURCE_OF_TRUTH.md`** và **`docs/research/SOURCE_OF_TRUTH.json`** (được kiểm chứng tự động bằng **`tests/test_source_of_truth.py`**) — không cần dựng lại từ đầu; mọi bảng số liệu và cập nhật sau khi Ep 200 Test xong đều bám trực tiếp vào cặp tệp này.

**Hai nhiệm vụ nối tiếp trong phiên này:**
- **Giai đoạn A (Chạy ngay trong lúc Colab đang chấm Test):** Tinh gọn repo xuống gọn sạch theo nguyên tắc 3 lớp tối giản (mục tiêu tham khảo giảm ~1/3 số tệp/thư mục nhưng **bảo toàn 100% bằng chứng khoa học**), dùng `docs/research/SOURCE_OF_TRUTH.md` + `README.md` ngắn làm đầu mối thay vì giữ nhiều tài liệu trùng diễn giải, mọi phần dư chỉ chuyển sang `D:\DeepFace-PAD-Quarantine\...` kèm kiểm **SHA-256 trước/sau**, **không xóa vĩnh viễn**.
- **Giai đoạn B (Khi người dùng báo Colab chạy xong Ep 200 Test, hoặc khi chốt khóa số liệu):** Đọc kết quả `test_metrics.json` mới từ Drive, cập nhật vào `docs/research/SOURCE_OF_TRUTH.{md,json}`, chạy lại `tests/test_source_of_truth.py`, rồi dùng `deepface-pad-workflows` (**Pipeline 1 & Pipeline 2**) cập nhật bộ hồ sơ bảo vệ (Báo cáo cuối kỳ DUT, Paper IEEE, 02 bản Giải trình độc lập `19/10` & `29/10`, Slide bảo vệ DUT) — **dừng xin duyệt nội dung trước khi xuất `.pdf` / `.pptx`** (`AGENTS.md` Rule 6).

---

## 1. Bức tranh nghiên cứu & Các quyết định đã chốt (đọc đủ 9 tệp nghiên cứu + log 10.438 dòng)

### 1.1. Câu hỏi nghiên cứu cốt lõi & Mạch 3 nhánh thực nghiệm
- **Câu hỏi nghiên cứu:** Liệu một classification head nhẹ (`DepthHead`, `+1.265` tham số = `+0,056%`, median forward latency A100 `+0,796%`), học trực tiếp trên bản đồ độ sâu `32×32` do CDCN dự đoán, có giúp giảm ACER so với cách đọc điểm độ sâu (mean-depth / PRNet-ratio) mà không làm tăng đáng kể chi phí suy luận hay không?
- **Tổ chức theo đúng 8 lượt nghiên cứu và 3 nhánh** (không gộp bừa 3 nhánh thành 1 bảng xếp hạng vì khác dataset, crop/sampling, scorer và quy ước APCER; không ép thành 8 run hay 24 ô phải train):
  1. **Branch A (`CASIA-FASD / 3DDFA V2` — Khảo sát & Replication ban đầu):**
     - `E0–E4` seed 42 (`E1/E2 = 2,78%`; `E4` AUC cao nhất `0,996626` nhưng ACER `4,44%`). **`E1-Lite` đã DROP khỏi bảng chính / chỉ lưu lịch sử hoặc ARCHIVE.**
     - Lượt 6 (3 seed `43–45`): `E1 = 4,32 ± 2,16%` vs `E3 = 3,70 ± 0,64%` (`−0,62 ± 2,69` đ%, E3 thắng 2/3 seed; ghi nhận confound khác budget `30` vs `46` ep và `wd`).
     - Các kiểm toán đã xong: phân tích lỗi cặp (`6/0`, `1/4`, `2/1`), 20 error maps, `863/64.620` cặp đảo thứ tự `E1/E2`, **20.000 cluster bootstrap theo 30 chủ thể**, kiểm toán dải ngưỡng 0 lỗi (`Val=12 live`), benchmark latency A100 (`3.600` lượt đo).
     - **Webcam demo (`i5-7200U`, `0,07–0,61 FPS`):** **DROP khỏi buổi trình bày bảo vệ** (chỉ giữ bằng chứng lịch sử / nêu hạn chế nếu cần).
  2. **Branch B (`OULU-NPU P1 / 3DDFA V2` — Mở rộng & Đối chứng cân bằng):**
     - Seed 43: `MobileNetV3 E0 = 16,25%`; cặp đối chứng cân bằng cùng xuất phát `E1` ep 5, cùng **3.000 bước cập nhật**, cùng `lr=1e-4`, `wd=5e-5`, `Adam`: `E1_CONTINUE = 13,33%` vs `E3_JOINT_BCE = 7,08%` (`−6,25` đ%, `APCER_max`). Đây là bằng chứng trực tiếp trả lời góp ý đồng bộ ngân sách & `weight_decay` của Review 2.
  3. **Branch C (`OULU-NPU P1 / PRNet + MTCNN` — Tái lập sát CDCN gốc):**
     - Ghi nhận minh bạch khác biệt paper-vs-code CDCN (`mean-depth` theo mô tả paper vs `sum(depth)/sum(PRNet_map)` và `np.where()` trong code công khai; `MTCNN` dùng `mtcnn`/TensorFlow, sửa lỗi ghi nhầm `facenet-pytorch` trong hồ sơ kiểm toán cũ).
     - Epoch 100 Locked Test: `ACER_pooled = 6,67%` (`APCER_max` audit = `7,29%`, `AUC = 0,985260`).
     - Continuation L4: Dev ACER cải thiện `1,0417% (ep 100) → 0,8333% (ep 150) → 0,5556% (ep 200, best)`, đã dừng chủ động ở **epoch 303** (recovery **epoch 300**).
     - **Epoch 200 Locked Test:** người dùng đang chạy Colab trong lúc bạn thực hiện Giai đoạn A; tách bạch rõ `Ep 100 Test`, `Ep 200 Dev (0,5556%)`, `Ep 200 Test` (đọc trực tiếp `test_metrics.json` sau khi chạy xong), và `Ep 303 stop`.

### 1.2. Các quyết định đã chốt cứng (KHÔNG lặp lại vòng thảo luận)
- **STOP `MS01/MS02`:** Không thiết kế lại pipeline hay áp quy tắc mới hồi tố lên dữ liệu lịch sử. Không tự mở thêm training mới.
- **Mục hành chính `DG61` (Review 2 `29/10` — *"Paper.docx trong thư mục CV ST4 Nhóm 10 (DG61) là bản sao của bài này"*):**
  - Người dùng xác nhận bài của Nhóm 01 bị nhóm khác sao chép; **không sa đà tranh cãi, suy đoán hay đào sâu về nhóm khác**.
  - Trong Bản Giải trình Lần 2 (`29/10`), chỉ viết **1 mục ngắn gọn, điềm tĩnh và khách quan (3–4 câu)**: xác nhận nguồn gốc bản thảo thuộc Nhóm 01 kèm mốc thời gian khởi tạo/chỉnh sửa trong lịch sử Git (tháng 09–10/2026) và SHA-256, để giảng viên nắm rõ tính nguyên bản mà không gây tranh cãi.
- **Bàn giao giữ tài liệu:**
  - **1 Báo cáo cuối kỳ mới nhất** (template DUT, $\le 50$ trang chính: Ch1 $\le 15$, Ch2 $\le 25$, Ch3 $\le 20$, bảng đóng góp 2 thành viên có minh chứng, xóa sạch bôi vàng `#FFF3C4` & nhật ký AI).
  - **1 Paper mới nhất phù hợp** + nguồn chỉnh sửa (IEEE Conference 2 cột; lưu ý người dùng **chưa chọn bản paper cụ thể**, tuyệt đối không tự gọi một file là *"bản người dùng đã chọn"* — hãy đối chiếu nội dung/provenance rồi trình phương án để người dùng chốt).
  - **02 bản Giải trình độc lập** cho Review Lần 1 (`19/10/2026`) và Review Lần 2 (`29/10/2026`).
  - **Slide:** giữ `Deep-PAD - Nhóm 01 - Bảo vệ.pptx` (template DUT, có mục giải trình paper), `Bao_cao_DeepFace_PAD_Khong_HTML.pptx` (slide tiến độ Lượt 5), và `artifacts/presentations/DeepFace_PAD_Bao_cao_03-10-2026.pptx` (chốt KEEP). Chuyển bản lỗi HTML, bản nháp trùng, render/preview cũ, Word/PDF cũ sang D.

---

## 2. Ranh giới an toàn & Bảo vệ trạng thái Git có sẵn

### 2.1. Điều CẤM làm trong phiên này
- **KHÔNG** tạo hoặc xuất lại `.pdf` / `.pptx` khi người dùng chưa duyệt nội dung tương ứng (`AGENTS.md` Rule 6).
- **KHÔNG** train mới, **KHÔNG** sửa metric/hyperparameter/ngân sách, **KHÔNG** chạy lại builder lịch sử chỉ để "kiểm" (tránh ghi đè file cũ).
- **KHÔNG** xóa vĩnh viễn bất kỳ tệp nào (chỉ chuyển sang `D:\DeepFace-PAD-Quarantine\...` có kiểm SHA-256 trước/sau), **KHÔNG** tự cài hook hay đưa chat log / webcam riêng / `.venv` vào Git.
- **KHÔNG** chuyển nguyên thư mục `DeepFace-PAD-Lab` hay `DeepFace-PAD-Final-Workspace` trên ổ C (chỉ hợp nhất nội dung cần thiết theo từng tệp; phần Lab đã được hợp nhất logic L4 từ commit `3953f40`).

### 2.2. Bảo vệ 21 mục Git đang dở có sẵn
Trong repo đang có **6 tệp staged sẵn** (`notes/Quy_tac_chuan_hoa_van_phong_va_loc_nhat_ky_AI.md`, `reports/defense_20261115/GIAI_TRINH_DG56.md`, `KE_HOACH_BAO_VE.md`, `KHOANG_BOOTSTRAP.json`, `PHAN_TICH_DIEM_DA_KHOA.md`, `bootstrap_locked_scores.py`) và **15 tệp untracked có từ trước** (`8` `notebooks/*_Executed.ipynb` và `7` tệp trong `reports/defense_20261115/`).
- Tuyệt đối **không `git add -A`**, không reset/discard chúng.
- Commit riêng từng nhóm công việc hoàn chỉnh bằng `git commit --only -m "..." -- <danh-sách-tệp>`.

---

## 3. Sử dụng bộ Skill & Workflow đã tinh gọn sẵn

Trong `C:\Users\LAPTOP T&T\.gemini\config\skills\` đã lọc còn **20 skill cốt lõi** và tạo **`deepface-pad-workflows`**:
- **Giai đoạn A (Tinh gọn repo & Chuẩn hóa đầu mối SSOT):**
  - `vietnamese-tech-writing`: tinh gọn `README.md` ngắn điều hướng về `docs/research/SOURCE_OF_TRUTH.{md,json}` đã dựng sẵn (tận dụng cấu trúc sẵn có theo nguyên tắc 3 lớp tối giản tham khảo từ `1.md`, `5.md` và `RESEARCH_FRAMEWORK_v1.1.md`: Lớp 1 `AGENTS.md` + `README.md` -> Lớp 2 `docs/research/SOURCE_OF_TRUTH.{md,json}` -> Lớp 3 `src/`, `configs/`, `scripts/`, `tests/`, `notebooks/`, `reports/`, `evidence/`; không copy máy móc tên tệp mẫu hay tạo thêm thư mục trùng lặp; cập nhật trạng thái 3 thư mục bảo vệ cũ đã chuyển D ở `goi-nguon-sau-hop-nhat-20261129-000257`).
  - `kv-kiem-tra-chong-bia` + `scientific-critical-thinking`: kiểm tra số liệu/diễn giải khi hợp nhất từ `docs/research/` và `DeepFace-PAD-Final-Workspace`, không biến lịch sử di chuyển tệp thành nội dung nghiên cứu.
  - `deep-reader`: chỉ dùng để tra đoạn cụ thể nếu cần đối chiếu nguồn dài.
- **Giai đoạn B (Hoàn thiện hồ sơ bảo vệ sau khi có Ep 200 Test):**
  - Chạy **Pipeline 2** (`deepface-pad-workflows/references/02-reviewer-response-pipeline.md`) để tách **02 bản Giải trình độc lập**.
  - Chạy **Pipeline 1** (`deepface-pad-workflows/references/01-paper-report-pipeline.md`) để hoàn thiện **Báo cáo cuối kỳ DUT** + **Paper IEEE** (áp dụng `notes/Quy_tac_chuan_hoa_van_phong_va_loc_nhat_ky_AI.md`: xóa sạch đường dẫn Drive/Colab, SHA-256, run ID nội bộ, lệnh CLI/test, câu tự răn đe AI và bỏ bôi vàng `#FFF3C4`).
  - Sau khi người dùng duyệt nội dung: xuất bộ PDF/PPTX, ghép **01 bản PDF in** (`Báo cáo trước + Paper ở cuối`, không bìa gương) và sắp xếp 6 thư mục nộp chuẩn Drive Nhóm 01 (`Report_Final`, `Paper & Giải trình`, `Paper Tham khảo`, `Slide`, `Source Code`, `Dataset & Hướng dẫn`).

---

## 4. Các bước triển khai ngay khi bắt đầu phiên mới

1. **Khảo sát nhanh & Đo mốc đầu phiên:**
   - Đọc `AGENTS.md`, `docs/handoffs/CURRENT.md`, `docs/research/SOURCE_OF_TRUTH.md` (và `SOURCE_OF_TRUTH.json`), chạy `git status --short`.
   - Đo lại 3 số liệu: tổng tệp vật lý ngoài `.git`, tệp dự án (loại `.venv`, `node_modules`, `__pycache__`, `.pytest_cache`), và tệp tracked.
2. **Thực hiện Giai đoạn A theo từng nhóm hoàn chỉnh:**
   - Lập nhóm các bản cũ/nháp/render/preview/ZIP lịch sử (lưu ý 2 ZIP `DeepFace-PAD-*-source.zip` có nội dung khác nhau: 722 mục/35 ckpt vs 195 mục/0 ckpt), hỏi nhanh nếu có bản paper chính chưa chốt.
   - Chuyển từng nhóm dư sang `D:\DeepFace-PAD-Quarantine\...` giữ nguyên cây đường dẫn, kiểm **SHA-256 trước/sau**, ghi nhật ký trên D.
   - Dọn các ghi chú/trạng thái phân tán trùng với `docs/research/SOURCE_OF_TRUTH.md`, viết `README.md` ngắn điều hướng về SSOT, sửa các tham chiếu/test bị ảnh hưởng, chạy `pytest` xác minh, `git commit --only` từng nhóm.
3. **Chuyển sang Giai đoạn B khi người dùng báo Colab Ep 200 Test xong:**
   - Kiểm tra `test_metrics.json` & `test_scores.csv` mới trên `G:\My Drive\face-pad-lab\...`, cập nhật trực tiếp vào `docs/research/SOURCE_OF_TRUTH.{md,json}` và chạy `pytest tests/test_source_of_truth.py`.
   - Chạy Pipeline 2 & Pipeline 1 của `deepface-pad-workflows` hoàn thiện hồ sơ nộp bảo vệ và trình người dùng duyệt trước khi xuất bản in PDF/PPTX.
4. **Khi kết thúc đợt tinh gọn:** chuyển `prompts/BAN_GIAO_ANTIGRAVITY.md`, `prompts/PROMPT_SESSION_MOI_ANTIGRAVITY.md` và tài liệu migration còn dư sang D; báo cáo đầy đủ số tệp trước–sau, bộ tài liệu giữ, các nhóm đã chuyển D, kết quả `pytest` và các điểm chờ người dùng duyệt.

---

## 5. Nguồn tham chiếu khi cần

- Nhật ký dọn & quarantine trước đó: `D:\DeepFace-PAD-Quarantine\consolidate-20261128-db11a07f` và `D:\DeepFace-PAD-Quarantine\skills-antigravity-20261129\pruning-manifest-20261129.json`.
- Bộ kiểm toán gốc 7 tệp: `C:\Users\LAPTOP T&T\VIOLETTA\Documents\DeepFace-PAD-Final-Workspace`.
- Thư mục Drive Nhóm 01 (đích nộp hồ sơ): `https://drive.google.com/drive/u/0/folders/1WpSuTzrI8aROE5OMfIrGIrD_HIi54I8L`.
- Drive thực nghiệm Epoch 200 Test (sẽ có output sau khi Colab xong): `G:\My Drive\face-pad-lab\cdcn-prnet-train-pilot-p1\locked-test-p1\epoch-0200-attempt-1795853596942624587`.
