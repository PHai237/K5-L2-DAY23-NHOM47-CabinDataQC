# AI_RULES — Hạ (`feat/ha-oms`)

Tài liệu ghi nhận quy tắc kiểm OMS xây dựng với hỗ trợ AI theo mẫu 4 phần (`mau/prompt_ai.md`), không dán ảnh mặt hay video thật vào AI (chỉ dùng schema JSON/CSV, hằng số guideline và tọa độ giả danh hóa).

## 1. Prompt 4 phần đã dùng (cho `todo6_bai2_mat_na` — Bài 2 mặt nạ dây an toàn)

1. **Dữ liệu vào:**
   - `L["coco"]["images"]`: danh sách `{id, file_name, width, height}`.
   - `L["ten_lop"]`: ánh xạ `category_id -> name` (`person`, `child_seat`, `item`, `seatbelt`).
   - `L["anh"][image_id]`: danh sách annotation COCO (`id`, `category_id`, `bbox=[x,y,w,h]`, `segmentation=[[x1,y1,...], ...]`, `attributes={seat, age, belt, part, ...}`).
   - `L["pose"][person_ann_id]`: dict `{point_id: {x, y, occluded, outside, scope}}` (các trường `x, y, occluded, outside` là chuỗi).
2. **Quy tắc (chép từ guideline Day 22–23):**
   - `thieu_mat_na`: `person` có `belt="fastened"` và có `seat`, nhưng ghế đó không có mặt nạ `seatbelt` nào mang `part="diagonal"` có diện tích polygon `> 0` (không lấy `lap` hoặc ghế khác thay thế).
   - `mat_na_phu_tay`: cổ tay `pose` điểm `10` hoặc `11` đang Visible (có tọa độ hợp lệ, `occluded != "1"`, `outside != "1"`) nằm trong polygon mặt nạ `part="diagonal"` (vẽ polygon ra ảnh nhị phân, không dùng bbox).
   - `mat_na_trung`: hai mặt nạ `seatbelt` khác nhau trên cùng ảnh trùng nhau **nghiêm ngặt `> 30%`** diện tích mặt nạ nhỏ hơn; bỏ qua mặt nạ diện tích `0`; không phát trùng cặp đảo chiều.
3. **Kết quả ra:**
   - Gọi callback `emit(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` với 7 đối số positional: `phan="oms"`, `doi_tuong=image_id`, `vi_tri="ann=<id>"` hoặc `"ann=<id1>;<id2>"`, `muc="cao"`, `bai="Bài 2"`.
4. **Ràng buộc:**
   - Chỉ đọc `L` (dùng `.get(...)`, không mutate `defaultdict`), không import `kiem_cabin` hay module domain khác, không dùng biến `FLAGS` toàn cục, chỉ dùng thư viện chuẩn + `PIL`/`numpy` đã có trong `requirements.txt`, không đọc ảnh/video trực tiếp.

## 2. Những điểm đã kiểm tra và chỉnh sửa trong code
1. **Biên trùng lấn chính xác `30.0%`:** chuyển điều kiện từ chia số thực `inter / min_area > 0.30` sang so sánh số nguyên `inter * 10 > 3 * min_area` để loại trừ sai số dấu phẩy động tại đúng ngưỡng 30%.
2. **Kiểm tra đa polygon và diện tích 0:** vẽ toàn bộ polygon hợp lệ (`>= 3` đỉnh) trên cùng ảnh nhị phân `"L"` bằng `ImageDraw.polygon(..., fill=1, outline=1)`, trả diện tích pixel thật và bỏ qua mask có `area == 0` để tránh `ZeroDivisionError`.
3. **Gom cờ cổ tay trên cùng cặp `(belt, person)`:** nếu cả cổ tay `10` và `11` đều nằm trong cùng một mask dây chéo, phát đúng 1 cờ liệt kê cả hai điểm thay vì phát 2 cờ trùng.
4. **Bổ sung khi kiểm thử OMS nâng cao (`ghe_tre_khong_tre`):** unit test ban đầu phát hiện lỗi ghép `p_seat == cs_seat` làm một trẻ bị gán nhầm ghế che mất cờ ghế trẻ em trống ở ghế kia; đã sửa để kiểm tra theo tâm bbox thực tế nằm trong bbox `child_seat` (chỉ fallback theo `seat` khi thiếu bbox).

## 3. Kết quả thử thật: 5 ca sai cố ý và 5 ca đúng đối chứng
Kiểm chứng tự động bằng `tests/test_qc_oms.py::AiRuleFiveFaultyFiveValidTest` (lệnh: `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_oms.py -v`, exit code `0`):

### Bộ 5 ca SAI cố ý → kết quả thật: **5/5 cờ**
1. `img=101`: `person` ghế `S1` `belt=fastened` không có mask nào → ra `thieu_mat_na` (`ann=1`).
2. `img=102`: `person` ghế `S1` `belt=fastened` chỉ có mask `part=lap`, thiếu `diagonal` → ra `thieu_mat_na` (`ann=2`).
3. `img=103`: cổ tay phải (`10`) Visible nằm trong polygon `diagonal` → ra `mat_na_phu_tay` (`ann=5;4`).
4. `img=104`: cổ tay trái (`11`) Visible nằm trong polygon `diagonal` → ra `mat_na_phu_tay` (`ann=7;6`).
5. `img=105`: hai mask trùng nhau `50%` (`> 30%`) → ra `mat_na_trung` (`ann=8;9`).

### Bộ 5 ca ĐÚNG đối chứng → kết quả thật: **0/5 cờ**
1. `img=201`: `belt=fastened` có `diagonal` đúng ghế `S1`, hai cổ tay đều ngoài polygon → `0` cờ.
2. `img=202`: mask `diagonal` tách 2 polygon chừa khoảng cổ tay `10` đi qua (dù bbox tổng vẫn chứa cổ tay) → `0` cờ.
3. `img=203`: cổ tay `10` nằm trong vùng polygon nhưng `occluded=1` → `0` cờ.
4. `img=204`: `belt=not_fastened` không có mask → `0` cờ.
5. `img=205`: hai mask chạm nhau đúng `30.0%` (`30/100 px`) → `0` cờ.
