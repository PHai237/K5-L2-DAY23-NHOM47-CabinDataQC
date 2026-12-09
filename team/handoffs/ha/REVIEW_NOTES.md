# REVIEW_NOTES — Hạ (`feat/ha-oms`)

## 1. Tình trạng kiểm chứng hiện tại
- **Code & Unit Test:** Đã hoàn tất triển khai `src/qc_oms.py`, `tests/test_qc_oms.py` (18/18 test OMS pass, 33/33 test toàn repo pass) và chạy đối chiếu lô luyện `CAB-L01` (OMS bắt buộc 7/7 recall, 7/9 precision; OMS nâng cao 3/3 recall).
- **Kiểm tay ảnh `CAB-B01`:** **CHƯA THỰC HIỆN / ĐANG CHỜ**. Theo `team/tasks/HA.md` và `team/OWNERSHIP.md`, việc mở ảnh kiểm tay xác nhận cờ OMS phải do chính người học (Hạ) thực hiện và bắt buộc đối chiếu trên **report tích hợp cuối cùng của Hải** (không tự xác nhận thay người học bằng AI, không bịa quyết định hay ảnh cắt).

## 2. Danh sách cờ OMS mức `cao` sơ bộ trên `lo/CAB-B01` (từ smoke run nhánh `feat/ha-oms`)
Nguồn: `local/ha/report_CAB-B01.csv` (chạy trên nhánh `feat/ha-oms`, nền `2ca0f79`). Có **11 cờ OMS mức `cao`** cần Hạ mở ảnh bằng `src/xem.py oms lo/CAB-B01 <image_id>` để xác nhận và đối chiếu lại sau khi Hải tích hợp:

| STT | `image_id` | `vi_tri` | `quy_tac` | `bai` | Tóm tắt cờ | Trạng thái kiểm tay |
| ---: | ---: | --- | --- | --- | --- | --- |
| 1 | 3 | `ann=15;18` | `trung_ghe` | Bài 1 | ghế S5: 2 adult | Chưa kiểm (chờ Hạ + report cuối) |
| 2 | 9 | `ann=51` | `tre_ghe_lai` | Bài 1 | trẻ ở ghế lái S1 | Chưa kiểm (chờ Hạ + report cuối) |
| 3 | 12 | `ann=85` | `thieu_thuoc_tinh` | Bài 1 | thiếu `belt` | Chưa kiểm (chờ Hạ + report cuối) |
| 4 | 17 | `ann=117` | `thieu_mat_na` | Bài 2 | ghế S2 `fastened` thiếu `diagonal` | Chưa kiểm (chờ Hạ + report cuối) |
| 5 | 19 | `ann=131;132` | `mat_na_trung` | Bài 2 | trùng 91.6% (1806/1971 px) | Chưa kiểm (chờ Hạ + report cuối) |
| 6 | 21 | `ann=146;145` | `mat_na_phu_tay` | Bài 2 | mask phủ cổ tay Visible `[10]` | Chưa kiểm (chờ Hạ + report cuối) |
| 7 | 23 | `ann=160` | `pose_dao_lr` | Bài 4 | đảo vai & hông theo ảnh | Chưa kiểm (chờ Hạ + report cuối) |
| 8 | 26 | `ann=180` | `pose_occ_out` | Bài 4 | điểm `[14]` vừa `occ` vừa `out` | Chưa kiểm (chờ Hạ + report cuối) |
| 9 | 31 | `ann=206` | `thieu_pose` | Bài 4 | person không có skeleton pose | Chưa kiểm (chờ Hạ + report cuối) |
| 10 | 33 | `ann=219` | `thieu_mat_na` | Bài 2 | ghế S5 `fastened` thiếu `diagonal` | Chưa kiểm (chờ Hạ + report cuối) |
| 11 | 38 | `ann=246` | `thieu_mat_na` | Bài 2 | ghế S4 `fastened` thiếu `diagonal` | Chưa kiểm (chờ Hạ + report cuối) |

Ngoài ra còn 6 cờ OMS mức `tb` (`img=28 ann=194 pose_thieu_scope`, `img=3 ann=18 seat_theo_hong`, `img=15 ann=107 seat_theo_hong`, `img=15 ann=107;106 ghe_tre_lech`, `img=33 ann=219 belt_khong_can_cu`, `img=38 ann=246 seat_theo_hong`) và 5 ứng viên mức `thap` (`ghe_tre_khong_tre` ở `img=10, 18, 36, 37, 39`) để Hạ mở ảnh chọn mẫu bổ sung vào `issue_fragment.csv` khi kiểm tay.

## 3. Kiểm chéo và việc còn chờ
- **Reviewer PR của Hạ:** Hùng (kiểm chéo) và Hải (final review) — **chưa review** (chờ sau khi mở PR `feat/ha-oms` -> `lead/integration`).
- **Trách nhiệm kiểm chéo của Hạ:** Review bản tích hợp của Hải — **chưa thực hiện** (chờ Hải tích hợp xong các PR vào `lead/integration`).
- **Thông tin cá nhân:** Chưa điền báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` và Ô 5 `local/tu_cham_<MSSV>.csv` vì chưa có xác nhận MSSV/họ tên đầy đủ của Hạ trong phiên này.
- **Blocker:** Không có blocker kỹ thuật ở phần code/test độc lập của Hạ.
