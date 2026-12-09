# Bắt đầu tại đây — NHOM47 · L2 · Day 23

Shared scaffold chuẩn bị PHASE 03, chưa giải TODO. Chỉ bắt đầu khi Hải xác nhận main và lead/integration đã push, gửi SHA scaffold. Mỗi người dùng clone riêng, đúng branch và ownership.

| Người | Branch | Task đầy đủ | Prompt copy nguyên văn | Handoff |
| --- | --- | --- | --- | --- |
| Hải | lead/integration | [HAI](tasks/HAI.md) | [HAI_CODEX](prompts/HAI_CODEX.md) | [hai](handoffs/hai/README.md) |
| Dương | feat/duong-hoso | [DUONG](tasks/DUONG.md) | [DUONG_CODEX](prompts/DUONG_CODEX.md) | [duong](handoffs/duong/README.md) |
| Hùng | feat/hung-dms | [HUNG](tasks/HUNG.md) | [HUNG_CODEX](prompts/HUNG_CODEX.md) | [hung](handoffs/hung/README.md) |
| Hạ | feat/ha-oms | [HA](tasks/HA.md) | [HA_CODEX](prompts/HA_CODEX.md) | [ha](handoffs/ha/README.md) |

1. Accept invitation collaborator bằng tài khoản GitHub của mình, clone fork HTTPS nếu chưa có. Hải xử lý invitation ngoài phiên scaffold.
2. Đọc [workflow](WORKFLOW.md), [ownership](OWNERSHIP.md), [interface](INTERFACE_CONTRACT.md), [acceptance](ACCEPTANCE_CRITERIA.md), rồi task đúng người. Task chỉ rõ guideline cần đọc.
3. Pull main --ff-only, tạo branch từ SHA scaffold Hải gửi. Branch sẵn có phải kiểm tra, không reset/tạo lại tùy tiện.
4. Mở repo trong Codex hoặc Claude, copy nguyên văn prompt của mình; agent xác định quyền/branch và làm thật test/handoff.
5. Gửi implementation/evidence bằng PR vào lead/integration của chính fork PHai237, không tự merge.

PHASE 01: commit gốc 5a1bdeeed38d3699a0165cb55916ce466d57d208. CAB-L01 baseline 30 cờ,8 TP,22 FP,0 trùng; precision 26,67%, recall 30,77% (8/26 lỗi bắt buộc), 8 test gốc pass. Scaffold phải giữ nguyên CSV từng dòng/cột; cải thiện nghiệp vụ thuộc PHASE 03. CAB-B01 không có đáp án công khai.

Một module không phải đạt target toàn hệ thống. Hải kiểm bản tích hợp đạt recall luyện >=80%, precision>=70%; rubric CAB-B01 tối đa script dùng >=85% và >=75% do Coach tính, nhóm không tự tuyên bố GT metrics CAB-B01. Cần >=20 cờ xác nhận gồm toàn bộ OMS cao report cuối và mẫu phần khác; chưa kiểm ghi rõ.

MSSV/họ tên đầy đủ còn chờ xác nhận. Ô5 riêng LMS, khác báo cáo cá nhân trên fork. local/phase01 không được track nên clone mới không cần có; thông tin để nhận việc đã có trong team/.
