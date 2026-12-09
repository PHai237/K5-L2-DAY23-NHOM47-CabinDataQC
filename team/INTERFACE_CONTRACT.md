# Interface contract v1

## Dependency và API

kiem_cabin -> qc_hoso/qc_dms/qc_oms -> cabin_chuan; kiem_cabin -> qc_common. Domain không import orchestration hoặc domain người khác, không circular imports/FLAGS riêng. Helper DMS gop_frame/diem_dung_duoc nằm qc_dms và re-export tại kiem_cabin.

Checker giữ tên gốc với signature checker(L,emit), chỉ đọc L, trả None. Emit bảy đối số positional phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet, theo thứ tự ổn định; không truyền dict/đổi fields. Không tự ghi CSV/đọc đáp án. qc_common chứa COT_REPORT và tao_co, không chứa nghiệp vụ.

kiem_cabin.run_checks(L) trả list record với collector cục bộ mỗi lần. CLI vẫn lo --out path, default report.csv; parent output cần tồn tại như bản gốc. FLAGS/flag và wrapper kiem_cabin.<checker>(L) chỉ cho caller/test legacy, không dùng từ domain mới. Patch qc.FLAGS ở test cũ vẫn hợp lệ; CLI/run_checks không tích luỹ global.

Orchestration: dispatcher danh tính, dispatcher consent, DMS cơ bản, OMS cơ bản, TODO-2, TODO-3/4/5, TODO-6/7, optional MAR/kịch bản, OMS nâng cao, vị trí Bài 3. Hai dispatcher chiếm vị trí basic tương ứng. TODO-1 và identity advanced không gọi lần hai ở cuối. Tại scaffold TODO/optional vẫn pass và hai mode baseline; thứ tự/report baseline giữ nguyên.

## Thay checker hồ sơ trong file Dương sở hữu

- CONSENT_MODE="baseline": kiem_phieu chỉ gọi hoso_thieu_phieu_co_ban. Khi TODO-1/test xong đổi "todo1": chỉ gọi todo1_hoso_phieu.
- IDENTITY_MODE="baseline": kiem_danh_tinh chỉ gọi hoso_danh_tinh_co_ban. Khi advanced/test xong đổi "advanced": chỉ gọi tuychon_danh_tinh_nang_cao. Advanced phải bao phủ cả tên/GPS cơ bản và mở rộng, loại GPS không tọa độ; không chỉ thêm phần mở rộng rồi mất phần cơ bản.
- Không chạy bản cũ và thay thế cùng lúc; không fallback theo số cờ vì 0 cờ có thể đúng. Mode sai báo ValueError rõ, không âm thầm fallback.
- Không cần xoá API basic hoặc sửa main/common khi đổi mode. Routing test không chứng minh nghiệp vụ TODO đã đúng. Scaffold chưa bật mode mới.

## Schema L giữ nguyên nap_lo

| Key | Kiểu / nguồn | Chú ý |
| --- | --- | --- |
| manifest | list dict CSV manifest | file/person_id/scenario/camera/light/source/consent_id/ghi_chu là str |
| nguoi | dict person_id -> row nguoi_tham_gia | phu_kien/nhom_tuoi/nguon |
| phieu | dict consent_id -> row phieu_dong_y | person_id, sáu tick, nguoi_tick/trang_thai và phiên bản/ngày |
| chia_tap | dict file -> split | train/test từ CSV |
| kich_ban | dict scenario -> row kich_ban | su_kien_ky_vong là str cần parse |
| muc_tieu | JSON dict | muc_tieu_moi_o, hang phụ kiện, cot ánh sáng |
| frames | defaultdict(list) clip -> rows frames | sắp int(frame), nhãn/tọa độ vẫn str |
| events | defaultdict(list) clip -> rows events | row/event/start/end, 30fps, inclusive |
| diem | defaultdict(list) (clip,int(frame)) -> rows | raw group/skeleton/point_id và dòng trùng còn nguyên |
| coco | JSON dict | images/annotations/categories |
| ten_lop | dict int category_id -> name | person/child_seat/item/seatbelt |
| anh | defaultdict(list) int image_id -> anns | id/category_id int, bbox x,y,w,h |
| pose | defaultdict(dict) int person_ann_id -> {int point: row} | row image_id/x/y/occluded/outside/scope vẫn str; loader ghi đè point trùng theo hành vi gốc |
| vung_ghe | dict seat -> [x1,y1,x2,y2] | lấy JSON của chính lô |

Không thêm key bắt buộc/đổi kiểu/mutate L. Tránh [] trên defaultdict khi chỉ tra key thiếu vì sẽ thêm key, dùng get trong code mới. Helper diem_dung_duoc gốc loại Outside nhưng không tự loại Occluded; Hùng giải thích điểm dùng được từng phép đo. Giữ raw rows khi kiểm ID trùng. Visible cần tọa độ và occluded=0/outside=0; không bịa tọa độ/nhãn khi missing. runs() trả index, cần ánh xạ về frame thật nếu không liên tục.

## Record, QC và matching

CSV bảy cột: phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet. phan=hoso/dms/oms; muc=cao/tb/thap. tao_co ép doi_tuong thành str đúng bản gốc; vi_tri truyền str. Dùng mã chính thức docs/ma-quy-tac.md, bai/chi_tiet đủ căn cứ.

Hồ sơ: file/mã phiếu/person_id, tên cột; ma_tran + phu_kien|light. DMS: clip, frame hoặc a-b inclusive, trống chỉ cho cờ cấp clip thật. OMS: image_id, ann=<id> hoặc ann=<id>;<id>; không đặt bbox thay ann. Tọa độ evidence nằm cột bằng chứng issue.

Grader khớp phần, loại qua QUY_TAC, đối tượng và vị trí. DMS nới 3 frame khi đoạn giao nhau, trống không ghép đoạn. OMS cần >=1 annotation chung. Hồ sơ khớp đối tượng trong danh sách đáp án và cột, ma trận đúng ô. Matching tối đa một-một, cờ trùng không tăng precision denominator. Sai mã không được điểm dù đúng ảnh/clip. Bắt buộc/nâng cao báo riêng; không đổi mã để che FP. muc/bai/chi_tiet được so khi đối chiếu report tái tạo.

Đổi interface: gửi Hải vấn đề, caller ảnh hưởng, phương án và test tương thích. Thành viên tiếp tục phần độc lập, không tự sửa contract/requirements.
