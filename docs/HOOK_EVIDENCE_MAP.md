# Liên hệ bảng kết quả với bằng chứng

## Phạm vi

Tài liệu này nối các bảng kết quả hiện hành trong báo cáo, paper và slide
với bằng chứng đã khóa. [HOOK_EVIDENCE_MAP.json](HOOK_EVIDENCE_MAP.json) chứa
đường dẫn đầy đủ, khóa JSON và SHA-256 của từng nguồn cho sáu cấu hình.
Các hash đã đối chiếu với manifest; mỗi CSV test có 360 dòng video.

Giao thức là CASIA development, seed 42. Ngưỡng và cấu hình được chọn từ
validation. E3 vẫn là cấu hình được chọn. Không chọn lại bằng kết quả test.

## Từ run đến bảng tổng hợp

Mỗi run có `test_scores.csv`, `test_metrics.json` và `threshold.json` trong
`artifacts/round5-test-audit-20261016/<run_id>/`. Không dùng CSV frame thay
cho CSV video. Mã run đầy đủ nằm trong JSON đi kèm.

| Cấu hình | Khóa trong báo cáo tổng hợp | Vị trí CSV validation |
| --- | --- | --- |
| E0 | `runs.E0` | `evidence/face-pad/runs/<run_id>/val_scores.csv` |
| Official E1 | `runs.E1` | Cùng vùng evidence/face-pad/runs, đúng run Official CDCN. |
| E2 frozen head | `runs.E2` | Cùng vùng evidence/face-pad/runs, đúng run HEAD_FROZEN. |
| E3 joint BCE | `runs.E3` | `evidence/face-pad/runs/<run_id>/val_scores.csv` |
| E3b staged BCE | `runs.E3b` | Cùng vùng evidence/face-pad/runs, đúng run E3B. |
| E4 staged focal | `runs.E4` | Cùng vùng evidence/face-pad/runs, đúng run E4. |

Báo cáo tổng hợp máy đọc là
`reports/ROUND_5_TEST_RESULTS_2026-10-16.json`. Mỗi khóa giữ run_id,
threshold, metric và số video lỗi. Bản Markdown cùng tên dùng để đọc.
Nguồn chọn E3 và kết quả validation là
`reports/ROUND_5_FULL_VALIDATION_2026-10-16.json` và bản Markdown tương ứng.
Bằng chứng các lượt trước nằm trong `RESEARCH_AUDIT_ROUNDS_1_4_2026-10-16`.

## Từ bảng tổng hợp đến nơi trình bày

| Nơi dùng | Nguồn và kiểm tra |
| --- | --- |
| Báo cáo học phần: bảng so sánh E0–E4 và lựa chọn validation | `reports/bao_cao_cuoi_ky/ban_thao/BAO_CAO_CUOI_KY.md`; `tests/test_final_report_completed.py` đối chiếu JSON test và validation. |
| Paper: bảng so sánh E0–E4 | `reports/paper_round5/PAPER.md`; `tests/test_round5_paper.py` đối chiếu JSON test. |
| Hai Word đã nhận | `reports/ACADEMIC_EDIT_INVARIANTS_2026-10-19.json`; `tests/test_academic_manuscripts.py` giữ số và thành phần tài liệu. |
| Slide Marp: bảng test và validation | `reports/slides_round5/Bao_cao_DeepFace_PAD.md`; `tests/test_marp_report.py` đối chiếu hai JSON và hash nguồn asset. |
| Slide các lượt 1–4 | `tests/test_presentation_evidence.py`; giữ riêng bằng chứng Official E1, E1-Lite và E2. Không đưa E1-Lite vào bảng kết quả chính. |
| Tệp xuất Word/PPTX còn khớp nguồn hay không | `.codex/publication_baseline.json` nối đường dẫn nguồn và builder với bản xuất đã nhận; freshness báo STALE khi nguồn đổi. |

APCER, BPCER và ACER có thể được lưu dạng tỷ lệ trong JSON và hiển thị
dạng phần trăm trong bảng. Đơn vị phải được ghi cùng bảng. Giữ 270 video
attack và 90 video live của split test này. Không gộp chỉ số validation
với test hoặc số đo video với frame.

## Quy tắc khi phát hiện lệch

Đọc đúng khóa JSON, run_id và CSV trước khi kết luận sai số. Phân biệt làm
tròn với thay đổi giá trị. Không sửa số hoặc baseline chỉ để làm test xanh.

Nếu cần sửa tài liệu đã khóa, tạo phiên bản mới theo yêu cầu biên tập.
Render và xem lại trang trước khi nhận bản xuất mới. Nguồn ảnh và provenance
phải được đối chiếu trước khi thay hình. Tác vụ hooks này không thay hình,
biên tập Word hoặc chuyển dữ liệu sang ổ khác.
