# Kiểm chéo PR #2 của Hạ

Ngày 09/12/2026. Reviewer Hùng với hỗ trợ của Codex. PR `feat/ha-oms` vào `lead/integration`, HEAD `f8738e7a312ebbe619faf4f9323c940e5c84b9b4`. Bảy file thay đổi được lấy theo đúng HEAD, đối chiếu Git blob SHA và chạy trong bản sao tách biệt ở `local/pr2-f8738e7/`. Nhánh `feat/hung-dms` không bị đổi.

## Kiểm thử

- Unit test OMS 18/18 đạt, suite 33/33 đạt.
- CAB-L01 checker/grader exit 0, 42 cờ tổng, 15 TP, 27 FP, 0 trùng. Riêng OMS bắt buộc recall 7/7, precision 7/9. OMS nâng cao recall 3/3, precision 3/6.
- CAB-B01 smoke exit 0, 83 cờ tổng, 22 cờ OMS gồm 11 cao, 6 tb, 5 thấp. Chưa có ground truth và chưa xác nhận ảnh.
- Đối chứng bổ sung chạy độc lập bằng fixture giả danh hóa. Adult và child cùng ghế, person và child_seat cùng ghế, child can_review=true, pose thiếu tọa độ, khoanh tay và mask nhiều polygon hợp lệ đều không gây cờ sai trong các ca thử.

## Cần sửa trước merge

1. `src/qc_oms.py:36-42,126-130` — `_is_visible` coi `occluded=''` hoặc `outside='?'` là Visible. Cổ tay với các giá trị này trong polygon vẫn phát `mat_na_phu_tay` mức cao. Cổ tay x=-0.4 nằm ngoài ảnh nhưng được làm tròn thành pixel 0 cũng phát cờ. Cần yêu cầu hai cờ trạng thái bằng 0 và kiểm tọa độ gốc nằm trong ảnh trước khi raster lookup.
2. `src/qc_oms.py:99-123,340-375` — segmentation có ba đỉnh nhưng nằm hoàn toàn ngoài ảnh cho area=0. TODO-6 báo `thieu_mat_na`, trong khi OMS nâng cao xem mask này là bằng chứng và bỏ `belt_khong_can_cu`. Polygon ba đỉnh trùng nhau lại thành một pixel nên dập `thieu_mat_na`. Cần định nghĩa mask hợp lệ theo diện tích polygon/raster thực, áp dụng nhất quán hai checker.

## Cần Hải chốt diễn giải

- `pose_dao_lr` chỉ báo khi x trái lớn hơn x phải. Hai x bằng nhau không phát cờ. Đây là ca chưa đủ bằng chứng đảo rõ. Nếu quy tắc cần báo quan hệ `<` bị vi phạm, bổ sung tiêu chí và test biên.
- `pose_thieu_scope` dùng `any()`. Một dòng `UNCERTAIN_SCOPE` trong năm điểm Visible sẽ dập cờ dù bốn dòng khác rỗng. Nếu scope phải đồng nhất cấp skeleton, cần bắt dữ liệu mâu thuẫn. CAB-L01 không có scope khác rỗng, CAB-B01 có một skeleton toàn bộ UNCERTAIN_SCOPE, chưa có ca trộn.
- `belt_khong_can_cu` thêm điều kiện không có mask là đối chứng hợp lý khi vai che nhưng dây vẫn nhìn thấy. Cần xác định chỉ có mask `lap` đã đủ căn cứ cho `belt=fastened` chưa. TODO-6 vẫn cần mask `diagonal`.

Ghế trẻ em trống là ứng viên mức thấp, cần Hạ mở ảnh trên report tích hợp cuối. Review `REQUEST_CHANGES` qua GitHub connector bị từ chối HTTP 403 `Resource not accessible by integration`; chưa đăng review lên PR và chưa merge.
