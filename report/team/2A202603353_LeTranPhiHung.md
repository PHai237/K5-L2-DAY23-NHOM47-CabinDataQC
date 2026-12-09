# Báo cáo cá nhân · Day 23

- MSSV: 2A202603353
- Họ và tên: Lê Trần Phi Hùng
- Nhóm: NHOM47 · L2

## Phần việc và bằng chứng

Tôi phụ trách module DMS trên nhánh `feat/hung-dms`: TODO-3 đối chiếu sự kiện với nhãn từng frame, TODO-4 kiểm EAR theo từng mắt và từng clip, TODO-5 kiểm cấu trúc 50 điểm mặt. Tôi cũng triển khai các cờ nâng cao cho MAR, số sự kiện theo kịch bản và vị trí/chuyển động landmark. Thiết kế, đối chứng và giới hạn được ghi tại `team/handoffs/hung/IMPLEMENTATION.md` và `QC_RULES.md`.

Trên nhánh DMS riêng, 13/13 unit test DMS và 28/28 unittest đạt. CAB-L01 cho 46 cờ: 16 TP riêng biệt, 28 FP và 2 trùng; riêng phần bắt buộc precision 14/38 và recall 14/26. Đây là kết quả thử của nhánh thành viên, không phải chỉ số của bản nhóm chốt. Lệnh chạy và mẫu số nằm trong `team/handoffs/hung/TEST_RESULTS.md`. PR #3 đã được Hải nghiệm thu và merge vào `lead/integration`.

Tôi kiểm chéo PR OMS của Hạ tại HEAD `f8738e7`, chạy 18 test OMS và toàn bộ 33 test trên HEAD đó, đối chiếu CAB-L01 và smoke CAB-B01. Tôi ghi hai lỗi cần sửa trước merge và ba điểm cần Hải chốt diễn giải trong `team/handoffs/hung/PR2_REVIEW.md`; Hải đã ghi nhận biên bản.

## Điều rút ra và phần chờ kiểm tay

Cờ tự động là câu hỏi để kiểm tay. EAR thấp có thể do nhãn mắt, điểm landmark hoặc lóa kính; chỉ số một mình không quyết định được nguyên nhân. Codex đã xem video và overlay của năm mục HUNG-001–005, ghi frame và căn cứ trong `issue_fragment.csv` và `REVIEW_NOTES.md`. Tôi đã kiểm tra lại và xác nhận đồng ý cả năm kết luận: mốc phone đảo, event nhắm mắt quá ngắn, hai cờ cùng một khoảng ngáp lệch và điểm mốc mắt trái khiến EAR thấp dù mắt mở. Năm cờ này tương ứng bốn nguyên nhân; không suy ra precision toàn lô từ mẫu chọn này.
