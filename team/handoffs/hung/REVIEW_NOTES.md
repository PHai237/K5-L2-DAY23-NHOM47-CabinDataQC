# Kiểm chứng DMS

Ngày 09/12/2026 GMT+7. Từ report CAB-B01 thử trên nhánh `feat/hung-dms` tại HEAD `519e9ba`, chọn hai cờ DMS cơ bản, hai cờ TODO-3 và một cờ TODO-4 để đối chiếu CSV, overlay và video. Danh sách năm mục cùng vị trí, frame đã xem, quy tắc, quyết định, bằng chứng và việc cần làm nằm trong `team/handoffs/hung/issue_fragment.csv`.

Overlay ở `local/hung/`; video gốc ở `lo/CAB-B01/dms/video/`. Frame trích ở `local/hung/review_frames/` được Git bỏ qua. Hùng đã cung cấp họ tên Lê Trần Phi Hùng và MSSV 2A202603353. Hải đã nghiệm thu code DMS APPROVE; bản nhóm 82 cờ được chốt riêng.

## Kiểm video và xác nhận của Hùng

Hùng đã kiểm tra lại video và xác nhận cả năm quyết định trong `issue_fragment.csv`. HUNG-003/004 cùng một khoảng event ngáp lệch, nên năm cờ phản ánh bốn nguyên nhân. Đây là mẫu chọn theo mã cờ, không dùng để ước lượng precision toàn lô.

Đã đối chiếu cả năm cờ với `ket-qua/report_CAB-B01.csv` 82 cờ trên `lead/integration`: clip, vị trí và mã quy tắc đều có dòng tương ứng. Fragment dùng mã quyết định `loi_that` theo mẫu issue của nhóm. Tại lần kiểm này, năm dòng HUNG-001–005 trong `ket-qua/issue_list.csv` chính thức vẫn là `chua_ro` và ghi “CHƯA KIỂM VIDEO”; Hải cần đồng bộ chúng từ fragment sau khi nghiệm thu PR tài liệu. Thành viên không sửa deliverable chính thức.

| Mục | Kết luận đã xác nhận | Việc còn làm khi sửa nhãn |
| --- | --- | --- |
| HUNG-001 · cab_1002 | Event phone đảo mốc. | Chốt biên rồi đổi start/end. |
| HUNG-002 · cab_1005 | Event eyes_closed 6 frame là chớp ngắn. | Loại event quá ngắn. |
| HUNG-003/004 · cab_1001 | Khoảng event yawn lệch đoạn miệng mở; hai cờ cùng một nguyên nhân. | Chốt biên thực tế rồi sửa một event. |
| HUNG-005 · cab_1003 | `eye=open` có căn cứ; điểm mí trái bị dồn làm EAR tính ra thấp. | Rà và sửa điểm mốc mắt trái. |

Chưa chốt chính xác biên event mới và ID landmark cần sửa; các việc này thuộc bước chỉnh dữ liệu sau review. Kiểm chéo PR OMS của Hạ được ghi riêng tại `team/handoffs/hung/PR2_REVIEW.md`. Handoff này chỉ ghi evidence; không sửa dữ liệu gốc, code, test hoặc report 82 cờ của nhóm.
