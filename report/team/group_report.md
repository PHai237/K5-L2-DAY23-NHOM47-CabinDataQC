# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: **Phạm Hải — 2A202604047**, Team Lead NHOM47/L2. Ngày lập: **09/12/2026**; cập nhật evidence: **10/12/2026**. Guideline: Day21-DMS, Day22-OMS và quy định Day23 trong repo. Tổng hợp có hỗ trợ Codex; kết luận kiểm tay giữ đúng nguồn người học.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
| --- | --- | ---: | ---: |
| Hồ sơ: manifest, phiếu, chia tập, ma trận | 354 dòng manifest và các bảng liên quan | 29 | 26 |
| DMS: frame, sự kiện, Bài 3 | 8 clip, 2.880 dòng frame | 31 | 19 |
| OMS: Bài 1, 2, 4 | 40 ảnh, 264 annotation COCO | 22 | 11 |
| Tổng | | 82 | 56 |

Toàn report: 56 cao, 20 trung bình, 6 thấp. Bắt buộc và nâng cao được grader luyện báo riêng; số cờ không phải số lỗi thật.

Report `ket-qua/report_CAB-B01.csv` sinh từ commit `b6338865c797ffe0c18bc5b80cf63176b77160fa`; SHA-256 `91877c8c239f6414633b0c9a0f042225aeee436bb0dcca84cd4220ecb574541c`.

```powershell
.venv/Scripts/python.exe -X utf8 src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

Lượt chạy sau merge: 125/125 unittest PASS, checker hai lô và grader CAB-L01 exit 0. CAB-L01 có 52 cờ: 31 TP, 11 FP và 10 trùng. Bắt buộc TP26, FP4: precision26/30=86,67%, recall26/26=100%; nâng cao TP5, FP7: precision5/12=41,67%, recall5/5=100%. Điểm luyện bắt buộc40/40 không phải điểm Coach chấm CAB-B01. Không có ground truth công khai cho CAB-B01 nên không tuyên bố precision/recall lô này. 93/93 file dữ liệu giữ nguyên hash.

## 2. Người xem gì

| Người kiểm / nguồn | Đã có kết luận | Đối chiếu với report chốt |
| --- | --- | --- |
| Dương — handoff PR #4 | 18 issue hồ sơ đã kiểm bảng ngày 09/12/2026, đều lỗi thật | 29 cờ theo file; 3 nhóm consent DUONG-004/005/006 tương ứng5+5+4 cờ, không đếm thành14 nguyên nhân |
| Hạ — handoff PR #2 | Đã mở ảnh cho 11 cờ cao và 5 cờ thấp; 13 lỗi thật,3 hợp lệ | 16 cờ khớp đối tượng/vị trí/rule; toàn bộ 22 dòng OMS giống report branch f8738e7 ở cả 7 cột, giữ nguyên quyết định đã ghi |
| Hùng — handoff PR #7 | Đã kiểm video và xác nhận 5 cờ lỗi thật ngày 09/12/2026 | HUNG-001..005 khớp clip/vị trí/mã của report 82 cờ; HUNG-003/004 cùng nguyên nhân, tổng 4 nguyên nhân |

Issue list có **50 cờ có quyết định từ người học, 0 mục DMS còn chờ xác nhận**: 47 cờ lỗi thật và 3 hợp lệ. Tỷ lệ 47/50=94% chỉ mô tả mẫu đã chọn, không đại diện precision toàn lô. Có các file cùng nguyên nhân consent; HUNG-003/004 cùng nguyên nhân lệch mốc event nên 5 cờ DMS phản ánh 4 nguyên nhân, không tính hai cờ này là hai lỗi độc lập. Tổng cộng 34 issue/nhóm nguồn Dương+Hạ trước khi tách theo file; không suy ra số nguyên nhân độc lập từ số dòng. DUONG-019 là đối chứng ngoài report, không tính vào 50 cờ.

11/11 OMS cao đều có quyết định của Hạ và đã khớp máy với report chốt; không gán thêm lần xem/ngày xem mới cho Hạ. Ngày xem cụ thể chưa ghi trong handoff Hạ; giữ trống ở metadata local, không điền giả. Tool readiness nội bộ đòi thêm timestamp nên vẫn NOT READY; timestamp này không phải cột bắt buộc của mẫu issue chính thức. Mẫu DMS đã được Hùng xác nhận qua PR #7; không thêm timestamp xem mới của Lead.

Cách chọn: toàn bộ OMS cao,5 ứng viên ghế trẻ em trống, nhóm hồ sơ được cờ và 5 cờ DMS đã được Hùng kiểm video. Hồ sơ kiểm bằng bảng, không tính là mở ảnh/video. Xuất overlay thành công không thay việc người học xem. Chưa có mẫu ngoài cờ được xác nhận; số lỗi lọt và precision kiểm tay đại diện chưa đo.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- **Consent/danh tính:** DUONG-001/002 thiếu phiếu; DUONG-003 sai người; DUONG-004/005/006 là phiếu rút, thiếu tick hoặc người tick không hợp lệ. DUONG-014..018 cần xử lý danh tính ở nguồn phát hành, không sao chép tọa độ/biển số vào báo cáo. Giữ nguyên dữ liệu bài lab.
- **Split/coverage:** DUONG-007..009 là synthetic trong test; DUONG-010 rò rỉ người giữa tập; DUONG-011..013 thiếu ô coverage dữ liệu thật. Synthetic không thay dữ liệu thật và không cần consent như clip real.
- **OMS nguyên nhân gốc:** HA-004 thiếu diagonal thật theo Hạ; HA-010 sai belt nên không vẽ mask đoán; HA-011 và HA-001 gán sai seat. HA-012/013/015 là ghế trẻ em trống hợp lệ; HA-014/016 thiếu nhãn trẻ theo người học. Cờ thứ cấp không phải lỗi mới độc lập;6 cờ tb chưa có quyết định riêng.
- **DMS:** Hùng xác nhận HUNG-003/004 là hai cờ cùng một nguyên nhân lệch thời gian event, cần sửa một event thay vì thêm lỗi độc lập. EAR/MAR/dịch điểm cần phân biệt nhãn sai, landmark sai, lóa hoặc chuyển động thật. MAR0,60 hiệu chỉnh theo luyện, có đối chứng nhưng chưa là chuẩn ngoài lab. Hùng đã xác nhận 5 mẫu DMS; biên event mới và ID landmark cần sửa chưa chốt.
- **Giới hạn OMS Lead chấp nhận cho Day23:** A coi trạng thái occluded/outside chưa rõ là Visible; B làm tròn tọa độ âm nhỏ vào pixel0; C polygon suy biến có thể thành pixel mask. Đây là lỗi ở các đầu vào bất thường; dữ liệu hai lô có 544+1.632 dòng pose chỉ dùng0/1, không tọa độ âm, 52+152 polygon dây không suy biến. Không có ảnh hưởng quan sát được trên hai lô; không sửa code/test hoặc định nghĩa Visible để che giới hạn. Không dùng checker như validator production cho dữ liệu ngoài phạm vi này.
- **Lap-only:** hai vai không Visible, belt=fastened và chỉ mask lap hợp lệ 100 px vẫn có thieu_mat_na, không có belt_khong_can_cu. Thấy một phần dây không chứng minh fastened đúng; ca vẫn nằm trong queue TODO-6. Không thêm quy tắc/cờ trùng, không dùng lap thay diagonal. L/R tie và mixed scope giữ diễn giải đã công bố.
- Checker không thay việc xem độ khít box/mask hoặc phát hiện mọi nhãn thiếu. Regex danh tính và hình học còn giới hạn; không hardcode ID/đáp án để giảm FP.

## 4. Quyết định lô: Release / Hold / Rework

**Quyết định: HOLD — Phạm Hải đã xác nhận trong phiên ngày 09/12/2026.**

Lý do: có các issue consent/danh tính, split/coverage và nhãn cần xử lý; các lỗi DMS đã xác nhận còn cần rework ở nguồn. Hold là kết quả QC của lô, không có nghĩa phải sửa dữ liệu lab mới được nộp bài. Chưa phát hành lô cho khách hoặc tự đổi nhãn theo cờ.

Trước khi gửi khách: xử lý hồ sơ theo DUONG-001..018 ở nguồn phát hành; xử lý bốn nguyên nhân DMS theo HUNG-001..005 đã được Hùng xác nhận, chốt biên event và điểm mốc cần sửa; xử lý các lỗi OMS đã được Hạ xác nhận theo đúng nguyên nhân, giữ các ghế trống hợp lệ; sau rework chạy lại checker và đối chiếu evidence. Hải chỉ xem xét Release khi các yêu cầu này có bằng chứng hoàn tất.

Cập nhật 10/12/2026: giữ 82 cờ, Hold và giới hạn A/B/C; 50 cờ đã có quyết định, 0 mục DMS chờ xác nhận. Đã có báo cáo cá nhân Hùng và evidence từ PR #7; không tích hợp code followup PR #6. Theo xác nhận mới của Coach, Ô 5 nộp bằng CSV trong repo, giữ nguyên điểm thành viên. Đủ 4/4 báo cáo cá nhân và 4/4 CSV Ô 5 đã xác nhận; Hải đã APPROVE Ô 5 Hùng tại a8c695eae3a9fb7c3ae0e55d26e8b33700317036 và cho phép chốt main. Hồ sơ repo đủ; từng thành viên tự nộp URL LMS.
