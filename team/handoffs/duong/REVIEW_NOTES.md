# REVIEW_NOTES — hồ sơ

## Ai đã kiểm gì

- **Trợ lý AI (Claude Code)**, 2026-12-09, code ở commit `15c82be` (`feat/duong-hoso`): đối chiếu từng cờ hồ sơ CAB-B01 với bảng gốc bằng `grep`/`awk`/Python, đếm lại ma trận độc lập bằng `awk` (khớp checker từng ô), dựng bảng truy vết phiếu → file. Đây là đối chiếu tự động, **không phải kiểm tay của người học**.
- **Dương**: 2026-12-09 tự mở bảng hồ sơ CAB-B01 kiểm tay đủ 18 issue DUONG-001…018 theo checklist bên dưới, xác nhận cả 18 là lỗi thật; `quyet_dinh` trong `issue_fragment.csv` đổi sang `loi_that`. DUONG-019 giữ đối chứng hợp lệ, không tính vào số cờ đã xác nhận. (Dương tự xác nhận trong phiên; AI chỉ chép kết quả vào file.)
- **Hải**: review và APPROVE PR #1, merge vào `lead/integration` tại head `06b504b` (merge commit `d4b9ac5`). PR #4 (bổ sung) chờ Hải review.

## Checklist kiểm tay CAB-B01 (report `local/duong/report_CAB-B01.csv`, 29 cờ hồ sơ)

Số dòng tính cả dòng header (dòng 1 = header), bảng trong `lo/CAB-B01/hoso/`. Trong VS Code: mở file, `Ctrl+G` → số dòng.

| Issue | Cờ script | Mở ở đâu | Giá trị AI quan sát | Đề xuất (AI) | Dương tự xem (ngày, kết luận) |
| --- | --- | --- | --- | --- | --- |
| DUONG-001 | thieu_phieu cab_2033.mp4 | manifest:33 · consent_id, ghi_chu | consent_id trống, real, "phiếu gửi sau" | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-002 | thieu_phieu cab_2275.mp4 | manifest:269 · consent_id, ghi_chu | trống, real, "đã đồng ý miệng" | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-003 | phieu_sai_nguoi cab_2094.mp4 | manifest:93 (P002, C001); phieu_dong_y:2 · person_id | C001 thuộc P001 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-004 | phieu_khong_hop_le ×5 | phieu_dong_y:22 · trang_thai, ngay_rut; 5 file ở bảng truy vết | da_rut, 2026-12-01 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-005 | phieu_khong_hop_le ×5 | phieu_dong_y:27 · rut_lai | 0 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-006 | phieu_khong_hop_le ×4 | phieu_dong_y:46 · nguoi_tick | nhan_vien | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-007 | synth_trong_test syn_0001.png | manifest:302 · source; chia_tap:302 · split | synth, test | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-008 | synth_trong_test syn_0002.png | manifest:303; chia_tap:303 | synth, test | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-009 | synth_trong_test syn_0003.png | manifest:304; chia_tap:304 | synth, test | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-010 | ro_ri_nguoi P002 | chia_tap:73 (cab_2074 train); :93, :174, :233, :253, :274 (test) | 1 train / 5 test | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-011 | o_thieu khau_trang\|dem_ir | manifest (light) × nguoi_tham_gia (phu_kien); muc_tieu.json | 7/10 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-012 | o_thieu khau_trang\|nang_gat | như trên | 0/10 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-013 | o_thieu khau_trang\|ham | như trên | 8/10 | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-014 | danh_tinh_ten Nguyen_Van_An_ngap.mp4 | manifest:123 · file | tên dạng Ho_Ten | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-015 | danh_tinh_ten_nang_cao tran.thi.binh_dms03.mp4 | manifest:122 · file | họ + tên chữ thường | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-016 | danh_tinh_gps cab_2252.mp4 | manifest:246 · ghi_chu | GPS + toạ độ | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-017 | danh_tinh_gps_nang_cao cab_2078.mp4 | manifest:77 · ghi_chu | toạ độ không chữ GPS | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-018 | danh_tinh_bien_so cab_2276.mp4 | manifest:270 · ghi_chu | biển số NNL-NNN.NN | lỗi thật | 2026-12-09, lỗi thật |
| DUONG-019 | (script không cờ) cab_2019.mp4 | manifest:19 · ghi_chu | "GPS tắt khi thu", không toạ độ | **hợp lệ — đối chứng, không tính vào số cờ đã xác nhận** | |

Gợi ý kiểm ma trận (DUONG-011…013) không cần đếm tay 300 dòng: lọc manifest `source=real` theo `light`, tra `phu_kien` của từng person_id trong nguoi_tham_gia; hoặc chạy lại lệnh `awk` ở cuối file và so với số trên.

## Truy vết phiếu → file (DUONG-004/005/006)

Lấy từ `manifest.csv` (cột consent_id) và report CAB-B01 tại `15c82be`. Mọi file dùng ba phiếu này đều được checker phát đúng 1 cờ `phieu_khong_hop_le` (vi_tri `consent_id`); không có cờ `phieu_khong_hop_le` nào ngoài danh sách. Tất cả đều `source=real`, `split=train`.

| Issue | Phiếu (phieu_dong_y) | person_id | File bị cờ (dòng manifest) |
| --- | --- | --- | --- |
| DUONG-004 | C021 (dòng 22) — trang_thai=da_rut | P021 | cab_2042.mp4 (41), cab_2051.mp4 (50), cab_2184.mp4 (181), cab_2220.mp4 (217), cab_2279.mp4 (273) |
| DUONG-005 | C026 (dòng 27) — rut_lai=0 | P026 | cab_2214.mp4 (211), cab_2230.mp4 (225), cab_2251.mp4 (245), cab_2260.mp4 (254), cab_2290.mp4 (284) |
| DUONG-006 | C045 (dòng 46) — nguoi_tick=nhan_vien | P045 | cab_2082.mp4 (81), cab_2115.mp4 (113), cab_2242.mp4 (236), cab_2255.mp4 (249) |

14 cờ script ↔ 3 issue phiếu. Khi tính số cờ đã xác nhận, Hải quyết định đếm theo issue (3) hay theo dòng report (14).

## Đã kiểm thêm / chưa kiểm

- Mọi consent_id khác rỗng trong manifest CAB-B01 đều có trong phieu_dong_y (0 `phieu_khong_ton_tai` là đúng) — AI kiểm.
- Chưa kiểm: tên/toạ độ dạng khác ngoài regex; chưa đọc hết 354 dòng manifest bằng mắt.
- Giới hạn regex giữ nguyên theo chỉ đạo của Hải, ghi trong QC_RULES.md.

## Blocker / việc tiếp

- Kiểm tay 18 issue: đã xong (2026-12-09).
- Kiểm chéo DMS của Hùng: PR #3 (`feat/hung-dms`) đã mở; kết quả chạy/đọc code ở `CROSS_REVIEW_PR3.md` (AI chạy trong phiên Dương, Dương cần đọc lại trước khi gửi Hùng/Hải).
- Họ tên/MSSV Dương gửi Hải để Hải điền `TEAM.md` (Dương không sửa file chung).

## Lệnh đếm lại ma trận

```sh
cd lo/CAB-B01/hoso
awk -F, 'NR==FNR{if(FNR>1)pk[$1]=$3;next} FNR>1 && $6=="real"{c[pk[$2]"|"$5]++} END{for(k in c)print k, c[k]}' nguoi_tham_gia.csv manifest.csv | sort
```
