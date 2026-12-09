# Triển khai DMS PHASE 03

Nhánh `feat/hung-dms`, gốc scaffold `2ca0f79`. Hai file nghiệp vụ là `src/qc_dms.py` và `tests/test_qc_dms.py`. Pipeline hiện tại gọi các hàm dưới đây qua `checker(L, emit)`; không cần đổi routing hay dependency của nhóm.

- `todo3_dms_su_kien_vs_frame` kiểm hai chiều, miền nhãn và giao khoảng cùng loại. Đếm theo số frame thật inclusive. Một sự kiện hợp lệ phải tự phủ ít nhất nửa đoạn liên tục; hai sự kiện ngắn không cộng dồn để che lỗi tách sự kiện. Frame thiếu làm ngắt đoạn. Với yawn/phone, chỉ kết luận không thể đạt 50% khi số frame có nhãn khác hợp lệ đã quá nửa khoảng.
- `todo4_dms_ear` lấy mẫu eye=open có đủ điểm Visible, tính trung vị riêng cho từng mắt trong clip và gộp theo frame thật. Hai mắt được kiểm riêng. Cùng khoảng vi phạm thì chỉ ghi một dòng, kèm tên cả hai mắt.
- `todo5_bai3_cau_truc` kiểm dòng thô theo group, duyệt cả frame có nhãn mà chưa có điểm. Dùng ID duy nhất Visible để tính tâm trái/phải. Gộp frame liên tiếp theo mã và ghi chi tiết frame đầu làm ví dụ.
- `tuychon_dms_mar_kich_ban` rà độ mở môi và so số sự kiện theo từng loại với kịch bản của clip. `tuychon_bai3_vi_tri` rà điểm ngoài hộp, dịch tâm skeleton và thứ tự dọc.

Dữ liệu đầu vào chỉ đọc. Các phép đo loại tọa độ thiếu/không hữu hạn và bỏ các ID trùng gây mơ hồ. Không có stub DMS còn lại. Ngưỡng MAR cần Lead/Coach xem lại trước khi dùng ngoài phạm vi rà soát lô bài tập. Kết quả kiểm tay và review của thành viên được theo dõi riêng trong REVIEW_NOTES.
