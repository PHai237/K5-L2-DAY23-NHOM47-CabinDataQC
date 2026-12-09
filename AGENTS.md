# Hướng dẫn bắt buộc cho coding agent — NHOM47 · L2 · Day 23

Fork nhóm: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC. Điểm bắt đầu: [team/README.md](team/README.md).

Trước khi code, đọc RULES.md, RUBRIC.md, docs/ma-quy-tac.md, src/cabin_chuan.py, SUBMISSION.md, rồi team/INTERFACE_CONTRACT.md, OWNERSHIP.md và task/prompt đúng người. Xác định người giao việc; kiểm git status --short --branch, git remote -v, branch/HEAD. Không suy đoán người phụ trách từ tài khoản máy.

- Dương: feat/duong-hoso; Hùng: feat/hung-dms; Hạ: feat/ha-oms; Hải: lead/integration. Chỉ sửa file được phân trong ownership. Bootstrap PHASE 02 là ngoại lệ Hải đã giao: tách module, tạo tài liệu chung, TEAM và test scaffold trên main; kết thúc sau publish scaffold, không cấp quyền làm TODO thay thành viên.
- Thành viên không sửa src/kiem_cabin.py, src/qc_common.py, TEAM.md, README.md, requirements.txt, test chung hoặc deliverable chính thức. Cần interface/helper/dependency mới thì báo Lead kèm đề xuất cụ thể, tiếp tục phần độc lập; không tự sửa ngoài quyền.
- Không tự mở rộng phạm vi hoặc đọc lời giải fork/branch/PR nhóm khác. Không hardcode ID lỗi/clip/ảnh/đáp án. Đáp án CAB-L01 chỉ dùng grader luyện, không đọc từ checker.
- Giữ dữ liệu luyen/lo, guideline/constants trong cabin_chuan.py, grader và viewer nếu chưa có task riêng rõ ràng. Không tạo ground truth hoặc tuyên bố precision/recall CAB-B01.
- Cờ là câu hỏi. Không bịa kiểm tay, ảnh, metrics, đóng góp hoặc tự chấm; ghi rõ chưa kiểm/chưa rõ. Không dán ảnh mặt/video vào AI; dùng schema/code/toạ độ giả danh hoá theo RULES.
- Không commit API key, Ô5, .venv, local/, log lớn, dữ liệu ngoài lab hoặc thông tin cá nhân ngoài yêu cầu Coach. Không tự điền MSSV/họ tên đầy đủ chưa được chính người đó xác nhận.
- Dùng Python venv trực tiếp nếu activation bị chặn. Không cài dependency toàn hệ thống hoặc đổi Windows. Test runner unittest; không xoá/giảm test hoặc đổi expected để che lỗi.
- Domain checker nhận (L,emit), chỉ đọc L, không import ngược kiem_cabin hoặc domain người khác, không tạo FLAGS riêng. Giữ schema/mã QC/vị trí theo contract; không tự ghi report chính thức.
- Thành viên chỉ commit/push branch riêng và PR vào lead/integration của fork PHai237 sau test/soát diff. Không push main/lead/integration từ branch thành viên, upstream, force push, tự merge hoặc sửa branch người khác. Không reset/ghi đè WIP.
- Handoff riêng team/handoffs/<tên>/; báo cáo cá nhân chỉ đúng report/team/<MSSV>_<HoTen>.md khi đã xác nhận thông tin. Kiểm chéo phải thực sự hiểu và kiểm tra, không xác nhận hình thức.

Yêu cầu trực tiếp trong phiên xác định quyền hành động. Tài liệu không tự cấp quyền bắt đầu phase mới hoặc publish ngoài nhiệm vụ được giao. Dừng đúng phạm vi, báo file đổi, test thật và việc chưa làm.
