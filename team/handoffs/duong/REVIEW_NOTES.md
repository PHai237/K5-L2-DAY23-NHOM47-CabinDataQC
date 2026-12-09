# REVIEW_NOTES — hồ sơ

## Ai đã kiểm gì

- **Trợ lý AI (Claude Code)**, 2026-12-09, trên `feat/duong-hoso` (code chưa commit tại lúc chạy; commit là commit đầu của branch này): đối chiếu từng cờ hồ sơ CAB-B01 với bảng gốc bằng `grep`/`awk`, và đếm lại ma trận độc lập bằng `awk` (khớp checker từng ô). Đây là đối chiếu bảng tự động, **không phải kiểm tay của người học**.
- **Dương**: chưa ghi nhận đã tự mở bảng xác nhận. Cần tự xem lại các dòng dưới đây và sửa cột quyết định trong `issue_fragment.csv` nếu khác.
- **Hải** (reviewer/final review): chưa review.

## Đối chiếu cờ hồ sơ CAB-B01 (report `local/duong/report_CAB-B01.csv`, 29 cờ hồ sơ)

| Cờ | Bảng · khoá · cột | Giá trị quan sát | Nhận định (AI, chờ người xác nhận) |
| --- | --- | --- | --- |
| thieu_phieu cab_2033.mp4 | manifest · cab_2033.mp4 · consent_id, ghi_chu | consent_id trống, source=real, ghi_chu "phiếu gửi sau" | Lỗi thật theo TODO-1 |
| thieu_phieu cab_2275.mp4 | manifest · cab_2275.mp4 · consent_id | trống, real, ghi_chu "đã đồng ý miệng" | Lỗi thật (đồng ý miệng không phải phiếu 6 tick) |
| phieu_sai_nguoi cab_2094.mp4 | manifest P002/C001; phieu_dong_y · C001 · person_id | C001 thuộc P001 | Lỗi thật |
| phieu_khong_hop_le C021 (5 file: cab_2042, 2051, 2184, 2220, 2279) | phieu_dong_y · C021 · trang_thai, ngay_rut | da_rut, 2026-12-01 | Lỗi thật |
| phieu_khong_hop_le C026 (5 file: cab_2214, 2230, 2251, 2260, 2290) | phieu_dong_y · C026 · rut_lai | 0 | Lỗi thật (thiếu tick) |
| phieu_khong_hop_le C045 (4 file: cab_2082, 2115, 2242, 2255) | phieu_dong_y · C045 · nguoi_tick | nhan_vien | Lỗi thật (không tự nguyện) |
| synth_trong_test syn_0001/0002/0003.png | manifest source=synth; chia_tap · split | test | Lỗi thật |
| ro_ri_nguoi P002 | chia_tap: cab_2074 train; cab_2094, 2177, 2239, 2259, 2280 test | 1 train / 5 test | Lỗi thật |
| o_thieu khau_trang\|dem_ir, khau_trang\|nang_gat, khau_trang\|ham | manifest real × nguoi_tham_gia.phu_kien; muc_tieu=10 | 7, 0, 8 | Lỗi thật; kinh\|nang_xien = 10 (đúng mục tiêu) không cờ |
| danh_tinh_ten Nguyen_Van_An_ngap.mp4 | manifest · file | tên người dạng Ho_Ten | Lỗi thật |
| danh_tinh_ten_nang_cao tran.thi.binh_dms03.mp4 | manifest · file | họ + tên chữ thường, dấu chấm | Lỗi thật |
| danh_tinh_gps cab_2252.mp4 | manifest · ghi_chu | "GPS" + toạ độ thập phân | Lỗi thật |
| danh_tinh_gps_nang_cao cab_2078.mp4 | manifest · ghi_chu | toạ độ không chữ GPS | Lỗi thật |
| danh_tinh_bien_so cab_2276.mp4 | manifest · ghi_chu | biển số dạng NNL-NNN.NN | Lỗi thật |
| (không cờ) cab_2019.mp4 | manifest · ghi_chu | "GPS tắt khi thu" | Hợp lệ — đối chứng FP của basic |

Đã kiểm thêm: mọi consent_id khác rỗng trong manifest CAB-B01 đều có trong phieu_dong_y (0 `phieu_khong_ton_tai` là đúng). Chưa kiểm: tên/toạ độ dạng khác ngoài regex (đọc lướt 8 dòng có ghi_chu hoặc tên file lạ, không đọc hết 354 dòng bằng mắt).

## Chưa rõ / blocker / việc cần Hải

- Grader tính nhiều file cùng một phiếu là "trùng". Giữ báo theo file (gợi ý docstring); nếu nhóm muốn gom theo consent_id thì cần thống nhất vị trí/doi_tuong — đề xuất giữ nguyên.
- `git fetch`/`pull` lúc bắt đầu lỗi mạng (không kết nối github.com:443); branch tạo từ `origin/main` local = `2ca0f79`, đúng SHA scaffold.
- Không cần interface/helper/dependency mới.
- Kiểm chéo: Dương review Hùng — chưa thực hiện trong phiên này.
