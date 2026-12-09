# Handoff Hải — Lead

Branch lead/integration sau bootstrap. [Task](../../tasks/HAI.md), [prompt](../../prompts/HAI_CODEX.md). Hạ kiểm chéo tích hợp; Hải final review mọi PR.

Giai đoạn implementation/integration cần tự tạo năm file bằng evidence thật:

- IMPLEMENTATION.md: branch/commit, kiến trúc/mode/rule đã tích hợp, phần còn stub.
- TEST_RESULTS.md: lệnh/exit/count pass-fail, metrics luyện có mẫu số, dữ liệu và phiên bản.
- QC_RULES.md: guideline/phiên bản/điều khoản → rule/mã/mức/vị trí; đối chứng và giới hạn.
- AI_RULES.md: prompt bốn phần đã dùng, kết quả thật 5 sai/5 đúng, sửa code gì.
- REVIEW_NOTES.md: PR/ca thực sự đã kiểm, ai kiểm chéo, evidence, coverage/chưa kiểm/blocker.

PHASE02_VALIDATION.md là bằng chứng gate scaffold, không thay năm tài liệu implementation tương lai. Log/report lớn giữ local/hai hoặc local/phase02; tóm tắt kết quả đủ review trong tài liệu track. Không dùng log local như bằng chứng duy nhất cho clone mới.

Scaffold SHA/remote SHA thật được ghi vào báo cáo bàn giao publish và gửi trong chat; file trong commit không thể tự chứa SHA của chính nó trước khi commit tồn tại. Không tạo SHA giả hoặc amend chỉ để tự tham chiếu. Họ tên/MSSV, lời mời cộng tác, hạn/mục LMS và kiểm tay phải xác minh thực tế, không tự đánh dấu xong. Ô5 giữ local/LMS riêng.
