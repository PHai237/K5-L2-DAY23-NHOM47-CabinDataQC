# Quy tắc sự kiện ↔ frame nhờ Codex

Prompt dùng trong phiên là `team/prompts/HUNG_CODEX.md`. Phần sau trích phạm vi quy tắc đã kiểm bằng fixture tổng hợp.

- **Đầu vào** — khoảng start/end inclusive, tên sự kiện và nhãn frame `eye`, `mouth` hoặc `gaze`.
- **Guideline** — TODO-3 Day 23 theo Day 21. Một frame open đủ để cờ eyes_closed. Ngáp và phone phải khớp ≥50%.
- **Đầu ra** — Cờ DMS `su_kien_vs_frame` mức cao theo clip và khoảng sự kiện.
- **Ràng buộc** — Dùng miền nhãn chung. Bỏ qua khoảng đảo ở quy tắc này. Nhãn thiếu hoặc lỗi không được tính là nhãn hợp lệ đối nghịch. Fixture không có ảnh, tọa độ cá nhân hay đáp án.

Code được viết tại `todo3_dms_su_kien_vs_frame`. `test_ai_event_label_rule_five_invalid_and_five_valid` chạy các ca sau tại frame bắt đầu 100. Quan sát trực tiếp qua kiểm tra đầu ra của unittest.

| Sự kiện | Nhãn theo thứ tự | Kỳ vọng | Kết quả |
| --- | --- | --- | --- |
| eyes_closed | closed, open | Cờ 100-101 | Đạt |
| yawn | yawn, closed, closed | Cờ 100-102 | Đạt |
| phone | phone, road, mirror | Cờ 100-102 | Đạt |
| yawn | closed, talk | Cờ 100-101 | Đạt |
| phone | side, cluster | Cờ 100-101 | Đạt |
| eyes_closed | closed, half | Không cờ mismatch | Đạt |
| yawn | closed, yawn | Không cờ mismatch | Đạt |
| phone | road, phone | Không cờ mismatch | Đạt |
| yawn | yawn, yawn, talk | Không cờ mismatch | Đạt |
| phone | phone, phone | Không cờ mismatch | Đạt |

Những đoạn ngắn trong fixture kiểm riêng mismatch. Quy tắc thời lượng cơ bản có thể cờ các khoảng đó độc lập.
