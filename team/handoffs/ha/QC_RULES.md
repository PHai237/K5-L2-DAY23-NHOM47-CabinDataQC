# QC_RULES — Hạ (`feat/ha-oms`)

## 1. Bảng ánh xạ quy tắc OMS

Tất cả quy tắc dưới đây dùng `phan = "oms"`, `doi_tuong = str(image_id)`, vị trí `ann=<id>` hoặc `ann=<id>;<id>` theo `docs/ma-quy-tac.md` và `src/cabin_chuan.py`.

| Hàm | Quy tắc / điều khoản guideline | Mã `quy_tac` | Mức (`muc`) | Cột `bai` | Vị trí (`vi_tri`) |
| --- | --- | --- | --- | --- | --- |
| `oms_bai1_co_ban` | Bài 1 · Day22-OMS: person thiếu `seat`/`age`/`belt` | `thieu_thuoc_tinh` | `cao` | `Bài 1` | `ann=<person_id>` |
| `oms_bai1_co_ban` | Bài 1 · Day22-OMS: `age=child` ngồi ghế lái `S1` | `tre_ghe_lai` | `cao` | `Bài 1` | `ann=<person_id>` |
| `oms_bai1_co_ban` | Bài 1 · Day22-OMS: >1 person cùng `seat` (trừ 1 `adult` + 1 `child`) | `trung_ghe` | `cao` | `Bài 1` | `ann=<id1>;<id2>...` |
| `todo6_bai2_mat_na` | Bài 2 · Day22-OMS: `person` có `belt=fastened` nhưng ghế đó không có mặt nạ `seatbelt` với `part=diagonal` hợp lệ (`area > 0`) | `thieu_mat_na` | `cao` | `Bài 2` | `ann=<person_id>` |
| `todo6_bai2_mat_na` | Bài 2 · Day22-OMS: chỉ tô pixel nhìn thấy — cổ tay (pose `10`, `11`) Visible nằm trong polygon mặt nạ `diagonal` | `mat_na_phu_tay` | `cao` | `Bài 2` | `ann=<belt_id>;<person_id>` |
| `todo6_bai2_mat_na` | Bài 2 · Day22-OMS: hai mặt nạ dây trùng nhau `> 30%` diện tích mặt nạ nhỏ hơn (tính trên ảnh nhị phân polygon) | `mat_na_trung` | `cao` | `Bài 2` | `ann=<belt1_id>;<belt2_id>` |
| `todo7_bai4_pose` | Bài 4 · Day22-Pose: `person` không có skeleton nào trong `pose_points.csv` | `thieu_pose` | `cao` | `Bài 4` | `ann=<person_id>` |
| `todo7_bai4_pose` | Bài 4 · Day22-Pose: điểm pose đồng thời `occluded=1` và `outside=1` | `pose_occ_out` | `cao` | `Bài 4` | `ann=<person_id>` |
| `todo7_bai4_pose` | Bài 4 · Day22-Pose: `< 6` điểm Visible khi còn ít nhất 1 mốc đầu (`1–5`) Visible nhưng `scope != UNCERTAIN_SCOPE` | `pose_thieu_scope` | `tb` | `Bài 4` | `ann=<person_id>` |
| `todo7_bai4_pose` | Bài 4 · Day22-Pose: L = trái ảnh = số lẻ — kiểm `x(7) < x(6)` (vai) và `x(13) < x(12)` (hông) khi cả hai điểm đều Visible | `pose_dao_lr` | `cao` | `Bài 4` | `ann=<person_id>` |
| `tuychon_oms_nang_cao` | OMS nâng cao · Day22-23: `seat` tính theo hông — trung điểm pose `12–13` nằm trong vùng ghế khác theo `so_do_ghe.json` | `seat_theo_hong` | `tb` | `OMS nâng cao` | `ann=<person_id>` |
| `tuychon_oms_nang_cao` | OMS nâng cao · Day22-23: `belt=fastened` nhưng cả hai vai (`6`, `7`) không Visible và không có mặt nạ dây nào ở ghế đó | `belt_khong_can_cu` | `tb` | `OMS nâng cao` | `ann=<person_id>` |
| `tuychon_oms_nang_cao` | OMS nâng cao · Day22-23: tâm bbox `person` nằm trong bbox `child_seat` nhưng khác thuộc tính `seat` | `ghe_tre_lech` | `tb` | `OMS nâng cao` | `ann=<person_id>;<cs_id>` |
| `tuychon_oms_nang_cao` | OMS nâng cao · Day22-23: `child_seat` không có `person` (`age=child`) nằm trong box → ứng viên ghế trống hay thiếu nhãn trẻ | `ghe_tre_khong_tre` | `thap` | `OMS nâng cao` | `ann=<cs_id>` |

## 2. Ca đối chứng hợp lệ (không được cờ nhầm)
- **`child` bật `can_review=true`:** đúng guideline Day 22, không cờ.
- **Hai box cùng ghế hợp lệ:** `person` + `child_seat` cùng ghế, hoặc đúng 1 `adult` + 1 `child` cùng ghế (bế trẻ), không cờ `trung_ghe`.
- **Mask đã loại pixel tay:** polygon dây chéo tách thành 2 mảnh chừa khoảng cổ tay đi qua (dù bbox tổng vẫn chứa cổ tay) → dùng rasterization polygon nên **không** cờ `mat_na_phu_tay`.
- **Cổ tay bị `occluded=1` hoặc `outside=1`:** không đủ căn cứ là bàn tay đè lên dây → không cờ `mat_na_phu_tay`.
- **Trùng mask đúng bằng `30.0%`:** điều kiện nghiêm ngặt `> 30%` (`inter * 10 > 3 * min_area`), đúng `30%` không cờ.
- **Khoanh tay (`x(11) > x(10)`):** hợp lệ theo Bài 4, `pose_dao_lr` chỉ kiểm vai (`6/7`) và hông (`12/13`).
- **Hết mốc đầu (`1–5`) hoặc có đủ `6` điểm Visible hoặc đã gắn `UNCERTAIN_SCOPE`:** không cờ `pose_thieu_scope`.
- **Hai vai bị che nhưng vẫn thấy mặt nạ dây trên ghế đó:** không cờ `belt_khong_can_cu` (chỉ áp dụng khi mặt nạ rasterize trên canvas ảnh có `area > 0` pixel; mask `0` pixel hoặc nằm ngoài canvas vẫn bị cờ).
- **Biên hòa tọa độ `pose_dao_lr` (`x(7) == x(6)` hoặc `x(13) == x(12)`):** giữ hành vi không cờ vì hòa tọa độ x chưa đủ chứng minh đảo trái/phải.
- **Giả định `mixed scope` cho `pose_thieu_scope`:** kiểm theo `any(scope == "UNCERTAIN_SCOPE")` trên các dòng của skeleton (chỉ cần ít nhất 1 dòng mang `UNCERTAIN_SCOPE` thì coi là đã gắn scope; không tự đặt guideline mới).

## 3. Giới hạn và lưu ý khi kiểm tay
- **Cờ là câu hỏi, không phải lệnh sửa hàng loạt:** đặc biệt `ghe_tre_khong_tre` (`muc=thap`) không phân biệt được ghế trẻ em trống thật với ca thiếu nhãn trẻ nếu chỉ nhìn JSON/CSV — bắt buộc mở ảnh xác nhận.
- **Lỗi nguyên nhân gốc có thể sinh cờ thứ cấp:** ví dụ gán nhầm `seat` cho `person` có thể đồng thời làm phát sinh `thieu_mat_na` hoặc `trung_ghe` cùng với `seat_theo_hong`; khi kiểm tay cần truy nguyên nhân gốc để sửa đúng thuộc tính thay vì vẽ thêm mask sai.
- **Sai số biên pixel:** điểm cổ tay nằm sát ranh giới polygon phụ thuộc phép làm tròn `round(x), round(y)` và chế độ vẽ `outline=1`; mọi cờ `mat_na_phu_tay` đều có mức `cao` để người kiểm mở ảnh đối chiếu trực tiếp.
- **Vùng ghế `so_do_ghe.json`:** nếu hông nằm ngoài mọi hình chữ nhật vùng ghế (ví dụ vùng giữa hai ghế), `seat_theo_hong` không suy đoán ghế để tránh cờ nhầm.
