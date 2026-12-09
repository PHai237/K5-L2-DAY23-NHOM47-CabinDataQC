# Ownership và kiểm chéo

| Người | Được sửa | Không được sửa trực tiếp |
| --- | --- | --- |
| Dương | src/qc_hoso.py; tests/test_qc_hoso.py; team/handoffs/duong/** | DMS/OMS, shared, task/prompt/workflow chung, kết quả chính thức |
| Hùng | src/qc_dms.py; tests/test_qc_dms.py; team/handoffs/hung/** | Hồ sơ/OMS, shared, task/prompt/workflow chung, kết quả chính thức |
| Hạ | src/qc_oms.py; tests/test_qc_oms.py; team/handoffs/ha/** | Hồ sơ/DMS, shared, task/prompt/workflow chung, kết quả chính thức |
| Hải | src/kiem_cabin.py; src/qc_common.py; tests/test_qc.py; tests/test_architecture.py và shared tests; AGENTS.md; tài liệu team chung; TEAM.md; team/handoffs/hai/**; deliverable chính thức | Dữ liệu/guideline gốc; domain chỉ khi review/integration được giao rõ, không làm thay thành viên trong scaffold |

Mỗi người thêm quyền với đúng báo cáo cá nhân report/team/<MSSV>_<HoTen>.md khi chính người đó xác nhận thông tin; không sửa báo cáo người khác.

Lead quản lý README.md, requirements.txt, ket-qua/report_CAB-B01.csv, ket-qua/issue_list.csv, ket-qua/prompt_ai.md, report/team/group_report.md; thành viên không cùng sửa. cabin_chuan.py, cham_report.py, xem.py và toàn bộ luyen/lo được bảo vệ, không đổi nếu chưa có task riêng rõ ràng phù hợp đề.

Được đọc toàn repo. Artifact thử ở local/<tên>/ hoặc local/phase03/<tên>/ ignored. Fixture nhỏ nằm trong chính test file được phân hoặc handoff riêng, không thêm file tests ngoài allowlist. Helper domain đặt trong module mình; helper chung/dependency mới đề xuất cho Hải, không tự thêm module ngoài quyền.

Kiểm chéo: Hải review Dương, Dương review Hùng, Hùng review Hạ, Hạ review tích hợp Hải; Hải final review mọi PR. Ghi ca thực sự đã chạy/xem và giới hạn trong handoff của reviewer hoặc PR được giao, không sửa file người khác. Không xác nhận hình thức.

Bootstrap PHASE 02 là ngoại lệ Hải giao: tách module từ code gốc, tạo doc/test chung, giữ TODO stub. Sau bootstrap áp dụng ownership trên cho phát triển độc lập.
