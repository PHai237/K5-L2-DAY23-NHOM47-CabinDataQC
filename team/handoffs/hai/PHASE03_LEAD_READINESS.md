# PHASE 03-LEAD — Integration Readiness

Ngày 09/12/2026 (GMT+7). Người được hỗ trợ: Hải, Lead NHOM47/L2. Phạm vi: công cụ review/regression/evidence và checklist; chưa giải TODO, merge PR, commit/push hoặc tạo kết quả CAB-B01 chính thức.

## Repository và căn cứ

Checkout lead/integration, HEAD 2ca0f79638ea1f7198d0eb30f3ac891aac4a7d2b, đúng scaffold đã duyệt. Origin fetch/push là HTTPS fork PHai237/K5-L2-DAY23-NHOM47-CabinDataQC.git. Working tree ban đầu sạch. GitHub REST ref xác nhận remote lead/integration cùng SHA; truy vấn main hiện tại bị timeout, tracking main local vẫn là scaffold. Không sửa remote/ref/branch, không đọc lời giải nhóm khác.

Đã đọc prompt/task Lead, ownership/interface/acceptance, RULES/RUBRIC/SUBMISSION, bảng mã, cabin_chuan và source liên quan; đọc mẫu issue list, Ô4, prompt AI và cá nhân. Contract và các file này không bị sửa.

## Công cụ và cách dùng

Điểm sử dụng: [team/tools/README.md](../../tools/README.md).

| File | Công việc |
| --- | --- |
| team/tools/review_pr.py | Metadata base/head/repo/SHA, ancestry, ownership diff và lịch sử kể cả thay rồi revert, git diff --check, artifact/Ô5/secret pattern, đủ handoff và test file; không checkout/chạy PR |
| team/tools/integration_regression.py | Nhiều lần cùng process và CLI, collector độc lập, FLAGS/L không bị mutate, schema/mã QC, routing cũ/thay thế độc quyền, hash input/source/report; không cố định số cờ |
| team/tools/report_support.py | Đọc/validate đúng bảy cột, fingerprint/hash/flag ID, phân loại nhóm mã; không sửa business API |
| team/tools/report_readiness.py | Tổng hợp domain/rule/severity, hàng chờ và toàn bộ OMS cao, binding report/evidence, issue thiếu trường/không khớp/stale/trùng; compare phiên bản không auto carry-over |
| tests/test_lead_readiness.py | Fixture nhân tạo độc lập, test policy/Git history, report/evidence/coverage và regression âm/dương |
| team/tools/CI_PROPOSAL.md | Kiểm tra Actions và đề xuất quyền đọc; chưa có workflow runnable |
| team/handoffs/hai/READINESS_CHECKLIST.md | Checklist PR/rubric chưa tick, không là chứng nhận đã kiểm |

Ví dụ lệnh từ gốc (N là số PR thật):

```powershell
.\.venv\Scripts\python.exe team/tools/review_pr.py --member duong --pr N --out local/lead/pr-N/audit.json
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe team/tools/integration_regression.py --lot luyen/CAB-L01 --out-dir local/lead/run-next/luyen
.\.venv\Scripts\python.exe team/tools/integration_regression.py --lot lo/CAB-B01 --out-dir local/lead/run-next/b01
.\.venv\Scripts\python.exe team/tools/report_readiness.py prepare --report local/lead/run-next/b01/cli_1.csv --out-dir local/lead/run-next/queue
.\.venv\Scripts\python.exe team/tools/report_readiness.py check-issues --report local/lead/run-next/b01/cli_1.csv --issues local/lead/issue_fragment.csv --bindings local/lead/review_bindings.csv
.\.venv\Scripts\python.exe team/tools/report_readiness.py compare --previous local/lead/run-next/queue/summary.json --report local/lead/run-later/b01/cli_1.csv
```

Chọn output folder mới, không ghi đè evidence cũ. Convention của tool cho binding/decision/tọa độ nằm trong README, không sửa schema issue_list hay quy định lab. Exit của policy/regression không thay nghiệm thu nghiệp vụ/kiểm tay.

## Kết quả đã chạy thật

- Full unittest: **47 PASS**, 0 fail/error: 15 test đã có giữ nguyên +32 test Lead mới. Không đụng test riêng thành viên. Có test zero/2/37 cờ để chứng minh regression không ép baseline 30.
- Test chạy Git trên repo tạm nhân tạo: head/base hợp lệ pass, shared edit/revert/secret trung gian/mất handoff/whitespace bị bắt; merge kế thừa file base đã review không bị coi nhầm là sửa ngoài ownership.
- CAB-L01: 3 lần cùng process, 2 CLI; collector riêng, L/FLAGS không đổi, CSV bytes tái lập. Hiện scaffold vẫn 30 cờ; grader luyện 8TP/22FP/0 trùng, precision bắt buộc 26,7%, recall 30,8% (8/26), nâng cao 0/5. Đây là ghi nhận scaffold, không là acceptance count cho implementation.
- CAB-B01 smoke local: 3 lần cùng process, 2 CLI, cùng các gate trên đạt; 64 cờ baseline. Chỉ output local/lead/readiness/b01-smoke, không có GT metrics và không tạo ket-qua/report_CAB-B01.csv.
- Routing thực tế mỗi lô: basic consent=1, TODO-1=0; basic identity=1, advanced identity=0. Test synthetic kiểm cả mode mới và phát hiện double-run. Không bật mode hay viết TODO giúp thành viên.
- Tổng hợp smoke report: hồ sơ 59, DMS 2, OMS 3; tất cả 64 mức cao; nhóm mã bắt buộc64/điểm cộng0. Phân nhóm mã không là matching GT, tên/GPS advanced có thể khớp lỗi bắt buộc theo grader.
- Hàng chờ có đúng 3 OMS cao; mọi manual_status=chua_kiem. Audit với issue list rỗng cho 0 cờ đã kiểm, coverage chưa đạt, cả ba OMS cao chưa kiểm và thiếu mẫu cả ba domain. Không tạo bằng chứng hoặc reviewer giả.
- Compare hai CLI report smoke: bytes/hash giống nhau, không thêm/mất flag; vẫn không tự carry-over xác nhận. Test sửa chi_tiet/mức/evidence/hash phát hiện stale/không khớp.
- Snapshot SHA256: **137/137 file tracked gốc không đổi**, gồm 93 file luyen/lo và toàn bộ src, grader, guideline, contract, module/test hiện có. CLI trợ giúp cả ba tool hoạt động. Đã đọc UTF-8 và kiểm link tài liệu.

Lần test Lead đầu có một fixture fail vì repo tạm core.autocrlf=false còn Python ghi CRLF, khiến git diff --check nhận CR cuối dòng là whitespace. Đã sửa cách ghi fixture thành LF, giữ nguyên assertion/policy; full suite cuối pass. Không sửa expected để che lỗi. Log và manifest nằm local/lead/readiness/tests.log, integrity.json, luyen/regression.json, b01-smoke/regression.json, b01-queue/summary.json, empty_issue_audit.json; tài liệu này giữ số liệu đủ review cho người không có local.

## GitHub Actions và PR hiện có

Fork public. Read-only API đã trả Actions enabled=true, allowed_actions=all, sha_pinning_required=false; workflow permissions mặc định read, không cho approve PR; workflows total_count=0. API PR mở base lead/integration trả [] tại thời điểm truy vấn, nên chưa review một PR thành viên thật. Test review dùng metadata/repo fixture riêng, không giả lập PR nhóm đang tồn tại.

Có lỗi DNS/timeout ở vài lần gọi Git/gh; đã lấy được metadata và ref integration bằng những request thành công. Không thay cấu hình mạng/Git để làm kiểm tra lần này. Remote main live chưa refresh được; không có thao tác push nên không ảnh hưởng trạng thái publish. Hướng dẫn CI dẫn tài liệu GitHub chính thức, đề xuất pull_request/quyền đọc, policy tool từ base đã review và unittest sau policy; không tạo .github/workflows, không đổi settings/branch protection hay chạy workflow có quyền ghi.

## Checklist review PR và rubric

Chi tiết tại [READINESS_CHECKLIST.md](READINESS_CHECKLIST.md), hiện chưa tick. Chuỗi nghiệm thu: đúng repo/branch/SHA → ownership/secret/artifact/handoff → đọc nghiệp vụ/test → unittest/regression → grader luyện → kiểm chéo và evidence thật → reconcile report cuối/OMS cao → Ô4/AI/cá nhân/Ô5 theo rubric. Không tự merge sau khi tool pass.

Hải review Dương; Dương review Hùng; Hùng review Hạ; Hạ review tích hợp Hải, Hải final review. Cần >=20 cờ xác nhận và toàn bộ OMS cao report cuối, mẫu phần còn lại/mẫu ngoài cờ, guideline/ảnh hoặc tọa độ/bảng khóa cột, quyết định và người/việc. Các mốc 40/25/20/10/5 +10 và giới hạn báo GT CAB-B01 đã được đưa vào checklist, không điền Ô4/cá nhân/Ô5 thay người học.

## File, quyết định và readiness

Thay đổi chỉ là **9 file mới**: 4 Python tool, 2 tài liệu tool, 1 shared test, checklist và báo cáo này. Artifact/log/CSV/manifest thử đều trong local ignored. Không sửa file đã tracked, không stage vào index thật, không commit/push/merge hoặc tạo kết quả chính thức. Trước commit/push cần Hải review diff mới theo yêu cầu phiên này.

Sẵn sàng tiếp nhận PR ở chế độ local: policy đã có ca dương/âm, regression thực chạy hai lô, công cụ đối chiếu evidence đã chạy. Chưa có PR thật để xác minh end-to-end với nhánh thành viên, chưa có CI hoạt động và công cụ mới chưa publish cho người khác pull.

Hải cần quyết định: (1) review và cho phép commit/push bộ readiness ở phiên tiếp theo; (2) có cài CI quyền đọc và runner/thời điểm chạy code PR hay không; (3) xác nhận login, reviewer thực và thông tin cá nhân cần nộp; (4) thống nhất dùng sidecar binding/convention local hoặc điều chỉnh hỗ trợ fragment hợp lệ khác. Mọi bước merge/main/CI policy/LMS vẫn cần nhiệm vụ rõ, không tự suy ra từ readiness. Dừng PHASE 03-LEAD.
