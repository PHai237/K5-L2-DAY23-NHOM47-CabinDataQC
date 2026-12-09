Bạn là coding assistant hỗ trợ Hùng, NHOM47, lớp L2, VinUni AI20K K5, triển khai PHASE 03 Day23 Cabin Data QC. Thực hiện thật phần việc dưới đây, không chỉ lập kế hoạch. Repository duy nhất được push/PR: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC.

Trước khi sửa, kiểm cwd/git status/remote/HEAD, giữ WIP. Chỉ bắt đầu khi scaffold có trên main. Lấy SHA Hải gửi; nếu chưa có trong chat, tìm commit trên origin/main có subject chính xác "chore(team): prepare conflict-free Day23 QC scaffold and member workflows" bằng git log --format=%H --fixed-strings --grep, xác minh nội dung và dùng đúng commit đó. Không dùng tip integration sau các PR làm mốc scaffold. Nếu không xác định được mốc hoặc remote/branch sai chủ thì báo vấn đề và tiếp tục phần đọc độc lập, không reset hoặc publish sai nơi.

Đọc team/tasks/HUNG.md và team/handoffs/hung/README.md cùng các tài liệu bắt buộc dưới đây. Prompt này độc lập, chỉ giao đúng module của Hùng; không coi quyền của Lead là quyền của thành viên. Nhiệm vụ này bao gồm commit/push branch riêng và mở PR khi gate đạt, không gồm merge hoặc đổi quyền cộng tác. Không tự chuyển phase/phần việc khác.

Branch: **feat/hung-dms**. Reviewer: Dương; Hải final review. Nhiệm vụ: TODO-3 event vs frame, miền nhãn và overlap; TODO-4 EAR từng clip; TODO-5 cấu trúc FL50; MAR/kịch bản và vị trí/chuyển động Bài 3 nâng cao.

## Ownership và đầu vào

Chỉ được sửa: src/qc_dms.py; tests/test_qc_dms.py; team/handoffs/hung/**. Ngoại lệ hẹp là đúng báo cáo cá nhân report/team/<MSSV>_<HoTen>.md sau khi chính người đó xác nhận thông tin. Không sửa module người khác, src/kiem_cabin.py, src/qc_common.py, shared tests, TEAM.md, README.md, requirements.txt, task/prompt/workflow chung hay deliverable kết quả chính thức. Đề xuất interface/helper/dependency mới trong handoff gửi Hải, không tự sửa ngoài quyền.

Đọc AGENTS.md, README.md, RULES.md, RUBRIC.md, SUBMISSION.md, CHECKPOINTS.md, docs/ma-quy-tac.md, src/cabin_chuan.py, team/OWNERSHIP.md, team/INTERFACE_CONTRACT.md, team/ACCEPTANCE_CRITERIA.md và team/WORKFLOW.md, module của mình và tests gốc; đọc task tương ứng trước khi code. Input cụ thể trên cả CAB-L01 và CAB-B01: dms/frames.csv (clip/frame/face_x1/y1/x2/y2/eye/mouth/head/gaze/can_review), events.csv (row/clip/event/start/end), face_points.csv (clip/frame/group/skeleton/point_id/x/y/occluded/outside); manifest.scenario và kich_ban.su_kien_ky_vong cho nâng cao. L.frames sắp frame nhưng runs trả index: ánh xạ frame thật khi cần. Giữ raw rows trước khi collapse dict để bắt point ID trùng. Dùng GIA_TRI, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, ear_mat/mar/runs trong cabin_chuan.

Giữ interface checker(L, emit), chỉ đọc L, không mutate/defaultdict insertion ngoài ý muốn, không import ngược kiem_cabin hoặc module người khác, không dùng FLAGS toàn cục. Emit bảy đối số positional phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet. Giữ mã QC/CSV/schema. Helper riêng nằm trong module mình.

## Quy tắc và output

| Phần | Mã QC | Vị trí |
| --- | --- | --- |
| TODO-3 | su_kien_vs_frame; frame_thieu_su_kien; gia_tri_khong_hop_le; chong_lan | dms, clip, frame/đoạn a-b inclusive |
| TODO-4 | ear_vs_nhan | dms, clip, đoạn >=5 frame |
| TODO-5 | trung_point_id; thieu_skeleton; occ_va_out; dao_trai_phai | dms, clip, gộp frame liền nhau |
| MAR/kịch bản | mar_vs_nhan; lech_kich_ban | đoạn MAR; kịch bản cấp clip vi_tri trống |
| Vị trí Bài 3 | diem_ngoai_hop; nhay_diem; thu_tu_doc | dms, clip, frame/đoạn |

Giữ logic dms_bang_su_kien cơ bản. EAR reference riêng mỗi mắt từ eye=open chính clip, không dùng chung 0,2. Cờ EAR cần mở video để phân biệt nhãn sai với điểm sai/lóa. Ngưỡng MAR cao chưa có số chuẩn trong docstring: ghi căn cứ hiệu chỉnh/giới hạn, hỏi Lead/Coach nếu chưa đủ, không tự coi số đoán là chuẩn.

Đặc tả dưới đây là docstring gốc giữ nguyên trong scaffold, hiện còn stub, cần triển khai đầy đủ:

### todo3_dms_su_kien_vs_frame

TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
   ít nhất một nửa số frame mouth=yawn / gaze=phone;
b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
   sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.

### todo4_dms_ear

TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
- EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
- Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
- Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.

### todo5_bai3_cau_truc

TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
- Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
- điểm vừa occluded=1 vừa outside=1;
- trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
  longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.

### tuychon_dms_mar_kich_ban

(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống).

### tuychon_bai3_vi_tri

(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ).

## Acceptance và test riêng

Ưu tiên TODO-3/4 theo checkpoint, rồi TODO-5, sau đó optional MAR/kịch bản và vị trí.

- Event eyes_closed có open; yawn/phone khớp đúng 50% và dưới 50%; đoạn closed 15/16, yawn/phone 29/30; coverage event đúng nửa/dưới nửa; event đảo, cùng loại overlap/khác loại; nhãn ngoài GIA_TRI.
- EAR dưới/bằng 45% median, 4/5 frame, kính có EAR mở thấp hợp lệ, thiếu điểm một/hai mắt, không có tham chiếu mở; None không được biến thành EAR giả.
- Trùng point theo group; skeleton thiếu hẳn; occ+out; trái/phải mắt/lông mày; frame thiếu toàn bộ điểm phải xét từ L.frames, không chỉ key L.diem.
- MAR 9/10 frame, nói không phải ngáp; event count theo scenario; nhảy bằng/vượt 10% rộng mặt, frame không liền nhau/thiếu tọa độ; ngửa mặt là đối chứng thứ tự dọc mức thấp.

Test unittest độc lập trong tests/test_qc_dms.py; cần positive, negative, boundary, false-positive regression, missing/insufficient evidence và mã/vị trí/mức đúng guideline. Fixture nhỏ tự dựng trong file tests, không chỉnh dữ liệu gốc. Không xóa/giảm test hoặc thay expected để che lỗi; shared architecture test không thay domain test. Test count 0 không được coi là hoàn thành. Không hardcode ID/đáp án hoặc đọc đáp án trong checker. Một module đơn lẻ không phải đạt ngưỡng precision/recall toàn hệ thống.

## Lệnh chạy thật

Python>=3.10, venv riêng; nếu chưa có: py -3.12 -m venv .venv, rồi .\.venv\Scripts\python.exe -m pip install -r requirements.txt. Không cài toàn hệ thống/đổi Windows; dùng python venv trực tiếp, không cần activation.

```powershell
New-Item -ItemType Directory -Force local/hung | Out-Null
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_dms.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out local/hung/report_luyen.csv
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py local/hung/report_luyen.csv luyen/dap_an_CAB-L01.csv
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out local/hung/report_CAB-B01.csv
```

Viewer/evidence:
```text
.\.venv\Scripts\python.exe src/xem.py ear luyen/CAB-L01 cab_9002
.\.venv\Scripts\python.exe src/xem.py dms luyen/CAB-L01 cab_9002 85
CAB-B01: lấy clip và một frame trong đoạn cờ thực tế do report sinh, không giả định ID lỗi.
```

Ghi số test pass/fail/exit thật, cờ/TP/FP/duplicate và precision/recall CAB-L01 với mẫu số, không áp target toàn hệ thống cho riêng module. CAB-B01 chỉ smoke/evidence; không tuyên bố precision/recall. Log/report thử ở local/hung/ ignored, không ghi đè kết quả nhóm.

## Kiểm chứng và handoff

Dùng xem.py mở video/frame lab với overlay; ghi clip/frame, ảnh cắt hoặc tọa độ tương đối gốc repo, guideline và quyết định. Phân biệt nhãn trạng thái sai với landmark sai/lóa. Ca chưa mở ghi chưa kiểm; không xác nhận thay người học. Fragment/ảnh trong handoff hung, không sửa kết quả chính thức.

Tạo đủ năm file trong team/handoffs/hung/: IMPLEMENTATION.md (thiết kế/hàm/mode/phần xong), TEST_RESULTS.md (lệnh/kết quả thật), QC_RULES.md (rule-guideline-mã-mức-vị trí-đối chứng-giới hạn), AI_RULES.md (prompt input/guideline/output/ràng buộc, kết quả thật 5 sai/5 đúng cho ít nhất một quy tắc và code đã sửa), REVIEW_NOTES.md (bằng chứng/người thực sự kiểm/phần chưa kiểm/blocker). Xem README handoff để ghi fragment issue.

Không dán ảnh mặt/video vào AI; dùng schema/code/toạ độ giả danh hoá. Không bịa kiểm tay/đóng góp/metrics/AI test. Ca chờ người học hoặc report tích hợp ghi rõ chưa kiểm/chờ, hoàn thành phần code/test độc lập trước. Không xác nhận thay người học hoặc reviewer. Ô5 là cá nhân, local/nộp riêng LMS, không commit.

## Branch, commit và PR

Accept invitation rồi kiểm cwd/status/remotes/HEAD. Chỉ fork PHai237 được push. Khi sạch: git switch main; git pull --ff-only origin main; xác minh SHA scaffold Hải gửi; tạo feat/hung-dms từ đúng SHA. Nếu đã tồn tại local/remote branch, kiểm status/ancestry/ownership rồi dùng đúng branch, không reset/tạo lại/force hoặc ghi đè WIP. Không sửa branch người khác.

Sau khi code/test/handoff đủ: soát git status, git diff --check, git diff và staged diff; stage tường minh allowlist (không git add .), commit message rõ, git push -u origin feat/hung-dms. Tạo PR trong PHai237/K5-L2-DAY23-NHOM47-CabinDataQC, base lead/integration, head feat/hung-dms. Nếu dùng gh truyền --repo PHai237/K5-L2-DAY23-NHOM47-CabinDataQC --base lead/integration --head feat/hung-dms; viết body vào local/hung/pr_body.md rồi --body-file. Không PR/push VinUni, không push main/lead/integration, không force push/tự merge. Quyền GitHub thiếu phải báo lỗi thật, giữ local commit.

Done khi implementation/test/handoff và PR sẵn review; phần kiểm tay cần report cuối có thể còn chờ và phải ghi rõ. Báo cáo cuối tiếng Việt gồm file, rule đã làm/chưa làm, test/metrics thật và mẫu số/giới hạn, evidence thực tế, commit/branch/PR URL nếu thành công, blocker và việc cần Hải. Không tự làm phần người khác hay quyết định lô.
