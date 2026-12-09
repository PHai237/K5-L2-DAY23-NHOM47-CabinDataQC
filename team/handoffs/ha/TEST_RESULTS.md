# TEST_RESULTS — Hạ (`feat/ha-oms`)

## 1. Môi trường thực thi
- **Python:** `3.13.17` trong `.venv` (`.venv\Scripts\python.exe`, dùng trực tiếp không cần activation).
- **Dependencies (`requirements.txt`):** `numpy==2.5.5`, `Pillow==13.0.0`, `matplotlib==3.11.2`.
- **Commit nền:** `2ca0f79638ea1f7198d0eb30f3ac891aac4a7d2b` trên branch `feat/ha-oms`.

## 2. Kết quả chạy unit test thật (cập nhật sau `PHASE 04-C-FIX`)

- **Quy trình RED → GREEN cho P2 (`tuychon_oms_nang_cao`):**
  - **RED (trên code cũ trước sửa P2):** `test_belt_khong_can_cu_zero_pixel_or_out_of_canvas_mask_still_flags` FAIL (`AssertionError: ['ann=1'] != ['ann=1', 'ann=3', 'ann=4']`) vì mask nằm ngoài canvas `1280x800` và mask tọa độ lỗi (`0` pixel) không bị cờ.
  - **GREEN (sau sửa P2 tái sử dụng `_rasterize_mask` + `_resolve_canvas_size`, yêu cầu `area > 0`):** **21/21 PASS**.

| Lệnh | Exit code | Kết quả |
| --- | ---: | --- |
| `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_oms.py -v` | `0` | **21/21 PASS** (`0.073s`) |
| `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v` | `0` | **36/36 PASS** (21 OMS + 7 architecture + 8 grading/tools gốc) |

Các nhóm test trong `tests/test_qc_oms.py`:
- `ContractTest` (1 test): bất biến input `L`, không chèn key vào `defaultdict`, kiểm định dạng `phan`/`vi_tri`/`muc`.
- `Todo6SeatbeltMaskTest` (8 test): `thieu_mat_na` (thiếu mask, chỉ có `lap`, có `diagonal` ghế khác, `not_fastened`/`unknown`, thiếu `seat`), `mat_na_phu_tay` (cổ tay Visible trong mask, mask tách 2 polygon chừa tay, cổ tay `occluded`/`outside`), `mat_na_trung` (biên đúng `30%` vs `40%`, không lặp đảo chiều, diện tích 0, nhiều polygon, fallback canvas size đã sửa `make_lot` kiểm thật `L["coco"]["images"] == []`).
- `Todo7PoseTest` (6 test): `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (biên `5` vs `6` điểm Visible, có/không `UNCERTAIN_SCOPE`, hết mốc đầu 1–5, thiếu tọa độ, **mixed scope assumption**), `pose_dao_lr` (đảo vai, đảo hông, khoanh tay hợp lệ, vai bị `occluded`, **biên hòa `x(L) == x(R)` không cờ**).
- `OmsAdvancedTest` (4 test): `seat_theo_hong`, `belt_khong_can_cu` (vai che không có mask vs vai che có mask hợp lệ vs **P2 regression mask 0 pixel / polygon ngoài canvas**), `ghe_tre_lech` & `ghe_tre_khong_tre` & trẻ đúng ghế.
- `AiRuleFiveFaultyFiveValidTest` (2 test): 5 ca sai cố ý ra đúng 5 cờ; 5 ca đúng đối chứng ra đúng 0 cờ.

## 3. So sánh trước / sau trên lô luyện `luyen/CAB-L01`
Lệnh chạy:
```powershell
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py luyen/CAB-L01 --out local/ha/report_luyen.csv
.\.venv\Scripts\python.exe -X utf8 src/cham_report.py local/ha/report_luyen.csv luyen/dap_an_CAB-L01.csv
```
Exit code: `0` cho cả hai lệnh.

### Tổng toàn hệ thống (Hồ sơ và DMS vẫn đang ở baseline scaffold)

| Chỉ số | Baseline (`2ca0f79`) | Sau triển khai OMS (`feat/ha-oms`) |
| --- | ---: | ---: |
| Tổng số cờ | 30 | 42 |
| Trúng riêng biệt (TP) | 8 | 15 |
| Cờ trùng (duplicate) | 0 | 0 |
| Cờ nhầm (FP) | 22 | 27 |
| Bắt buộc — Recall (mẫu số 26) | `8/26` (`30.8%`) | `12/26` (`46.2%`) |
| Bắt buộc — Precision | `8/30` (`26.7%`) | `12/36` (`33.3%`) |
| Điểm cộng — Recall (mẫu số 5) | `0/5` (`0.0%`) | `3/5` (`60.0%`) |
| Điểm cộng — Precision | `0/0` (`0.0%`) | `3/6` (`50.0%`) |

*Ghi chú:* Mục tiêu toàn hệ thống (recall ≥ 80%, precision ≥ 70%) áp dụng sau khi tích hợp đủ Hồ sơ (Dương), DMS (Hùng) và OMS (Hạ); riêng branch `feat/ha-oms` còn 22 FP baseline từ `hoso_thieu_phieu_co_ban` + `hoso_danh_tinh_co_ban` và các TODO của Hồ sơ/DMS chưa làm.

### Riêng phần OMS trên `luyen/CAB-L01`

| Nhóm OMS | Cờ phát ra | TP | FP | Recall (mẫu số) | Precision (mẫu số) |
| --- | ---: | ---: | ---: | ---: | ---: |
| OMS bắt buộc (Bài 1 + TODO-6 + TODO-7) | 9 | 7 | 2 | `7/7` (`100.0%`) | `7/9` (`77.8%`) |
| OMS nâng cao (điểm cộng) | 6 | 3 | 3 | `3/3` (`100.0%`) | `3/6` (`50.0%`) |

Chi tiết 5 cờ OMS không khớp đáp án chính thức trên `CAB-L01` (đều là hiện tượng thứ cấp hoặc ứng viên đúng bản chất quy tắc):
- `thieu_mat_na` (2 cờ): `img=3 ann=19` (person bị gán nhầm `seat=S4` trong khi mask ở `S5`, cũng được bắt bởi `seat_theo_hong`) và `img=13 ann=73` (ngực bị che nhưng ghi `belt=fastened` và không có mask, cũng được bắt bởi `belt_khong_can_cu`).
- `seat_theo_hong` (1 cờ): `img=2 ann=13` (người ngồi vùng `S4` nhưng bị gán nhầm `seat=S3` gây `trung_ghe`).
- `ghe_tre_khong_tre` (2 cờ): `img=1 ann=4` và `img=16 ann=88` (ghế trẻ em trống hợp lệ; theo guideline đây là cờ ứng viên mức `thap`, bắt buộc mở ảnh để phân biệt ghế trống hay thiếu nhãn trẻ).

## 4. Smoke run trên `lo/CAB-B01` và viewer `xem.py`
Lệnh chạy:
```powershell
.\.venv\Scripts\python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out local/ha/report_CAB-B01.csv
.\.venv\Scripts\python.exe -X utf8 src/xem.py oms luyen/CAB-L01 9
```
- Exit code: `0` cho cả hai lệnh. `xem.py` tạo ảnh PNG hợp lệ (đã chuyển vào `local/ha/xem_oms_9.png`, không commit).
- **Không tuyên bố ground-truth precision/recall cho `CAB-B01`** (không có đáp án công khai).
- Thống kê cờ OMS sinh ra trên smoke run `CAB-B01` (22 cờ OMS trong tổng 83 cờ của branch, không đổi trước/sau `PHASE 04-C-FIX`):
  - **Mức `cao` (11 cờ):** `trung_ghe` (1), `tre_ghe_lai` (1), `thieu_thuoc_tinh` (1), `thieu_mat_na` (3), `mat_na_trung` (1), `mat_na_phu_tay` (1), `pose_dao_lr` (1), `pose_occ_out` (1), `thieu_pose` (1).
  - **Mức `tb` (6 cờ):** `pose_thieu_scope` (1), `seat_theo_hong` (3), `ghe_tre_lech` (1), `belt_khong_can_cu` (1).
  - **Mức `thap` (5 cờ):** `ghe_tre_khong_tre` (5 — ứng viên cần mở ảnh).

## 5. Kiểm tính deterministic và tính toàn vẹn dữ liệu gốc (`PHASE 04-C-FIX`)
- **Deterministic report (chạy 2 lần liên tiếp so SHA-256 từng byte):**
  - `CAB-L01`: khớp 100% (`2b8a4e409f2bfe2d...`).
  - `CAB-B01`: khớp 100% (`f189632164d7c97b...`).
- **Hash dữ liệu đầu vào (`git diff --stat 2ca0f79 -- luyen lo src/cabin_chuan.py src/cham_report.py src/xem.py` rỗng — 0 byte thay đổi):**
  - `luyen/CAB-L01/oms/instances_default.json`: `ec567207ad2c9a91`
  - `luyen/CAB-L01/oms/pose_points.csv`: `a252f0a42ef3e20a`
  - `luyen/CAB-L01/oms/so_do_ghe.json`: `fdbe73a9e660fb8f`
  - `luyen/dap_an_CAB-L01.csv`: `02075e13edd0ae4f`
  - `lo/CAB-B01/oms/instances_default.json`: `0a39a628ffde228c`
  - `lo/CAB-B01/oms/pose_points.csv`: `fa55042673667b33`
  - `lo/CAB-B01/oms/so_do_ghe.json`: `fdbe73a9e660fb8f`
