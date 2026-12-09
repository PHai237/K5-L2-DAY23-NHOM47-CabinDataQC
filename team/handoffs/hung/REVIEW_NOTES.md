# Kiểm chứng và phần chờ review

Ngày 09/12/2026 GMT+7. Codex đối chiếu report CAB-B01 thử từ nhánh `feat/hung-dms` với dòng sự kiện, phân bố nhãn và tọa độ landmark tại các cờ dưới đây. Dùng cờ đầu tiên của từng mã trong report để lấy hai ví dụ DMS cơ bản, hai ví dụ TODO-3 và một ví dụ TODO-4. Frame overlay là điểm giữa khoảng, làm tròn xuống. Đây là mẫu chọn trong cờ, không ước lượng precision toàn lô.

| Clip và frame overlay | Khoảng và mã | Bằng chứng CSV và bước kiểm tay |
| --- | --- | --- |
| cab_1002 f194 | 120–269, `end_nho_hon_start` | events dòng 4 có start=269, end=120. 150/150 frame trong khoảng đã sắp lại có gaze=phone. Thứ tự cột sai trên CSV. Kiểm hai biên trên video trước khi sửa. |
| cab_1005 f143 | 141–146, `su_kien_qua_ngan` | events dòng 8 gán eyes_closed 6 frame, dưới 16. Có 3 closed, 2 half, 1 open. Xem toàn đoạn để phân biệt chớp mắt với khoảng bị cắt. |
| cab_1001 f317 | 286–348, `su_kien_vs_frame` | events dòng 3 gán yawn, chỉ 3/63 frame là yawn, 60 frame closed. Kiểm nhãn và hai biên sự kiện. |
| cab_1001 f257 | 226–288, `frame_thieu_su_kien` | 63 frame liên tục mouth=yawn, phần giao lớn nhất với sự kiện cùng loại là 3 frame. Xem cùng cờ trước để kiểm khả năng lệch thời gian của một sự kiện trước khi thêm mới. |
| cab_1003 f162 | 154–171, `ear_vs_nhan` | 18 frame eye=open. Tại f162, EAR mắt trái ảnh 0,0346, trung vị mở 0,2099, ngưỡng 0,0945. Mắt phải 0,2212 so với trung vị 0,2183. So video và overlay để phân biệt landmark, chớp/nhắm mắt hoặc lóa. |

Ảnh overlay ở `local/hung/`; video gốc ở `lo/CAB-B01/dms/video/`. Hùng đã cung cấp họ tên Lê Trần Phi Hùng và MSSV 2A202603353. Hải đã nghiệm thu code DMS APPROVE; bản nhóm 82 cờ được chốt riêng. Không đưa code hoặc kết quả smoke 81 cờ từ nhánh follow-up vào PR evidence này.

## Xem video sơ bộ của Codex — chờ Hùng kiểm lại

Codex trích và xem frame gốc quanh từng cờ, đối chiếu overlay và CSV; các frame trích nằm trong `local/hung/review_frames/` (Git bỏ qua). Đây là **đánh giá của agent**, chưa phải xác nhận kiểm tay của Hùng. `issue_fragment.csv` lưu quyết định sơ bộ và việc cần làm; chưa cộng năm mục này vào số lỗi đã được Hùng xác nhận.

| Mục | Frame thực sự xem | Kết luận sơ bộ và căn cứ |
| --- | --- | --- |
| HUNG-001 | cab_1002 f115, 120, 194, 269, 275 | Lỗi dữ liệu mốc đảo: CSV ghi phone start=269, end=120; video thấy điện thoại tại ba frame trong khoảng và vắng ở hai frame ngoài khoảng. Cần Hùng kiểm biên trước khi đổi mốc. |
| HUNG-002 | cab_1005 f138, 140, 141, 143, 146, 148, 153 | Mắt mở trước/sau, khép ngắn tại f143; event eyes_closed 141–146 chỉ dài 6 frame inclusive, phù hợp chớp mắt hơn sự kiện nhắm mắt tối thiểu 16 frame. |
| HUNG-003 | cab_1001 f286, 288, 290, 300, 317, 340, 348 | Miệng còn mở ở đầu event 286–348 rồi khép trong phần lớn đoạn; CSV ghi chỉ 3/63 frame `yawn`. Ứng viên lỗi lệch khoảng event. |
| HUNG-004 | cab_1001 f220, 226, 240, 257, 270, 283, 286, 288 | Miệng mở rõ từ f226 đến f288 ở các frame đã xem; run CSV liên tục 63 frame `yawn`, nhưng event cùng loại chỉ phủ 3/63. Cùng nguyên nhân lệch mốc với HUNG-003, không đếm thành hai lỗi độc lập. |
| HUNG-005 | cab_1003 f154, 158, 160, 162, 166, 171, 175; overlay f162/f174 | Mắt có kính vẫn mở ở các frame đã xem, nên `eye=open` có căn cứ. Tại f162, điểm mí trái phía trên và dưới dồn vào y337,8–339,3 làm EAR trái 0,0346 dưới ngưỡng 0,0945; tại f174 điểm trải y328,4–341,8 và EAR 0,2425. Ứng viên lỗi điểm mốc mắt trái, không phải nhãn mắt. |

Hùng cần mở lại đúng các đoạn video, xác nhận hoặc sửa từng kết luận trong bảng và `issue_fragment.csv`. Nếu không nhìn rõ biên hoặc điểm, giữ `chưa đủ căn cứ` và nêu frame cụ thể. Không sửa dữ liệu gốc trong bước evidence này.
