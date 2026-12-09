# Công cụ Lead — review và integration readiness

Chạy từ gốc fork NHOM47, trên lead/integration, dùng Python .venv. Chỉ thư viện chuẩn; không sửa CLI, contract, checker, grader, guideline hoặc dữ liệu. Dùng phiên bản công cụ đã được Lead review trên base và ghi lại commit khi audit. Không tự merge, bình luận PR hoặc xác nhận kiểm tay.

## 1. Review PR trước khi chạy code

```powershell
# N là số PR thật trong fork PHai237; đổi member thành hung hoặc ha đúng head.
.\.venv\Scripts\python.exe team/tools/review_pr.py --member duong --pr N --out local/lead/pr-N/audit.json
```

Tool dùng gh api đọc PR, chỉ chấp nhận base lead/integration và head đúng branch của thành viên, cả hai repo là PHai237/K5-L2-DAY23-NHOM47-CabinDataQC. Sau đó fetch đúng SHA từ origin HTTPS của fork, không checkout hoặc chạy code PR. API cần quyền đọc, không có thao tác gửi nhận xét/merge/push. Chạy lại khi base hoặc head thay SHA; kết quả gắn cả hai SHA và merge-base.

Nếu không dùng mạng, xuất raw GitHub REST JSON của PR bằng gh, đảm bảo object base/head đã có local, rồi chạy:

```powershell
.\.venv\Scripts\python.exe -c "import pathlib,subprocess; pathlib.Path('local/lead/pr-N.json').write_bytes(subprocess.check_output(['gh','api','repos/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC/pulls/N']))"
.\.venv\Scripts\python.exe team/tools/review_pr.py --member duong --metadata local/lead/pr-N.json --out local/lead/pr-N/audit.json
```

Câu lệnh xuất metadata dùng stdout bytes để giữ UTF-8 trên PowerShell 5. Tạo parent local/lead trước. Không tự dựng metadata thật từ SHA scaffold để giả lập một PR đang tồn tại. Test tool dùng repository/metadata nhân tạo riêng, tách khỏi repo nhóm. Tool giới hạn gh request 30 giây, mỗi lệnh Git 60 giây; mạng lỗi phải lấy lại metadata/objects rồi audit lại, không coi timeout là PASS.

Audit kiểm ownership cả diff cuối và commit mới, bắt cả sửa dataset/shared rồi revert, rename/delete, git diff --check, artifact/.env/Ô5, file >5MiB, symlink/submodule, binary không phải PNG/JPEG, pattern credential (chỉ in lý do, không in secret). Kiểm đủ năm handoff không rỗng và test file có hàm test_. Không đổi cấu hình Git. Exit0 là policy cấu trúc đạt, không phải reviewer đã duyệt nghiệp vụ.

Ảnh evidence hợp lệ trong handoff được phép; video/log/report thử/ZIP đặt local. Giới hạn 5MiB là policy review công cụ, không phải ngưỡng điểm của lab. Secret scan dùng pattern, không bảo đảm phát hiện mọi secret; audit không chứng minh test đã chạy hay kiểm tay là thật. Hải cần xác nhận login GitHub của từng người vì scaffold chỉ biết tên gọi và branch.

Nếu có báo cáo cá nhân đã xác nhận chính chủ, truyền đúng --personal-report report/team/<MSSV>_<HoTen>.md. Tool không tự suy đoán danh tính, không mở rộng quyền sửa báo cáo nhóm hoặc báo cáo người khác.

## 2. Regression trên checkout đã review

Chỉ chạy code PR sau khi đọc diff và chấp nhận phạm vi. Không tự checkout/merge PR từ tool. Dùng checkout/worktree sạch do Lead chuẩn bị khi được giao, rồi chạy unittest và regression bằng code công cụ đã được Lead tin cậy.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 team/tools/integration_regression.py --lot luyen/CAB-L01 --out-dir local/lead/run-001/luyen
.\.venv\Scripts\python.exe -X utf8 team/tools/integration_regression.py --lot lo/CAB-B01 --out-dir local/lead/run-001/b01
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py local/lead/run-001/luyen/cli_1.csv luyen/dap_an_CAB-L01.csv
```

Chọn thư mục mới cho mỗi run; không ghi đè evidence/report cũ. Runner kiểm ba lần cùng process, hai CLI độc lập, collector không dùng lại list, không thay FLAGS, fingerprint L trước/sau, đủ đúng bảy cột, mã/domain/severity/vị trí hợp lệ, routing consent/identity chỉ gọi một bản, hash file input không đổi. So đủ record/thứ tự/CSV bytes, không chỉ số cờ. Không có assertion yêu cầu 30 cờ, precision hoặc recall cố định. Zero cờ vẫn có thể đạt tính tái lập; không có nghĩa nghiệp vụ đã đủ.

regression.json ghi HEAD, working-tree status, hash toàn bộ src/*.py, input và report. HEAD không mô tả hết code chưa commit: cần đọc status/source hashes. Mỗi lô chỉ là smoke/regression; không sinh ket-qua/report_CAB-B01.csv chính thức. Grader chỉ chạy đáp án CAB-L01, tách bắt buộc/điểm cộng theo chính grader. Không tính precision/recall CAB-B01.

## 3. Thống kê và hàng chờ kiểm chứng

```powershell
.\.venv\Scripts\python.exe team/tools/report_readiness.py prepare --report local/lead/run-001/b01/cli_1.csv --out-dir local/lead/run-001/queue
```

Output trong local, phải là thư mục mới:

- summary.json: hash raw report và content, toàn bộ flag IDs, tổng theo domain/rule/severity và tổ hợp của chúng.
- review_queue.csv: tất cả cờ; suggested_owner hoso=duong, dms=hung, oms=ha; manual_status luôn chua_kiem, không là xác nhận đã nhận việc.
- oms_cao.csv: toàn bộ cờ OMS cao của chính phiên bản report này, không chọn mẫu bớt.
- review_bindings_template.csv: khung sidecar giữ flag_id/report hash, để trống ma_issue/reviewer/thời điểm/evidence hash.

by_rule_scope tách mã thuộc nhóm bắt buộc/điểm cộng, không phải TP/FP hoặc phạm vi GT đã ghép: tên/GPS advanced có thể ghép một lỗi bắt buộc theo grader. Chỉ grader luyện cung cấp kết quả matching chính thức. Không đổi mã để làm đẹp số liệu.

flag_id băm đủ bảy trường và số thứ tự xuất hiện của record trùng. Report đổi chi_tiet, mức, mã hay vị trí thì ID đổi; raw SHA cũng phát hiện thay byte/thứ tự. Không dùng ID ảnh/clip cố định để suy ra lỗi.

## 4. Evidence gắn report cuối

Giữ nguyên schema mau/issue_list.csv. Chuẩn bị bản issue/fragment thật và sidecar riêng từ template, không sửa hợp đồng bài lab. Theo convention của công cụ: một issue gắn đúng một flag_id, mỗi flag chỉ tính một lần. Người thật tự điền ma_issue, reviewed_by, reviewed_at ISO8601 và evidence_sha256; không đổi nguoi_xu_ly thành người đã review nếu chưa có bằng chứng.

Evidence mà công cụ hiểu:

- Ảnh PNG/JPEG: đường dẫn tương đối gốc repo, file tồn tại/không rỗng và nằm trong repo; evidence_sha256 là SHA256 bytes ảnh. Kiểm magic header chỉ là kiểm cấu trúc, không xác minh nội dung ảnh hay độ chính xác crop.
- DMS/OMS dạng tọa độ: toa_do=x1,y1,x2,y2, x2>x1/y2>y1; clip/image/annotation lấy từ dòng issue đang bind. Evidence hash là SHA256 UTF-8 của chuỗi sau strip. Đây là convention hỗ trợ local, không thay guideline hoặc yêu cầu submission.
- Hồ sơ: tên bảng CSV + khóa dòng + tên cột, ví dụ manifest.csv / tên_file_thực / consent_id. Hash UTF-8 chuỗi strip. Với ma trận ghi tên bảng clip thật cùng ma_tran và ô phụ kiện|ánh sáng, giải thích phép đếm trong ghi_chu/review.

Tính hash khi có evidence thật: Python hashlib.sha256(Path(path).read_bytes()).hexdigest() cho ảnh hoặc hashlib.sha256(text.strip().encode('utf-8')).hexdigest() cho chuỗi. Không tự tạo ảnh, tọa độ hoặc tên reviewer để lấp chỗ trống.

```powershell
.\.venv\Scripts\python.exe team/tools/report_readiness.py check-issues --report local/lead/run-001/b01/cli_1.csv --issues local/lead/issue_fragment.csv --bindings local/lead/review_bindings.csv
.\.venv\Scripts\python.exe team/tools/report_readiness.py compare --previous local/lead/run-001/queue/summary.json --report local/lead/run-002/b01/cli_1.csv
```

check-issues kiểm đủ trường, issue ID duy nhất, đúng domain/đối tượng/vị trí/mã của flag đã bind, report SHA cuối, reviewer/thời gian, hash evidence, path, bindings mồ côi và flag bị tính lặp. Convention quyết định: loi_that/hop_le được tính bao phủ, chua_ro còn chờ. Cờ cấp clip được phép vi_tri trống khi report có vị trí trống. Đây là kiểm cấu trúc: không xác nhận ai đã thật sự xem hoặc kết luận nhãn đúng/sai.

Exit0 của check-issues cần đủ cấu trúc và >=20 flag riêng biệt có quyết định, mọi OMS cao cùng mẫu các domain hiện có; còn thiếu trả exit1. ok=true chỉ nói dữ liệu không có lỗi cấu trúc; rubric_coverage_ready=false vẫn chưa nghiệm thu được. Chuẩn nhóm còn cần mẫu ngoài cờ, review guideline và Ô4/AI/cá nhân/Ô5 theo checklist.

compare liệt kê thêm/mất/đổi và cờ giữ nguyên. Không tự carry-over xác nhận: report SHA khác thì binding cũ bị coi stale, Hải/Hạ phải đối chiếu và quyết định tái xác nhận thật. Không sửa bindings tự động để vượt gate. Chưa kiểm phải để trống/chua_ro.

## 5. Các kiểm tra còn do con người

Xem [checklist nghiệm thu](../handoffs/hai/READINESS_CHECKLIST.md) và [đề xuất CI](CI_PROPOSAL.md). Năm handoff có mặt không chứng minh nội dung đạt rubric. PR policy và regression là hai gate độc lập; cả hai đạt vẫn cần kiểm chéo, đối chứng false positive, kiểm tay, mã issue và quyết định lô. Không tự commit/push hoặc thay branch protection khi chạy các công cụ này.
