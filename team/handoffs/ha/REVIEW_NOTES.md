# REVIEW_NOTES — Hạ (`feat/ha-oms`)

## 1. Tình trạng kiểm chứng hiện tại
- **Code & Unit Test:** Đã hoàn tất triển khai `src/qc_oms.py`, `tests/test_qc_oms.py` (18/18 test OMS pass, 33/33 test toàn repo pass) và chạy đối chiếu lô luyện `CAB-L01` (OMS bắt buộc 7/7 recall, 7/9 precision; OMS nâng cao 3/3 recall).
- **Kiểm tay ảnh `CAB-B01` (sơ bộ trên report nhánh `feat/ha-oms`):** **Nguyễn Nhật Hạ (MSSV: 2A202603325)** đã trực tiếp mở ảnh xuất từ `src/xem.py oms lo/CAB-B01 <id>` cho **11/11 cờ OMS mức `cao`** và **5/5 cờ ứng viên `ghe_tre_khong_tre` mức `thap`**, ghi đầy đủ vào `team/handoffs/ha/issue_fragment.csv` (`HA-001`..`HA-016`).
- **Đối chiếu bản tích hợp cuối:** **ĐANG CHỜ** Hải sinh `report_CAB-B01.csv` tích hợp cuối để đối chiếu lại toàn bộ danh sách cờ OMS mức `cao` (cập nhật nếu có thêm/bớt annotation hoặc quy tắc).

## 2. Kết quả kiểm tay 11 cờ OMS mức `cao` trên `lo/CAB-B01`
Nguồn: `local/ha/report_CAB-B01.csv` (nhánh `feat/ha-oms`, commit `f8738e7`). Người kiểm: **Nguyễn Nhật Hạ**.

| Mã tạm | `image_id` | `vi_tri` | `quy_tac` | Quyết định | Nguyên nhân gốc & xử lý (tóm tắt) |
| --- | ---: | --- | --- | --- | --- |
| `HA-001` | 3 | `ann=15;18` | `trung_ghe` | `loi_that` | `#18` thực tế ngồi `S4` (khớp `seat_theo_hong`), sửa `seat` của `#18` thành `S4` |
| `HA-002` | 9 | `ann=51` | `tre_ghe_lai` | `loi_that` | `#51` là `adult`, sửa `age=adult`, `can_review=false` |
| `HA-003` | 12 | `ann=85` | `thieu_thuoc_tinh` | `loi_that` | `#85` có thắt dây, bổ sung `belt=fastened` |
| `HA-004` | 17 | `ann=117` | `thieu_mat_na` | `loi_that` | **Thiếu mask thật:** S2 có dây chéo màu đen, vẽ thêm mask `diagonal` |
| `HA-005` | 19 | `ann=131;132` | `mat_na_trung` | `loi_that` | Hai annotation `lap S1` trùng khít cùng bbox `[914.1, 684.7, 122.4, 18.0]` (91.6% px), xóa 1 annotation thừa |
| `HA-006` | 21 | `ann=146;145` | `mat_na_phu_tay` | `loi_that` | Mask `#146` tô đè qua cổ tay `10`, cắt tách polygon chừa tay |
| `HA-007` | 23 | `ann=160` | `pose_dao_lr` | `loi_that` | `#160` bị ngược L/R, đảo lại chỉ số điểm L/R theo ảnh |
| `HA-008` | 26 | `ann=180` | `pose_occ_out` | `loi_that` | Điểm `14` bị ghế trước che trong khung, sửa thành `occluded=1, outside=0` |
| `HA-009` | 31 | `ann=206` | `thieu_pose` | `loi_that` | `#206` chưa chấm pose, bổ sung skeleton 17 điểm |
| `HA-010` | 33 | `ann=219` | `thieu_mat_na` | `loi_that` | **Lỗi gốc sai trạng thái `belt`:** ngực/vai bị che (khớp `belt_khong_can_cu`), đổi `belt=unknown`, không vẽ mask đoán |
| `HA-011` | 38 | `ann=246` | `thieu_mat_na` | `loi_that` | **Lỗi gốc sai `seat`:** ngồi `S3` chỉ ngó đầu sang `S4` (khớp `seat_theo_hong`), sửa `seat=S3`, không vẽ mask ở `S4` |

## 3. Kết quả kiểm tay mẫu mức `thap` và phần mức `tb` chưa kiểm
- **Đã kiểm 5/5 cờ `ghe_tre_khong_tre` (`thap`):**
  - `hop_le` (3 ca — ghế trẻ em trống hợp lệ): `img=10 ann=63` (`HA-012`), `img=18 ann=128` (`HA-013`), `img=37 ann=242` (`HA-015`).
  - `loi_that` (2 ca — thiếu nhãn trẻ trong ghế trẻ em): `img=36 ann=237` (`HA-014`), `img=39 ann=257` (`HA-016`).
- **Chưa kiểm (2 ảnh mức `tb` riêng biệt):** `img=15` (`ann=107` `seat_theo_hong`, `ann=107;106` `ghe_tre_lech`) và `img=28` (`ann=194` `pose_thieu_scope`) — ghi rõ chưa kiểm, không suy đoán.

## 4. Kiểm chéo và việc còn chờ
- **Reviewer PR #2 (`feat/ha-oms` → `lead/integration`):** Hải đã review sơ bộ, chờ kiểm thử tích hợp của Hải và kiểm chéo của Hùng.
- **Trách nhiệm kiểm chéo của Hạ:** Review bản tích hợp của Hải — chờ sau khi Hải tích hợp xong.
- **Hồ sơ cá nhân:** Đã xác nhận họ tên **Nguyễn Nhật Hạ**, MSSV **2A202603325**; đã tạo báo cáo cá nhân `report/team/2A202603325_NguyenNhatHa.md` và chuẩn bị mẫu Ô 5 ở `local/tu_cham_2A202603325.csv` (nộp riêng LMS, không commit).
- **Blocker:** Không có blocker kỹ thuật.
