# Kiểm chứng và phần chờ review

Ngày 09/12/2026 GMT+7. Codex đối chiếu report CAB-B01 thử từ nhánh `feat/hung-dms` với dòng sự kiện, phân bố nhãn và tọa độ landmark tại các cờ dưới đây. Dùng cờ đầu tiên của từng mã trong report để lấy hai ví dụ DMS cơ bản, hai ví dụ TODO-3 và một ví dụ TODO-4. Frame overlay là điểm giữa khoảng, làm tròn xuống. Đây là mẫu chọn trong cờ, không ước lượng precision toàn lô.

| Clip và frame overlay | Khoảng và mã | Bằng chứng CSV và bước kiểm tay |
| --- | --- | --- |
| cab_1002 f194 | 120–269, `end_nho_hon_start` | events dòng 4 có start=269, end=120. 150/150 frame trong khoảng đã sắp lại có gaze=phone. Thứ tự cột sai trên CSV. Kiểm hai biên trên video trước khi sửa. |
| cab_1005 f143 | 141–146, `su_kien_qua_ngan` | events dòng 8 gán eyes_closed 6 frame, dưới 16. Có 3 closed, 2 half, 1 open. Xem toàn đoạn để phân biệt chớp mắt với khoảng bị cắt. |
| cab_1001 f317 | 286–348, `su_kien_vs_frame` | events dòng 3 gán yawn, chỉ 3/63 frame là yawn, 60 frame closed. Kiểm nhãn và hai biên sự kiện. |
| cab_1001 f257 | 226–288, `frame_thieu_su_kien` | 63 frame liên tục mouth=yawn, phần giao lớn nhất với sự kiện cùng loại là 3 frame. Xem cùng cờ trước để kiểm khả năng lệch thời gian của một sự kiện trước khi thêm mới. |
| cab_1003 f162 | 154–171, `ear_vs_nhan` | 18 frame eye=open. Tại f162, EAR mắt trái ảnh 0,0346, trung vị mở 0,2099, ngưỡng 0,0945. Mắt phải 0,2212 so với trung vị 0,2183. So video và overlay để phân biệt landmark, chớp/nhắm mắt hoặc lóa. |

Ảnh được tạo để Hùng xem tại `local/hung/`. Video gốc nằm tại `lo/CAB-B01/dms/video/`. Chưa có kết luận xem video do Hùng xác nhận; `issue_fragment.csv` lưu năm mục tạm, chưa tính vào số cờ đã xác nhận. Hùng đã cung cấp họ tên Lê Trần Phi Hùng và MSSV 2A202603353 để tạo báo cáo cá nhân. Phần DMS đã được Hải nghiệm thu APPROVE; việc kiểm tay năm cờ vẫn chờ Hùng thực hiện và ghi lại kết quả thực tế.
