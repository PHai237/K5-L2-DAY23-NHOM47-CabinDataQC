# IMPLEMENTATION — Hạ (`feat/ha-oms`)

## 1. Phạm vi, branch và mốc scaffold
- **Branch:** `feat/ha-oms` (tạo từ commit scaffold `2ca0f79638ea1f7198d0eb30f3ac891aac4a7d2b` — `chore(team): prepare conflict-free Day23 QC scaffold and member workflows`).
- **Allowlist đã sửa / tạo:**
  - `src/qc_oms.py`
  - `tests/test_qc_oms.py`
  - `team/handoffs/ha/{IMPLEMENTATION,TEST_RESULTS,QC_RULES,AI_RULES,REVIEW_NOTES}.md`
- **Không sửa:** `src/kiem_cabin.py`, `src/qc_common.py`, `src/cabin_chuan.py`, module `qc_hoso`/`qc_dms`, shared tests, `TEAM.md`, `README.md`, `requirements.txt`, dữ liệu gốc `luyen/`/`lo/`, hay kết quả chính thức `ket-qua/`.

## 2. Các hàm đã triển khai trong `src/qc_oms.py`
Giữ nguyên hoàn toàn `oms_bai1_co_ban(L, emit)`, giữ signature `checker(L, emit)`, chỉ đọc `L` (dùng `.get(...)`, không mutate hay tạo key mới trên `defaultdict`), không import `kiem_cabin` hay module domain khác, không dùng `FLAGS` toàn cục.

| Hàm | Trạng thái | Mã quy tắc phát ra |
| --- | --- | --- |
| `oms_bai1_co_ban(L, emit)` | Giữ nguyên baseline | `thieu_thuoc_tinh`, `tre_ghe_lai`, `trung_ghe` |
| `todo6_bai2_mat_na(L, emit)` | Đã triển khai | `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung` |
| `todo7_bai4_pose(L, emit)` | Đã triển khai | `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` |
| `tuychon_oms_nang_cao(L, emit)` | Đã triển khai | `seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre` |

## 3. Thiết kế helper nội bộ và quy ước hình học
Các helper đặt nội bộ (tiền tố `_`) trong `src/qc_oms.py`, chỉ dùng thư viện chuẩn (`collections`, `math`) cùng `numpy` và `PIL.Image`/`PIL.ImageDraw` đã có trong `requirements.txt`:

- `_parse_float(val)`, `_is_flag_one(val)`, `_is_visible(pt_row)`, `_point_xy(pt_row)`:
  - Parse an toàn chuỗi tọa độ/cờ từ `pose_points.csv`.
  - Điểm **Visible** bắt buộc có cả `x`, `y` hữu hạn và `occluded != 1`, `outside != 1`. Điểm thiếu tọa độ không được xem là Visible.
- `_image_sizes(L)` và `_resolve_canvas_size(img, anns, pose_map, sizes)`:
  - Ưu tiên kích thước `(width, height)` từ `L["coco"]["images"]` (ví dụ `1280x800` ở `CAB-L01` và `CAB-B01`).
  - Nếu fixture tối giản không khai báo `coco["images"]`, tự suy ra kích thước canvas theo `(ceil(max_x) + 2, ceil(max_y) + 2)`.
- `_rasterize_mask(segmentation, width, height)`:
  - Hỗ trợ nhiều polygon trên cùng một annotation (hợp pixel trên cùng ảnh nhị phân `"L"`).
  - Dùng `ImageDraw.polygon(pts, fill=1, outline=1)` để tính nhất quán cả pixel biên; bỏ qua polygon rỗng hoặc `< 3` đỉnh. Trả về `(mask_bool, area_px)` để tránh chia cho 0 khi `area_px == 0`.
  - Kiểm tra cổ tay trong mask (`_point_in_mask`): làm tròn tọa độ sang pixel gần nhất `ix = round(x), iy = round(y)` trong phạm vi `[0, width) × [0, height)`.
  - Kiểm tra chồng lấn `mat_na_trung`: chỉ duyệt cặp `i < j` (không lặp đảo chiều) và so sánh nguyên `inter * 10 > 3 * min_area` để tránh sai số dấu phẩy động tại đúng biên `30.0%`.
- `_seat_for_point(x, y, vung_ghe)` và `_box_center_in_box(inner_bbox, outer_bbox)`:
  - Tra vùng ghế trực tiếp từ `L["vung_ghe"]` (lấy từ `so_do_ghe.json` của chính lô, không hardcode tọa độ).
  - Kiểm tra `ghe_tre_lech` và `ghe_tre_khong_tre` dựa trên tâm bbox của `person` nằm trong bbox `child_seat` (tránh lỗi khi một trẻ bị gán nhầm nhãn ghế che mất cờ ghế trống ở ghế kia).
- **Sửa P2 trong `tuychon_oms_nang_cao()` (`PHASE 04-C-FIX`):**
  - `belt_seats` tái sử dụng `_image_sizes`, `_resolve_canvas_size`, `_rasterize_mask` và chỉ coi mặt nạ dây là bằng chứng hợp lệ khi `area > 0` pixel trên canvas ảnh (loại trừ polygon tọa độ lỗi hoặc nằm hoàn toàn ngoài khung ảnh; vẫn giữ ngoại lệ hai vai không Visible nhưng có mask hợp lệ).

## 4. Phần đã xong và phần còn chờ
- **Đã xong:** Triển khai đầy đủ TODO-6, TODO-7, OMS nâng cao (kèm sửa P2 `PHASE 04-C-FIX`); bộ 21 unit test độc lập trong `tests/test_qc_oms.py`; chạy kiểm thử toàn bộ 36/36 test; chạy grader `CAB-L01`, smoke run `CAB-B01`, kiểm deterministic và hash dữ liệu; 5 tài liệu handoff + `issue_fragment.csv` sơ bộ (16 dòng) và báo cáo cá nhân `report/team/2A202603325_NguyenNhatHa.md`.
- **Còn chờ (không chặn PR code):**
  - Kiểm tay toàn bộ cờ OMS mức `cao` bởi chính Hạ sau khi Hải tích hợp sinh report `CAB-B01` cuối cùng (có thể đối chiếu từ danh sách cờ sơ bộ trong `REVIEW_NOTES.md`).
  - Review PR bởi Hùng và final review bởi Hải; Hạ review phần tích hợp của Hải.
  - Báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` và Ô 5 `local/tu_cham_<MSSV>.csv` sau khi xác nhận MSSV/họ tên.
- **Đề xuất cho Lead:** Không cần đổi `INTERFACE_CONTRACT.md`, không cần thêm helper dùng chung hoặc dependency mới.
