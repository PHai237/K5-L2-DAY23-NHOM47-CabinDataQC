# Kiểm chứng DMS

Ngày 09/12/2026 GMT+7. Từ report CAB-B01 thử trên nhánh `feat/hung-dms`, chọn hai cờ DMS cơ bản, hai cờ TODO-3 và một cờ TODO-4 để đối chiếu CSV, overlay và video. Danh sách năm mục cùng vị trí, frame đã xem, quy tắc, quyết định, bằng chứng và việc cần làm nằm trong `team/handoffs/hung/issue_fragment.csv`.

Overlay ở `local/hung/`; video gốc ở `lo/CAB-B01/dms/video/`. Frame trích ở `local/hung/review_frames/` được Git bỏ qua. Hùng đã cung cấp họ tên Lê Trần Phi Hùng và MSSV 2A202603353. Hải đã nghiệm thu code DMS APPROVE; bản nhóm 82 cờ được chốt riêng.

## Kiểm video và xác nhận của Hùng

Hùng đã kiểm tra lại video và xác nhận cả năm quyết định trong `issue_fragment.csv`. HUNG-003/004 cùng một khoảng event ngáp lệch, nên năm cờ phản ánh bốn nguyên nhân. Đây là mẫu chọn theo mã cờ, không dùng để ước lượng precision toàn lô.

Bước sửa nhãn cần chốt biên sự kiện và điểm landmark trên dữ liệu gốc. Handoff này chỉ ghi evidence; không sửa dữ liệu gốc, code, test hoặc report 82 cờ của nhóm.
