# Checklist nghiệm thu PR và rubric — PHASE 03-LEAD

Đây là checklist chưa tick, không phải bằng chứng đã review/đã kiểm tay. Mỗi lần review phải gắn base/head SHA và report/evidence hash; chỉ đánh dấu việc thực sự hoàn thành.

## Trước thực thi code PR

- [ ] Fork base/head đúng PHai237, base lead/integration, head feat/duong-hoso hoặc feat/hung-dms hoặc feat/ha-oms; xác nhận login người phụ trách và ancestry scaffold.
- [ ] Audit ownership diff cuối/lịch sử đạt; không sửa dữ liệu, grader, guideline, interface/common/shared hoặc test người khác; personal report chỉ chính chủ đã xác nhận MSSV/họ tên.
- [ ] git diff --check đạt; không artifact, Ô5, API key, file symlink/binary lạ; kiểm thủ công secrets ngoài pattern.
- [ ] Đủ IMPLEMENTATION/TEST_RESULTS/QC_RULES/AI_RULES/REVIEW_NOTES; đọc nội dung thật, không chỉ có tên file hoặc placeholder.
- [ ] Test module riêng có positive, negative, boundary, FP regression, missing/insufficient evidence, mã/vị trí/mức đúng. Không xoá/giảm test/đổi expected để che lỗi; không dùng đáp án trong logic checker.
- [ ] Review consent/identity routing chỉ một bản; domain không import ngược, không global FLAGS/mutate L; không tự thêm dependency/interface.

## Regression và kiểm chéo

- [ ] Suite gốc/shared/member pass có số lượng test thật; zero tests không đạt.
- [ ] Regression nhiều lần/CLI tái lập, collector riêng, L và FLAGS không đổi, đủ bảy cột/mã/domain/severity/vị trí đúng; không ép kết quả 30 cờ sau triển khai.
- [ ] Chạy grader luyện, giữ TP/FP/trùng/tổng lỗi và scope bắt buộc/nâng cao; target toàn hệ thống recall>=80%, precision>=70%, không ép module riêng đạt target này.
- [ ] Kiểm chéo Hải→Dương→Hùng→Hạ→Hải có ca/lệnh/evidence cụ thể; Hải final review. Không ghi xác nhận thay người học/reviewer.
- [ ] Base/head thay đổi thì audit/regression lại, không dùng kết quả SHA cũ để duyệt SHA mới.

## 40 điểm script bắt buộc

- [ ] TODO-1…7 theo guideline, thử boundary và hợp lệ; điểm cộng không che FP/bỏ lọt bắt buộc. Coach tái tạo CAB-B01 từ commit nhận trên dữ liệu chuẩn.
- [ ] Coach dùng recall>=85% cho 25đ, >=70% cho 18đ, >=50% cho 10đ; precision>=75% cho 15đ, >=60% cho 10đ, >=40% cho 5đ, số trước làm tròn. Nhóm không tuyên bố GT precision/recall CAB-B01.

## 25 điểm issue list

- [ ] Report cuối đúng commit và source/input hash; thống kê domain/rule/mức khớp report tái tạo.
- [ ] >=20 cờ thực sự xác nhận, toàn bộ OMS cao report cuối và mẫu DMS/hồ sơ; nếu OMS cao>20 vẫn xem hết và thêm mẫu phần khác.
- [ ] DMS/OMS có ảnh hoặc tọa độ; hồ sơ có bảng/khóa/cột; guideline/phiên bản/điều khoản, lỗi thật/hợp lệ/chưa rõ, người xử lý/việc làm. Mẫu ví dụ không tính evidence.
- [ ] Sidecar/fragment khớp report cuối, không stale hash, ảnh sửa phải đối chiếu lại; người thật xác nhận reviewed_by/at, không chỉ điền cho qua tool.
- [ ] Hạ đối chiếu lại mọi OMS cao khi report tích hợp đổi. Mẫu ngoài cờ và ca chưa rõ ghi riêng; cờ chưa phải lỗi thật.

## 20 điểm Ô4 và quyết định lô

- [ ] Máy quét gì/số mục/cờ/cao khớp report; mô tả cách chọn mẫu kiểm tay, mẫu trong/ngoài cờ, lỗi lọt và hạn chế có mẫu số.
- [ ] Precision ước lượng từ mẫu nếu có nêu mẫu số/cách chọn, không gọi là precision toàn CAB-B01.
- [ ] Release/Hold/Rework dựa issue đã kiểm, việc cần xong trước gửi khách rõ; không dùng scaffold baseline để quyết định lô.

## 10 điểm quy tắc nhờ AI

- [ ] Prompt có input/guideline/output/ràng buộc, không để AI đoán; 5 sai và 5 đúng chạy thật, số cờ/code đã sửa/giới hạn lưu được.
- [ ] Không dán ảnh mặt/video hay dữ liệu cá nhân ngoài lab vào AI; scaffold prompt phân việc không thay deliverable AI rule được test.

## 5 điểm Ô5, báo cáo cá nhân và +10 nâng cao

- [ ] Từng người tự viết báo cáo có đóng góp/evidence thật; họ tên/MSSV do chính họ xác nhận. Ô5 tự chấm local, gửi riêng LMS, không commit hoặc tự điền thay.
- [ ] Bốn nhóm nâng cao: danh tính; MAR/kịch bản; OMS; vị trí Bài3. Mỗi nhóm <=2,5đ: <=1,5 rule đúng/evidence + <=1 đối chứng/giới hạn; MAR chưa có ngưỡng số chuẩn cần căn cứ rõ.
- [ ] TEAM, report/script/tái tạo, issue/evidence, prompt AI, Ô4/cá nhân đủ theo SUBMISSION; Coach xác nhận hạn/mục riêng tư Ô5. Push/repo hoàn chỉnh không tự là nộp LMS.

Chưa merge PR, publish main, tạo report CAB-B01 chính thức hoặc bật CI trong phiên readiness. Sau khi Hải review công cụ/diff mới quyết định commit/push readiness, CI và quyền merge ở phiên được giao tiếp theo.
