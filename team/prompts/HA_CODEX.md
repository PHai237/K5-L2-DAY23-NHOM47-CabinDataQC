Bạn là coding assistant hỗ trợ Hạ, NHOM47, lớp L2, VinUni AI20K K5, triển khai PHASE 03 Day23 Cabin Data QC. Thực hiện thật phần việc dưới đây, không chỉ lập kế hoạch. Repository duy nhất được push/PR: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC.

Trước khi sửa, kiểm cwd/git status/remote/HEAD, giữ WIP. Chỉ bắt đầu khi scaffold có trên main. Lấy SHA Hải gửi; nếu chưa có trong chat, tìm commit trên origin/main có subject chính xác "chore(team): prepare conflict-free Day23 QC scaffold and member workflows" bằng git log --format=%H --fixed-strings --grep, xác minh nội dung và dùng đúng commit đó. Không dùng tip integration sau các PR làm mốc scaffold. Nếu không xác định được mốc hoặc remote/branch sai chủ thì báo vấn đề và tiếp tục phần đọc độc lập, không reset hoặc publish sai nơi.

Đọc team/tasks/HA.md và team/handoffs/ha/README.md cùng các tài liệu bắt buộc dưới đây. Prompt này độc lập, chỉ giao đúng module của Hạ; không coi quyền của Lead là quyền của thành viên. Nhiệm vụ này bao gồm commit/push branch riêng và mở PR khi gate đạt, không gồm merge hoặc đổi quyền cộng tác. Không tự chuyển phase/phần việc khác.

Branch: **feat/ha-oms**. Reviewer: Hùng; Hải final review. Nhiệm vụ: TODO-6 seatbelt mask; TODO-7 pose 17 điểm; OMS nâng cao theo vùng ghế và quan hệ person/child_seat/belt.

## Ownership và đầu vào

Chỉ được sửa: src/qc_oms.py; tests/test_qc_oms.py; team/handoffs/ha/**. Ngoại lệ hẹp là đúng báo cáo cá nhân report/team/<MSSV>_<HoTen>.md sau khi chính người đó xác nhận thông tin. Không sửa module người khác, src/kiem_cabin.py, src/qc_common.py, shared tests, TEAM.md, README.md, requirements.txt, task/prompt/workflow chung hay deliverable kết quả chính thức. Đề xuất interface/helper/dependency mới trong handoff gửi Hải, không tự sửa ngoài quyền.

Đọc AGENTS.md, README.md, RULES.md, RUBRIC.md, SUBMISSION.md, CHECKPOINTS.md, docs/ma-quy-tac.md, src/cabin_chuan.py, team/OWNERSHIP.md, team/INTERFACE_CONTRACT.md, team/ACCEPTANCE_CRITERIA.md và team/WORKFLOW.md, module của mình và tests gốc; đọc task tương ứng trước khi code. Input cụ thể trên cả CAB-L01 và CAB-B01: oms/instances_default.json (images/categories/annotations; bbox x,y,w,h; segmentation polygon; attributes seat/age/belt/can_review/part), pose_points.csv (image_id/person_ann_id/point/x/y/occluded/outside/scope), so_do_ghe.json, ảnh OMS. Nối pose.person_ann_id với annotation.id; L.pose keys int, row flags/toạ độ còn str. Dùng PIL/numpy đã có, không thêm dependency.

Giữ interface checker(L, emit), chỉ đọc L, không mutate/defaultdict insertion ngoài ý muốn, không import ngược kiem_cabin hoặc module người khác, không dùng FLAGS toàn cục. Emit bảy đối số positional phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet. Giữ mã QC/CSV/schema. Helper riêng nằm trong module mình.

## Quy tắc và output

| Phần | Mã QC | Vị trí |
| --- | --- | --- |
| TODO-6 | thieu_mat_na; mat_na_phu_tay; mat_na_trung | oms, image_id, ann=<id> hoặc ann=<id>;<id> |
| TODO-7 | thieu_pose; pose_occ_out; pose_thieu_scope; pose_dao_lr | oms, image_id, ann=<person_id> |
| OMS nâng cao | belt_khong_can_cu; ghe_tre_lech; ghe_tre_khong_tre; seat_theo_hong | oms, image_id, annotation liên quan |

Giữ logic oms_bai1_co_ban gốc. Camera trần thấy S1–S5, S1/S3 ở phải ảnh; lấy vung_ghe từ JSON lô. Person+child_seat cùng ghế, adult bế child có thể hợp lệ. Child can_review=true đúng guideline. Visible có tọa độ, không Occ/Outside. Vai/hông theo ảnh; không cờ cổ tay chéo. Mask chỉ pixel nhìn thấy, không dùng bbox thay polygon. Child_seat không trẻ chỉ ứng viên thấp, cần mở ảnh phân biệt ghế trống/thiếu nhãn.

Đặc tả dưới đây là docstring gốc giữ nguyên trong scaffold, hiện còn stub, cần triển khai đầy đủ:

### todo6_bai2_mat_na

TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
- person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
- cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
- hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).

### todo7_bai4_pose

TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
- person không có skeleton nào;
- điểm vừa occluded=1 vừa outside=1;
- dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
- L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.

### tuychon_oms_nang_cao

(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh).

## Acceptance và test riêng

Làm TODO-6/7 trước optional OMS; phân biệt phát ứng viên với kết luận kiểm tay.

- Fastened thiếu/có diagonal đúng ghế; không lấy lap hoặc mask ghế khác thay thế. Cổ tay 10/11 Visible trong/ngoài polygon; Occluded/Outside không đủ căn cứ; mask đã loại pixel tay đè lên dây là hợp lệ.
- Mask overlap bằng 30% và vượt 30% diện tích nhỏ hơn, diện tích 0, nhiều polygon, cặp mask không lặp đảo chiều. Ghi quy ước pixel ranh giới và kích thước ảnh.
- Thiếu pose; occ+out; 5/6 Visible còn mốc đầu, UNCERTAIN_SCOPE đúng/sai; hết mốc đầu/thiếu tọa độ không bịa nhãn; x7<x6/x13<x12, cổ tay chéo hợp lệ.
- Hông khác vị trí đầu dùng vùng JSON; vai che nhưng thấy dây hợp lệ; child_seat có trẻ/trống và person lệch seat; không mặc định mọi ghế trống là lỗi.

Test unittest độc lập trong tests/test_qc_oms.py; cần positive, negative, boundary, false-positive regression, missing/insufficient evidence và mã/vị trí/mức đúng guideline. Fixture nhỏ tự dựng trong file tests, không chỉnh dữ liệu gốc. Không xóa/giảm test hoặc thay expected để che lỗi; shared architecture test không thay domain test. Test count 0 không được coi là hoàn thành. Không hardcode ID/đáp án hoặc đọc đáp án trong checker. Một module đơn lẻ không phải đạt ngưỡng precision/recall toàn hệ thống.

## Lệnh chạy thật

Python>=3.10, venv riêng; nếu chưa có: py -3.12 -m venv .venv, rồi .\.venv\Scripts\python.exe -m pip install -r requirements.txt. Không cài toàn hệ thống/đổi Windows; dùng python venv trực tiếp, không cần activation.

```powershell
New-Item -ItemType Directory -Force local/ha | Out-Null
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_oms.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out local/ha/report_luyen.csv
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py local/ha/report_luyen.csv luyen/dap_an_CAB-L01.csv
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out local/ha/report_CAB-B01.csv
```

Viewer/evidence:
```text
.\.venv\Scripts\python.exe src/xem.py oms luyen/CAB-L01 9
CAB-B01: lấy image_id từ report thực tế, không giả định ID là lỗi.
```

Ghi số test pass/fail/exit thật, cờ/TP/FP/duplicate và precision/recall CAB-L01 với mẫu số, không áp target toàn hệ thống cho riêng module. CAB-B01 chỉ smoke/evidence; không tuyên bố precision/recall. Log/report thử ở local/ha/ ignored, không ghi đè kết quả nhóm.

## Kiểm chứng và handoff

Hạ phải kiểm toàn bộ OMS mức cao trên report tích hợp cuối, không chỉ report branch mình. Có thể kiểm sơ bộ trước nhưng ghi commit/report và reconcile mọi ann/rule khi report cuối đổi. Nếu OMS cao >20 vẫn xem hết và nhóm thêm mẫu phần khác. Ghi image_id/ann/ảnh cắt hoặc tọa độ tương đối repo/guideline/quyết định; fragment/ảnh trong handoff ha, không sửa issue_list chính thức.

Tạo đủ năm file trong team/handoffs/ha/: IMPLEMENTATION.md (thiết kế/hàm/mode/phần xong), TEST_RESULTS.md (lệnh/kết quả thật), QC_RULES.md (rule-guideline-mã-mức-vị trí-đối chứng-giới hạn), AI_RULES.md (prompt input/guideline/output/ràng buộc, kết quả thật 5 sai/5 đúng cho ít nhất một quy tắc và code đã sửa), REVIEW_NOTES.md (bằng chứng/người thực sự kiểm/phần chưa kiểm/blocker). Xem README handoff để ghi fragment issue.

Không dán ảnh mặt/video vào AI; dùng schema/code/toạ độ giả danh hoá. Không bịa kiểm tay/đóng góp/metrics/AI test. Ca chờ người học hoặc report tích hợp ghi rõ chưa kiểm/chờ, hoàn thành phần code/test độc lập trước. Không xác nhận thay người học hoặc reviewer. Ô5 là cá nhân, local/nộp riêng LMS, không commit.

## Branch, commit và PR

Accept invitation rồi kiểm cwd/status/remotes/HEAD. Chỉ fork PHai237 được push. Khi sạch: git switch main; git pull --ff-only origin main; xác minh SHA scaffold Hải gửi; tạo feat/ha-oms từ đúng SHA. Nếu đã tồn tại local/remote branch, kiểm status/ancestry/ownership rồi dùng đúng branch, không reset/tạo lại/force hoặc ghi đè WIP. Không sửa branch người khác.

Sau khi code/test/handoff đủ: soát git status, git diff --check, git diff và staged diff; stage tường minh allowlist (không git add .), commit message rõ, git push -u origin feat/ha-oms. Tạo PR trong PHai237/K5-L2-DAY23-NHOM47-CabinDataQC, base lead/integration, head feat/ha-oms. Nếu dùng gh truyền --repo PHai237/K5-L2-DAY23-NHOM47-CabinDataQC --base lead/integration --head feat/ha-oms; viết body vào local/ha/pr_body.md rồi --body-file. Không PR/push VinUni, không push main/lead/integration, không force push/tự merge. Quyền GitHub thiếu phải báo lỗi thật, giữ local commit.

Done khi implementation/test/handoff và PR sẵn review; phần kiểm tay cần report cuối có thể còn chờ và phải ghi rõ. Báo cáo cuối tiếng Việt gồm file, rule đã làm/chưa làm, test/metrics thật và mẫu số/giới hạn, evidence thực tế, commit/branch/PR URL nếu thành công, blocker và việc cần Hải. Không tự làm phần người khác hay quyết định lô.
