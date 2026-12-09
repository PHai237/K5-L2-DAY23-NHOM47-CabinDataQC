# Quy tắc QC DMS

Căn cứ là Day 21, Bài 3 FL50 và đặc tả Day 23 trong task/scaffold, theo hằng số tại `src/cabin_chuan.py`. Mọi dòng có `phan=dms`, đối tượng là clip, vị trí là frame thật hoặc khoảng inclusive.

| Mã | Mức | Căn cứ, đối chứng hoặc giới hạn |
| --- | --- | --- |
| `su_kien_vs_frame` | cao | Nhắm mắt không có `open`. Ngáp/điện thoại phải khớp ≥50%. Đúng 50% hợp lệ. Nếu frame thiếu hoặc nhãn lỗi khiến kết luận chưa chắc, chỉ cờ khi số nhãn khác hợp lệ đã quá nửa. |
| `frame_thieu_su_kien` | cao | Dãy closed/yawn/phone liên tiếp tối thiểu 16/30/30. Tính phần giao của một sự kiện cùng loại. Đúng nửa được chấp nhận. |
| `gia_tri_khong_hop_le` | cao | Miền `GIA_TRI` theo bốn nhóm, một cờ/frame kèm trường sai. |
| `chong_lan` | cao | Khoảng giao inclusive của sự kiện cùng loại, gồm giao đúng một frame. Sự kiện khác loại được phép giao. Khoảng đảo được checker cơ bản báo riêng. |
| `ear_vs_nhan` | tb | EAR dưới 45% trung vị riêng mắt/clip ít nhất 5 frame eye=open. Điểm che, thiếu hoặc không xác định ngắt đoạn. Mắt mở có EAR thấp ổn định vẫn hợp lệ. Đối chiếu video để phân biệt nhãn với lỗi điểm/lóa. |
| `trung_point_id` | cao | Đếm ID trong cùng group trước khi quy về dict. ID giống nhau ở hai group là đối chứng. |
| `thieu_skeleton` | cao | Không có dòng thuộc skeleton theo schema FL50. Điểm đánh Outside vẫn là một dòng. Cả frame rỗng cũng được xét. |
| `occ_va_out` | cao | Hai cờ đều là 1 trên một dòng. |
| `dao_trai_phai` | cao | So trung bình x mắt và lông mày theo ảnh, dùng tối thiểu số điểm Visible theo guideline. |
| `mar_vs_nhan` | tb | Từ 10 frame liên tiếp, MAR ≥0,60 và nhãn closed/talk. Điểm che hoặc thiếu không dùng. Nói chuyện có thể mở miệng lớn, cần đối chiếu video. |
| `lech_kich_ban` | tb | Đếm theo loại từ manifest và kịch bản, vị trí để trống. `-` nghĩa là kỳ vọng không sự kiện. Bỏ qua cấu hình thiếu hoặc sai cú pháp. Khác kịch bản có thể do diễn xuất thực tế. |
| `diem_ngoai_hop` | tb | Điểm có tọa độ (kể cả Occluded) và Outside=0 nằm ngoài hộp hợp lệ. Điểm trên biên được chấp nhận. |
| `nhay_diem` | tb | Hai frame liên tiếp, cùng group, đủ ID Visible chung theo ngưỡng skeleton. Tâm dịch >10% bề rộng hộp mặt frame trước. Chuyển động thật hoặc hộp sai đều cần xem lại. |
| `thu_tu_doc` | thap | Tâm hai mắt phải cao hơn mũi, mũi cao hơn miệng theo trục y trên ảnh. Ngửa mặt ở góc camera táp-lô là đối chứng hợp lệ có thể bị cờ. |

**Hiệu chỉnh MAR.** Tính MAR trên các frame CAB-L01 có bốn điểm môi Visible, phân nhóm bằng nhãn frame gốc. Có 116 mẫu `yawn` (min 0,612, max 1,131) và 964 mẫu `closed` (min 0,000, max 0,696). Ngưỡng thử 0,60 nằm ngay dưới mức thấp nhất quan sát được ở nhãn yawn, chấp nhận phần chồng lấn để đưa vào hàng kiểm tay. Mẫu không có nhãn `talk` dùng được cho phép đo, nên đối chứng talk hiện là fixture tổng hợp. Đây là hiệu chỉnh theo lô luyện và nhãn có thể sai. Đề nghị Hải/Coach xác nhận hoặc hiệu chỉnh bằng ca nói và ngáp đã kiểm tay trước khi coi là tiêu chí chuẩn.
