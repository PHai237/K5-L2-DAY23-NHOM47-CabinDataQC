# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603325
- **Họ và tên:** Nguyễn Nhật Hạ
- **Tên nhóm:** NHOM47 (Lớp L2 · VinUni AI20K K5)

## Phần việc và bằng chứng

- **Phụ trách module OMS (`feat/ha-oms`, PR #2 vào `lead/integration`):**
  - Triển khai đầy đủ 3 hàm trong `src/qc_oms.py` (giữ nguyên `oms_bai1_co_ban`, interface `(L, emit)`, chỉ đọc `L`):
    - **TODO-6 (`todo6_bai2_mat_na`):** `thieu_mat_na`, `mat_na_phu_tay` (rasterize polygon bằng `PIL.ImageDraw.polygon` + `numpy`, không dùng bbox), `mat_na_trung` (`> 30%` diện tích mặt nạ nhỏ hơn, so sánh nguyên `inter * 10 > 3 * min_area`, xử lý diện tích 0 và đa polygon).
    - **TODO-7 (`todo7_bai4_pose`):** `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (`< 6` điểm Visible khi còn mốc đầu `1–5` mà thiếu `UNCERTAIN_SCOPE`), `pose_dao_lr` (vai `x(7) < x(6)`, hông `x(13) < x(12)`, không cờ cổ tay khoanh tay).
    - **OMS nâng cao (`tuychon_oms_nang_cao`):** `seat_theo_hong` (trung điểm hông `12–13` theo `so_do_ghe.json`), `belt_khong_can_cu` (hai vai không Visible và không có mask dây), `ghe_tre_lech`, `ghe_tre_khong_tre` (ứng viên mức `thap`).
  - Viết bộ 18 unit test độc lập trong `tests/test_qc_oms.py` (gồm bộ kiểm chứng AI 5 ca sai → 5 cờ và 5 ca đúng → 0 cờ); toàn bộ suite đạt **33/33 PASS**.
  - Chạy kiểm thử trên lô luyện `luyen/CAB-L01`: riêng phần OMS bắt buộc đạt **Recall 7/7 (100.0%)**, **Precision 7/9 (77.8%)**; riêng phần OMS nâng cao đạt **Recall 3/3 (100.0%)**, **Precision 3/6 (50.0%)**.
- **Kiểm tay ảnh `lo/CAB-B01` và bàn giao handoff:**
  - Hoàn thiện 5 file handoff trong `team/handoffs/ha/` (`IMPLEMENTATION.md`, `TEST_RESULTS.md`, `QC_RULES.md`, `AI_RULES.md`, `REVIEW_NOTES.md`) cùng bảng kiểm tay `team/handoffs/ha/issue_fragment.csv` (`HA-001`..`HA-016`).
  - Đã trực tiếp mở ảnh bằng `src/xem.py` kiểm toàn bộ **11/11 cờ OMS mức `cao`** và **5/5 cờ `ghe_tre_khong_tre` mức `thap`** trên report nhánh `feat/ha-oms` (sẽ đối chiếu lại với report tích hợp cuối của Hải).

## Điều rút ra

- **Cờ là câu hỏi, phải truy nguyên nhân gốc thay vì sửa máy móc theo tên cờ:** Trên `lo/CAB-B01`, script cùng phát 3 cờ `thieu_mat_na` ở ảnh 17, 33 và 38 nhưng khi mở ảnh kiểm tay lại ra 3 nguyên nhân gốc khác nhau:
  - **Ảnh 17 (`ann=117`):** thiếu mặt nạ thật (trên ảnh thấy rõ dây chéo màu đen ở ghế `S2` nhưng chỉ có mask `lap`) → cần vẽ bổ sung polygon `diagonal`.
  - **Ảnh 33 (`ann=219`):** ngực và vai bị che không thấy dây, người gán nhãn đã đoán `belt=fastened` → cần đổi `belt=unknown`, tuyệt đối không vẽ thêm mask dây đoán.
  - **Ảnh 38 (`ann=246`):** hành khách thực tế ngồi `S3` (mask `diagonal` `S3` đã có sẵn), chỉ ngó đầu sang `S4` nên bị gán sai `seat=S4` → cần sửa `seat=S3` theo hông, không vẽ mask ở `S4`.
- **Phân biệt ca hợp lệ và ca thiếu nhãn ở cờ ứng viên mức thấp:** Trong 5 cờ `ghe_tre_khong_tre`, mở ảnh mới phân biệt được 3 ghế trẻ em trống hợp lệ (ảnh 10, 18, 37 — giữ nguyên) và 2 ghế có trẻ nhưng bị bỏ sót nhãn `person` (ảnh 36, 39 — cần vẽ bổ sung).
- **Tránh lỗi ẩn khi 2 mask chồng khít:** Ở ảnh 19 (`ann=131;132`), hai mask `lap S1` có cùng bbox nên chồng khít lên nhau, nhìn bằng mắt thường rất dễ bỏ lọt nếu không có script kiểm trùng pixel và đối chiếu JSON.
