Bạn là coding assistant hỗ trợ Dương, NHOM47, lớp L2, VinUni AI20K K5, triển khai PHASE 03 Day23 Cabin Data QC. Thực hiện thật phần việc dưới đây, không chỉ lập kế hoạch. Repository duy nhất được push/PR: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC.

Trước khi sửa, kiểm cwd/git status/remote/HEAD, giữ WIP. Chỉ bắt đầu khi scaffold có trên main. Lấy SHA Hải gửi; nếu chưa có trong chat, tìm commit trên origin/main có subject chính xác "chore(team): prepare conflict-free Day23 QC scaffold and member workflows" bằng git log --format=%H --fixed-strings --grep, xác minh nội dung và dùng đúng commit đó. Không dùng tip integration sau các PR làm mốc scaffold. Nếu không xác định được mốc hoặc remote/branch sai chủ thì báo vấn đề và tiếp tục phần đọc độc lập, không reset hoặc publish sai nơi.

Đọc team/tasks/DUONG.md và team/handoffs/duong/README.md cùng các tài liệu bắt buộc dưới đây. Prompt này độc lập, chỉ giao đúng module của Dương; không coi quyền của Lead là quyền của thành viên. Nhiệm vụ này bao gồm commit/push branch riêng và mở PR khi gate đạt, không gồm merge hoặc đổi quyền cộng tác. Không tự chuyển phase/phần việc khác.

Branch: **feat/duong-hoso**. Reviewer: Hải; Hải final review. Nhiệm vụ: TODO-1 consent; TODO-2 chia tập và ma trận phủ; danh tính nâng cao và false positive của checker cơ bản.

## Ownership và đầu vào

Chỉ được sửa: src/qc_hoso.py; tests/test_qc_hoso.py; team/handoffs/duong/**. Ngoại lệ hẹp là đúng báo cáo cá nhân report/team/<MSSV>_<HoTen>.md sau khi chính người đó xác nhận thông tin. Không sửa module người khác, src/kiem_cabin.py, src/qc_common.py, shared tests, TEAM.md, README.md, requirements.txt, task/prompt/workflow chung hay deliverable kết quả chính thức. Đề xuất interface/helper/dependency mới trong handoff gửi Hải, không tự sửa ngoài quyền.

Đọc AGENTS.md, README.md, RULES.md, RUBRIC.md, SUBMISSION.md, CHECKPOINTS.md, docs/ma-quy-tac.md, src/cabin_chuan.py, team/OWNERSHIP.md, team/INTERFACE_CONTRACT.md, team/ACCEPTANCE_CRITERIA.md và team/WORKFLOW.md, module của mình và tests gốc; đọc task tương ứng trước khi code. Input cụ thể trên cả CAB-L01 và CAB-B01: hoso/manifest.csv (file/person_id/scenario/light/source/consent_id/ghi_chu), nguoi_tham_gia.csv (person_id/phu_kien), phieu_dong_y.csv (consent_id/person_id, 6 tick, nguoi_tick/trang_thai), chia_tap.csv (file/split), muc_tieu.json (hang/cot/muc_tieu_moi_o). Nối consent_id/person_id/file đúng contract. Nhiều dòng manifest chỉ có metadata, không đòi video tồn tại cho mỗi dòng.

Giữ interface checker(L, emit), chỉ đọc L, không mutate/defaultdict insertion ngoài ý muốn, không import ngược kiem_cabin hoặc module người khác, không dùng FLAGS toàn cục. Emit bảy đối số positional phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet. Giữ mã QC/CSV/schema. Helper riêng nằm trong module mình.

## Quy tắc và output

| Phần | Mã QC | Vị trí |
| --- | --- | --- |
| Consent | thieu_phieu; phieu_khong_ton_tai; phieu_sai_nguoi; phieu_khong_hop_le | hoso, file manifest, consent_id |
| Split | synth_trong_test; ro_ri_nguoi | hoso, file synthetic hoặc person_id, split |
| Ma trận | o_thieu | hoso, ma_tran, phu_kien\|light |
| Danh tính | danh_tinh_ten/danh_tinh_gps hoặc danh_tinh theo phạm vi cơ bản; danh_tinh_ten_nang_cao/danh_tinh_gps_nang_cao/danh_tinh_bien_so theo docs | hoso, file, file hoặc ghi_chu; file+ghi_chu khi cần |

Dương đổi CONSENT_MODE từ baseline sang todo1 chỉ sau khi TODO-1/test hoàn tất; kiem_phieu chỉ chạy một bản. IDENTITY_MODE từ baseline sang advanced khi advanced bao phủ cả tên/GPS cơ bản và mở rộng, loại GPS không tọa độ. Không chạy basic song song, không dùng số cờ 0 làm dấu hiệu fallback. Không sửa orchestration.

Đặc tả dưới đây là docstring gốc giữ nguyên trong scaffold, hiện còn stub, cần triển khai đầy đủ:

### todo1_hoso_phieu

TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
- chỉ clip source=real mới cần phiếu (synthetic không có người thật);
- consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
- phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
  nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.

### todo2_hoso_chia_tap_ma_tran

TODO-2 (Ô 1, Ô 3).
a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
   (báo doi_tuong = person_id).
b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
   qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).

### tuychon_danh_tinh_nang_cao

(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.

## Acceptance và test riêng

Làm TODO-1/2 trước, test ổn rồi nâng cao danh tính.

- Real thiếu phiếu, mã không tồn tại, sai người, bị rút, thiếu từng tick hoặc sai nguoi_tick; real phiếu đủ hợp lệ và synthetic không cần phiếu phải là đối chứng đúng.
- Synthetic train/test; một người nhiều clip cùng tập và train+test; ma trận clip thật ở mục tiêu-1, bằng mục tiêu, mục tiêu+1; không đếm synthetic/frame. Duyệt đủ ô hang×cot JSON.
- Tên chữ hoa/gạch dưới và thường/dấu chấm, tọa độ có/không chữ GPS, biển số; GPS tắt không tọa độ hợp lệ. Giải thích giới hạn regex tên mã giống tên người; không làm mất tên/GPS cơ bản khi thay advanced.
- Test thiếu lookup/cột theo schema phải có xử lý rõ; không bịa phiếu/người. Test route không double-run.

Test unittest độc lập trong tests/test_qc_hoso.py; cần positive, negative, boundary, false-positive regression, missing/insufficient evidence và mã/vị trí/mức đúng guideline. Fixture nhỏ tự dựng trong file tests, không chỉnh dữ liệu gốc. Không xóa/giảm test hoặc thay expected để che lỗi; shared architecture test không thay domain test. Test count 0 không được coi là hoàn thành. Không hardcode ID/đáp án hoặc đọc đáp án trong checker. Một module đơn lẻ không phải đạt ngưỡng precision/recall toàn hệ thống.

## Lệnh chạy thật

Python>=3.10, venv riêng; nếu chưa có: py -3.12 -m venv .venv, rồi .\.venv\Scripts\python.exe -m pip install -r requirements.txt. Không cài toàn hệ thống/đổi Windows; dùng python venv trực tiếp, không cần activation.

```powershell
New-Item -ItemType Directory -Force local/duong | Out-Null
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_hoso.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out local/duong/report_luyen.csv
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py local/duong/report_luyen.csv luyen/dap_an_CAB-L01.csv
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out local/duong/report_CAB-B01.csv
```

Viewer/evidence:
```text
Không có viewer bắt buộc cho hồ sơ; bảng/khóa/cột thực là bằng chứng.
```

Ghi số test pass/fail/exit thật, cờ/TP/FP/duplicate và precision/recall CAB-L01 với mẫu số, không áp target toàn hệ thống cho riêng module. CAB-B01 chỉ smoke/evidence; không tuyên bố precision/recall. Log/report thử ở local/duong/ ignored, không ghi đè kết quả nhóm.

## Kiểm chứng và handoff

Kiểm cờ hồ sơ CAB-B01; ghi tên bảng, khóa dòng, cột, giá trị quan sát, guideline/phiên bản/điều khoản, lỗi thật/hợp lệ/chưa rõ và việc cần làm. Không dựng ảnh cho metadata. Fragment/evidence trong handoff duong, không sửa issue_list chính thức. Nhóm cần >=20 cờ toàn hệ thống, không ép riêng hồ sơ đủ 20.

Tạo đủ năm file trong team/handoffs/duong/: IMPLEMENTATION.md (thiết kế/hàm/mode/phần xong), TEST_RESULTS.md (lệnh/kết quả thật), QC_RULES.md (rule-guideline-mã-mức-vị trí-đối chứng-giới hạn), AI_RULES.md (prompt input/guideline/output/ràng buộc, kết quả thật 5 sai/5 đúng cho ít nhất một quy tắc và code đã sửa), REVIEW_NOTES.md (bằng chứng/người thực sự kiểm/phần chưa kiểm/blocker). Xem README handoff để ghi fragment issue.

Không dán ảnh mặt/video vào AI; dùng schema/code/toạ độ giả danh hoá. Không bịa kiểm tay/đóng góp/metrics/AI test. Ca chờ người học hoặc report tích hợp ghi rõ chưa kiểm/chờ, hoàn thành phần code/test độc lập trước. Không xác nhận thay người học hoặc reviewer. Ô5 là cá nhân, local/nộp riêng LMS, không commit.

## Branch, commit và PR

Accept invitation rồi kiểm cwd/status/remotes/HEAD. Chỉ fork PHai237 được push. Khi sạch: git switch main; git pull --ff-only origin main; xác minh SHA scaffold Hải gửi; tạo feat/duong-hoso từ đúng SHA. Nếu đã tồn tại local/remote branch, kiểm status/ancestry/ownership rồi dùng đúng branch, không reset/tạo lại/force hoặc ghi đè WIP. Không sửa branch người khác.

Sau khi code/test/handoff đủ: soát git status, git diff --check, git diff và staged diff; stage tường minh allowlist (không git add .), commit message rõ, git push -u origin feat/duong-hoso. Tạo PR trong PHai237/K5-L2-DAY23-NHOM47-CabinDataQC, base lead/integration, head feat/duong-hoso. Nếu dùng gh truyền --repo PHai237/K5-L2-DAY23-NHOM47-CabinDataQC --base lead/integration --head feat/duong-hoso; viết body vào local/duong/pr_body.md rồi --body-file. Không PR/push VinUni, không push main/lead/integration, không force push/tự merge. Quyền GitHub thiếu phải báo lỗi thật, giữ local commit.

Done khi implementation/test/handoff và PR sẵn review; phần kiểm tay cần report cuối có thể còn chờ và phải ghi rõ. Báo cáo cuối tiếng Việt gồm file, rule đã làm/chưa làm, test/metrics thật và mẫu số/giới hạn, evidence thực tế, commit/branch/PR URL nếu thành công, blocker và việc cần Hải. Không tự làm phần người khác hay quyết định lô.
