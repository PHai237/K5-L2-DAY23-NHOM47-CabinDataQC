# Quy tắc nhờ AI — NHOM47, PHASE 04-F

Bản tổng hợp từ handoff thành viên cho Day23; code tích hợp tại `b6338865c797ffe0c18bc5b80cf63176b77160fa`. Không đưa ảnh/video vào AI. Phiên Lead chạy lại fixture thật bằng Python 3.12.1 trong venv; không dùng đáp án CAB-B01.

## Quy tắc nộp chính: đối chiếu sự kiện DMS với nhãn frame

Nguồn prompt: `team/prompts/HUNG_CODEX.md`, `team/handoffs/hung/AI_RULES.md`; code `src/qc_dms.py::todo3_dms_su_kien_vs_frame`.

1. **Dữ liệu vào:** events.csv có clip, event, start/end inclusive; frames.csv có clip, frame, eye/mouth/gaze; 30 fps. Dữ liệu fixture tổng hợp, không ảnh/video.
2. **Quy tắc theo guideline:** eyes_closed có bất kỳ open nào thì cờ; yawn/phone phải khớp ít nhất 50%. Nhãn thiếu/lỗi không được coi là đối nghịch hợp lệ. Khoảng đảo được basic báo, không suy diễn nhãn trong khoảng đảo ở checker này.
3. **Kết quả ra:** callback emit đủ 7 cột phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet; mã su_kien_vs_frame mức cao, đúng clip/khoảng inclusive. CLI chung mới ghi CSV.
4. **Ràng buộc:** chỉ đọc L; không FLAGS riêng, không đọc đáp án, không import domain khác; giữ interface và dependency đã có. Không tự xem dữ liệu thay người học.

| Bộ | Event và nhãn theo thứ tự | Cờ mismatch thực tế |
| --- | --- | ---: |
| Sai 1 | eyes_closed: closed, open | 1 |
| Sai 2 | yawn: yawn, closed, closed | 1 |
| Sai 3 | phone: phone, road, mirror | 1 |
| Sai 4 | yawn: closed, talk | 1 |
| Sai 5 | phone: side, cluster | 1 |
| Đúng 1 | eyes_closed: closed, half | 0 |
| Đúng 2 | yawn: closed, yawn | 0 |
| Đúng 3 | phone: road, phone | 0 |
| Đúng 4 | yawn: yawn, yawn, talk | 0 |
| Đúng 5 | phone: phone, phone | 0 |

Kết quả tái lập: bộ sai 5/5 cờ, bộ đúng 0/5 cờ mismatch; test `test_ai_event_label_rule_five_invalid_and_five_valid` PASS và 18 probe Lead PASS. Quy tắc thời lượng basic có thể cờ đoạn ngắn độc lập; bảng trên chỉ đo mismatch. Thay đổi code thực tế và lý do nằm trong IMPLEMENTATION/TEST_RESULTS Hùng: xử lý nhãn thiếu/lỗi thận trọng, không cộng hai event để che lỗi tách, dung sai nhỏ cho boundary EAR; không hạ expected để che lỗi. Hàm triển khai gồm validation và dài hơn ví dụ dưới 15 dòng trong mẫu; không tuyên bố đã đạt ràng buộc độ dài của ví dụ.

## Đối chiếu thêm từ hồ sơ và OMS

| Nguồn | Prompt / thử | Tái lập phiên Lead | Giới hạn |
| --- | --- | --- | --- |
| Dương, handoff AI_RULES.md | TODO-1 consent real: thiếu phiếu, mã không có, sai người, rút, thiếu tick/người tick sai; 5 đối chứng gồm phiếu đúng, synthetic và whitespace | 5 sai →5 cờ; 5 đúng →0; fixture không mutate | Phiên bản phiếu không nằm trong TODO; không tự thêm |
| Dương, handoff AI_RULES.md | Danh tính: tên cơ bản/mở rộng, GPS có/không chữ GPS, biển số; đối chứng GPS tắt/ngày/mã/synthetic | 5 sai →5 cờ; 5 đúng →0 | Regex có thể lọt hoặc cờ mã kỹ thuật giống tên; không hardcode |
| Hạ, PR #2 handoff AI_RULES.md | TODO-6 polygon: 5 sai thiếu diagonal/phủ tay/trùng và 5 đúng đa polygon/occluded/not_fastened/đúng30% | 2 test AiRuleFiveFaultyFiveValidTest PASS: 5 cờ và 0 cờ | PR #2 đã merge. Mô tả Visible !=1 chỉ đúng khi input trạng thái thuộc0/1; unknown/âm/polygon suy biến là giới hạn Lead đã chấp nhận cho hai lô. Không lấy5/5 làm bằng chứng đúng trên mọi đầu vào |

```powershell
.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -p test_qc_dms.py -v
.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -p test_qc_oms.py -v
```

Log phiên Lead: `local/lead/final-candidate/ai_hoso_results.json`, `ai_dms.log`, `ai_oms.log`. Script tái lập giữ local; các test thành viên đã nằm trên commit/PR tương ứng và full suite đã chạy. Tài liệu input/rule/output/ràng buộc chi tiết, code đã sửa và giới hạn nằm trong AI_RULES/QC_RULES của từng người; không viết lại đóng góp hay xác nhận kiểm tay cho họ.
