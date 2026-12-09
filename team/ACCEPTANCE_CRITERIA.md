# Acceptance criteria chung và rubric

## Điều kiện sẵn sàng review

- Đúng branch/allowlist, giữ public names, (L,emit), L/schema/mã QC/CSV. Không import ngược, FLAGS domain hoặc đáp án trong checker.
- Đủ TODO được giao theo guideline/docstring/task; optional có đối chứng/giới hạn. Không gọi stub là đã hoàn thành.
- Test unittest độc lập: positive, negative, boundary, FP regression, missing/insufficient evidence và đúng mã/vị trí/mức. Fixture nhỏ trong tests, không sửa dataset. Zero test không tính PASS.
- Toàn bộ test gốc/shared pass; không đổi expected hoặc giảm test để che lỗi. Mock routing không thay domain test.
- Chạy checker/grader luyện, ghi TP/FP/trùng/tổng lỗi/mẫu số và metrics thật trước/sau. Không ép một module đạt target toàn hệ thống, không đổi mã để che FP.
- Đủ năm handoff. Quy tắc nhờ AI có input/guideline/output/ràng buộc, kết quả thật 5 sai/5 đúng, code đã sửa. Không dùng AI thì ghi rõ, nhóm vẫn cần deliverable rubric nhờ AI do Hải tổng hợp.
- Evidence phân biệt lỗi thật/hợp lệ/chưa rõ, ai thực sự kiểm, khi nào và report/commit. AI hỗ trợ không tự biến thành kiểm tay/đóng góp người học. Không bịa người xác nhận.
- Báo phần chưa làm/blocker và đề xuất Lead nếu cần interface/dependency mới. PR trong fork vào lead/integration, chưa tự merge.

## Ngưỡng toàn hệ thống do Hải kiểm

| Tiêu chí | Điểm | Điều kiện / evidence |
| --- | ---: | --- |
| Script bắt buộc | 40 | Luyện recall>=80%, precision>=70%; Coach CAB-B01: recall>=85% 25đ / >=70% 18đ / >=50% 10đ; precision>=75% 15đ / >=60% 10đ / >=40% 5đ; dùng tỷ lệ chưa làm tròn |
| Issue list | 25 | >=20 cờ xác nhận gồm mọi OMS cao report tái tạo cuối và mẫu phần khác; vị trí/evidence/điều khoản/quyết định/người/việc |
| Ô4 | 20 | Số liệu đúng report, mẫu trong/ngoài cờ, phần có thể lọt, Release/Hold/Rework dẫn issue |
| Quy tắc nhờ AI | 10 | Prompt bốn phần, guideline, 5 sai/5 đúng và kết quả/sửa code thật |
| Ô5 | 5 | Từng người tự điền local/tu_cham_<MSSV>.csv và gửi LMS riêng, không commit |
| Nâng cao | +10 | 4 nhóm × <=2,5; <=1,5 quy tắc đúng/evidence, <=1 đối chứng/giới hạn |

Không tuyên bố GT precision/recall CAB-B01. Precision ước lượng trên mẫu kiểm thật phải nêu mẫu số/cách lấy mẫu và không coi là toàn lô. Hai box cùng ghế có thể hợp lệ, child can_review=true hợp lệ, dây chỉ tô pixel nhìn thấy. Cờ không là lệnh sửa nhãn hàng loạt.

Hồ sơ cuối: TEAM đủ thông tin được xác nhận, src/module, report CAB-B01 tái tạo từ đúng commit, issue/evidence, prompt_ai, Ô4 và báo cáo cá nhân. Từng người nộp URL fork public và Ô5 riêng theo SUBMISSION. Coach xác nhận hạn/mục LMS riêng tư, không coi push GitHub là nộp LMS.
