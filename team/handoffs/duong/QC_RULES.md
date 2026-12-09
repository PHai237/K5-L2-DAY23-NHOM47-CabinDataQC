# QC_RULES — hồ sơ

Nguồn guideline: README Day 23 ("Ba ô đầu của hồ sơ: kịch bản, đồng ý, synthetic"; "Năm điều dễ sai" #2), docstring TODO-1/TODO-2/tuỳ chọn trong `src/qc_hoso.py` (scaffold `2ca0f79`), `docs/ma-quy-tac.md`, `muc_tieu.json` ghi_chu. Mọi cờ `phan=hoso`.

| Rule | Guideline | quy_tac | muc | bai | doi_tuong | vi_tri | Đối chứng (không cờ) | Giới hạn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Clip real không có consent_id | TODO-1 · Ô 2 | thieu_phieu | cao | Ô 2 | file | consent_id | synth không phiếu; ghi_chu "đã đồng ý miệng" không thay phiếu → vẫn cờ | source trống/lạ không bị đòi phiếu (không đoán là real) |
| consent_id không có trong phieu_dong_y | TODO-1 | phieu_khong_ton_tai | cao | Ô 2 | file | consent_id | mã có thật | so khớp sau strip, phân biệt hoa/thường |
| Phiếu thuộc person khác | TODO-1 | phieu_sai_nguoi | cao | Ô 2 | file | consent_id | person_id khớp | ưu tiên hơn kiểm hợp lệ |
| Thiếu tick / thiếu cột tick / nguoi_tick ≠ nguoi_tham_gia / da_rut | TODO-1 (6 ô tick, tự nguyện, trạng thái) | phieu_khong_hop_le | cao | Ô 2 | file | consent_id | phiếu đủ 6 tick "1", nguoi_tham_gia, hieu_luc | một cờ/file, lý do gộp trong chi_tiet; nhiều file cùng phiếu → nhiều cờ (grader tính trùng) |
| Synthetic ở test | TODO-2a · Ô 3 | synth_trong_test | cao | Ô 3 | file | split | synth ở train | file không có trong chia_tap bị bỏ qua |
| Một người ở cả train và test | TODO-2a | ro_ri_nguoi | cao | Ô 3 | person_id | split | nhiều clip cùng một tập | split khác train/test (vd val) không xét |
| Ô ma trận < mục tiêu | TODO-2b · Ô 1 | o_thieu | tb | Ô 1 | ma_tran | `phu_kien\|light` | n = mục tiêu và n = mục tiêu+1 không cờ | chỉ đếm source=real, mỗi file 1 lần; person thiếu trong nguoi_tham_gia không đếm |
| Tên dạng Ho_Ten (basic) | Video Day 23 check_danh_tinh | danh_tinh_ten | cao | Ô 2 | file | file / ghi_chu / file+ghi_chu | mã cab_/syn_ | mã kỹ thuật dạng `Ban_Dem` vẫn bị cờ (giữ phạm vi basic) |
| Họ phổ biến + 2 tiếng, chữ thường/dấu chấm | Tuỳ chọn danh tính | danh_tinh_ten_nang_cao | cao | Ô 2 | file | như trên | `ho_so xe`, `do_kinh` (chỉ 2 tiếng) | danh sách 28 họ không dấu; tên không thuộc danh sách hoặc chỉ 2 tiếng bị lọt; chuỗi kỹ thuật 3 tiếng bắt đầu bằng họ (vd `ho_so_xe`) sẽ bị cờ nhầm |
| Toạ độ + chữ GPS | Basic GPS | danh_tinh_gps | cao | Ô 2 | file | cột chứa toạ độ | "GPS tắt" không toạ độ | toạ độ cần ≥3 số thập phân, lat ≤90, lon ≤180 |
| Toạ độ không chữ GPS / độ-phút | Tuỳ chọn | danh_tinh_gps_nang_cao | cao | Ô 2 | file | như trên | ngày `2026-12-01`, `v2.1`, `DMS-02` | địa chỉ chữ (tên đường) không bắt |
| Biển số VN | Tuỳ chọn | danh_tinh_bien_so | cao | Ô 2 | file | như trên | mã kịch bản, ngày | chỉ mẫu `NNL[L][N]-NNN.NN` / `-NNNN(N)`; biển viết thường hoặc thiếu gạch bị lọt |

Grader luyện: mã `danh_tinh_ten_nang_cao`/`danh_tinh_gps_nang_cao` vẫn khớp lỗi `ten_that`/`gps`; checker chọn mã basic khi mẫu basic khớp để cờ nhầm (nếu có) tính đúng phạm vi.
