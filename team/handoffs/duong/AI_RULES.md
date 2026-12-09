# AI_RULES — hồ sơ

Công cụ: Claude Code (trợ lý AI trong VS Code), phiên của Dương ngày 2026-12-09. Không đưa ảnh/video vào AI; chỉ schema CSV, docstring, code và giá trị mã hoá (P0xx, C0xx, toạ độ trong ghi chú của bộ lab mô phỏng).

## Prompt bốn phần đã dùng

Prompt gốc: `team/prompts/DUONG_CODEX.md` (đã có trong repo), tóm tắt theo 4 phần:

1. **Input**: `hoso/manifest.csv` (file/person_id/scenario/light/source/consent_id/ghi_chu), `nguoi_tham_gia.csv` (person_id/phu_kien), `phieu_dong_y.csv` (consent_id/person_id, 6 tick, nguoi_tick/trang_thai), `chia_tap.csv` (file/split), `muc_tieu.json` (hang/cot/muc_tieu_moi_o), qua dict `L` chỉ đọc.
2. **Guideline**: docstring TODO-1/TODO-2/tuỳ chọn danh tính; README "synthetic không cần phiếu"; bảng mã `docs/ma-quy-tac.md`.
3. **Output**: `emit(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)`; mã/vị trí theo bảng trong prompt.
4. **Ràng buộc**: không import kiem_cabin, không mutate L, không FLAGS, không hardcode ID/đáp án, không chạy basic song song, test unittest có đối chứng.

## Code AI viết / sửa

`todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran`, `tuychon_danh_tinh_nang_cao`, helper `_bang/_gt/_co_toa_do/_vi_tri`, hằng guideline, đổi hai mode; `tests/test_qc_hoso.py`. Sau lần chạy đầu không cần sửa logic (44/44 pass, CAB-L01 hồ sơ 10/10, 0 cờ nhầm). Thiết kế chủ động sửa FP của basic: bỏ cờ "GPS tắt" và không đòi phiếu với synthetic.

## Kết quả thật 5 sai / 5 đúng

Chạy bằng fixture trong `tests/test_qc_hoso.py` (log `local/duong/ai_5sai_5dung.txt`). Output nguyên văn:

```text
== TODO-1 consent: 5 sai
s1.mp4 ['thieu_phieu'] clip real của P1 không có consent_id
s2.mp4 ['phieu_khong_ton_tai'] consent_id C9 không có trong phieu_dong_y.csv
s3.mp4 ['phieu_sai_nguoi'] phiếu C1 thuộc P1 nhưng clip của P2
s4.mp4 ['phieu_khong_hop_le'] phiếu C1: trang_thai=da_rut
s5.mp4 ['phieu_khong_hop_le'] phiếu C1: chưa tick rut_lai; nguoi_tick=nhan_vien (cần nguoi_tham_gia)
== TODO-1 consent: 5 dung
d1.mp4 []        # phiếu đủ, đúng người
d2.png []        # synth không phiếu
d3.png []        # synth không phiếu, bảng phiếu có dòng khác
d4.mp4 []        # khoảng trắng quanh P1/C1
d5.mp4 []        # ghi_chu "GPS tắt", phiếu hợp lệ
== Danh tinh nang cao: 5 sai
Le_Thi_Hoa.mp4 [('file', 'danh_tinh_ten')]
tran.thi.binh_dms03.mp4 [('file', 'danh_tinh_ten_nang_cao')]
c3.mp4 [('ghi_chu', 'danh_tinh_gps')]
c4.mp4 [('ghi_chu', 'danh_tinh_gps_nang_cao')]
c5.mp4 [('ghi_chu', 'danh_tinh_bien_so')]
== Danh tinh nang cao: 5 dung
cab_1.mp4 []     # "GPS tắt khi thu"
cab_2.mp4 []     # "phiếu gửi sau"
cab_3.mp4 []     # "ngày 2026-12-01, DMS-02"
cab_4.mp4 []     # "ho_so xe, do_kinh"
syn_0001.png []
```

(Chú thích sau `#` là mô tả fixture, thêm khi chép vào đây.) 10/10 đúng kỳ vọng cho mỗi quy tắc. Kết quả này do AI chạy; Dương/Hải cần tự chạy lại lệnh trong TEST_RESULTS trước khi dùng cho `ket-qua/prompt_ai.md` (Hải tổng hợp).
