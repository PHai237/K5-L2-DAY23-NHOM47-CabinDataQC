# IMPLEMENTATION — Dương · hồ sơ (qc_hoso)

- Branch: `feat/duong-hoso`, tạo từ scaffold `2ca0f79638ea1f7198d0eb30f3ac891aac4a7d2b` ("chore(team): prepare conflict-free Day23 QC scaffold and member workflows", xác minh bằng `git log origin/main --fixed-strings --grep`).
- File sửa: `src/qc_hoso.py`, `tests/test_qc_hoso.py` (mới), `team/handoffs/duong/**`. Không sửa `kiem_cabin.py`, `qc_common.py`, test chung, module DMS/OMS.
- Code do trợ lý AI (Claude Code) viết theo prompt `team/prompts/DUONG_CODEX.md` trong phiên của Dương; Dương chưa ghi nhận đã đọc/duyệt từng dòng (xem REVIEW_NOTES).

## Interface

Giữ nguyên `checker(L, emit)`, chỉ đọc `L` (dùng `.get`, không ghi vào dict/defaultdict), không import `kiem_cabin` hay module khác, không có `FLAGS`. Emit 7 đối số positional. Helper riêng `_bang` (báo `ValueError` khi thiếu bảng bắt buộc), `_gt` (strip, trả `None` khi thiếu cột), `_co_toa_do`, `_vi_tri` nằm trong `qc_hoso.py`.

## Mode

| Hằng | Trước | Sau | Điều kiện đổi |
| --- | --- | --- | --- |
| `CONSENT_MODE` | baseline | **todo1** | TODO-1 + 15 test consent pass |
| `IDENTITY_MODE` | baseline | **advanced** | advanced bao phủ tên Ho_Ten + GPS có toạ độ của basic, thêm mẫu mở rộng, bỏ "GPS tắt"; 13 test pass |

Dispatcher `kiem_phieu`/`kiem_danh_tinh` không đổi: mỗi lần chỉ gọi một checker, không fallback theo số cờ. `hoso_thieu_phieu_co_ban` và `hoso_danh_tinh_co_ban` giữ nguyên làm API cũ.

## Hàm

| Hàm | Trạng thái | Thiết kế |
| --- | --- | --- |
| `todo1_hoso_phieu` | Xong | Duyệt manifest; chỉ `source == "real"`. Mỗi file tối đa 1 cờ, ưu tiên `thieu_phieu` → `phieu_khong_ton_tai` → `phieu_sai_nguoi` → `phieu_khong_hop_le` (gộp mọi lý do: thiếu cột tick, tick ≠ "1", `nguoi_tick ≠ nguoi_tham_gia`, `trang_thai = da_rut`). vi_tri `consent_id`. |
| `todo2_hoso_chia_tap_ma_tran` | Xong | a) file synth có split `test` → `synth_trong_test` (file, `split`); person có ≥1 file train và ≥1 file test → `ro_ri_nguoi` (person_id, `split`). Bỏ qua file không có trong chia_tap, split khác train/test. b) Đếm file real duy nhất theo (`phu_kien` từ nguoi_tham_gia, `light`); duyệt đủ `hang × cot` của JSON; `n < muc_tieu_moi_o` → `o_thieu` (`ma_tran`, `phu_kien|light`). Người không có trong nguoi_tham_gia không được đếm (không bịa phụ kiện). |
| `tuychon_danh_tinh_nang_cao` | Xong | Tên: Ho_Ten (basic) → `danh_tinh_ten`; họ phổ biến + 2 tiếng nối `._-` mọi kiểu chữ → `danh_tinh_ten_nang_cao`. Toạ độ thập phân (≥3 số lẻ, kiểm miền lat/lon) hoặc độ-phút: có chữ GPS → `danh_tinh_gps`, không → `danh_tinh_gps_nang_cao`; chữ GPS không kèm toạ độ → không cờ. Biển số VN → `danh_tinh_bien_so`. vi_tri là cột thật chứa mẫu (`file`, `ghi_chu`, `file+ghi_chu`). chi_tiet không chép lại giá trị nhạy cảm. |

## Còn lại / không làm

- Không sửa orchestration, không tự ghi report/issue chính thức.
- Không kiểm `phien_ban` phiếu (không có trong guideline TODO-1).
- Giới hạn regex tên/biển số: xem QC_RULES.md.
