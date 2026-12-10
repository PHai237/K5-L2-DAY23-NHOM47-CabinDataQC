# Báo cáo cá nhân · Day 23

- MSSV: 2A202603332
- Họ và tên: Phạm Văn Dương
- Tên nhóm: NHOM47 (lớp L2)

## Phần việc và bằng chứng

Phụ trách module hồ sơ `src/qc_hoso.py` trên branch `feat/duong-hoso`, PR #1 (đã merge) và PR #4 bổ sung vào `lead/integration` (reviewer: Hải). Code viết cùng trợ lý AI (Claude Code); chi tiết trong `team/handoffs/duong/`.

- TODO-1 phiếu đồng ý: `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`; synthetic không đòi phiếu.
- TODO-2: `synth_trong_test`, `ro_ri_nguoi`, ma trận phủ `o_thieu` theo clip thật.
- Danh tính nâng cao: tên chữ thường/dấu chấm, toạ độ không chữ GPS, biển số; bỏ cờ nhầm "GPS tắt".
- Test: 44 test hồ sơ trong `tests/test_qc_hoso.py`, toàn suite 59 test pass trên branch; 91 test pass trên `lead/integration` tại `d4b9ac5`; sau PR #3, toàn suite 104 test pass tại integration `5e35c27`.
- Lô luyện CAB-L01 (toàn hệ thống tại commit `15c82be`): precision bắt buộc 26.7% → 100% (16/16), recall 30.8% → 61.5% (16/26); lỗi hồ sơ bắt được 3/11 → 11/11.
- Cờ hồ sơ CAB-B01: issue DUONG-001…018 và đối chứng DUONG-019 trong `team/handoffs/duong/issue_fragment.csv`; bảng/khoá/cột trong `REVIEW_NOTES.md`.

### Kết quả kiểm tra thủ công và kiểm chéo

- Ngày kiểm tra: 9/12/2026
- Các issue đã đối chiếu với dữ liệu gốc: 18 issue.
- Với mỗi issue, tôi đối chiếu thông tin trong `manifest.csv` với bảng liên quan, kiểm tra mã người tham gia, mã phiếu đồng ý và các trường dữ liệu được cảnh báo.
- Kết quả kiểm tra được ghi vào cột `Dương tự xem` và cập nhật `quyet_dinh` trong `issue_fragment.csv` đối với những issue đã thực sự kiểm tra.
- Kiểm chéo mã/test DMS của Hùng (PR #3): đã rà soát trên integration `5e35c27`, chạy 104 test và ghi nhận lỗi TODO-3 về event `start > end` có thể gây cờ thiếu sự kiện sai; chi tiết trong `team/handoffs/duong/CROSS_REVIEW_PR3.md`. Phần chạy lệnh/đọc code do trợ lý AI hỗ trợ; tôi đọc lại ngày 9/12/2026 và đồng ý kết luận: vấn đề #1 cần Hùng sửa hoặc giải trình, #2–#4 không yêu cầu sửa checker. Chưa xem video/frame bằng mắt nên không kết luận về hình ảnh.

## Điều rút ra

Qua quá trình kiểm tra, tôi nhận thấy việc một bản ghi có ghi chú “đã đồng ý miệng” không đồng nghĩa với việc hồ sơ đã có phiếu đồng ý hợp lệ. Ví dụ, tại issue DUONG-002, file `cab_2275.mp4` có `consent_id` để trống nhưng ghi chú là “đã đồng ý miệng”.

Tôi xác định cần phân biệt giữa thông tin ghi chú và bằng chứng đồng ý được lưu trong hồ sơ. Khi kiểm tra, tôi đối chiếu `consent_id` trong `manifest.csv` với `phieu_dong_y.csv`, đồng thời xem xét trạng thái và người tham gia tương ứng. Nếu không có phiếu hợp lệ theo quy định, dữ liệu cần được đánh dấu là lỗi thật thay vì bỏ qua chỉ vì có ghi chú đồng ý miệng.

Bài học rút ra là kiểm tra dữ liệu không chỉ dựa vào việc trường thông tin có giá trị hay không, mà còn phải xác minh tính nhất quán và bằng chứng giữa các bảng liên quan.
