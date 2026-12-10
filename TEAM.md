# Nhóm Day 23 · Cabin Data QC

- Nhóm: NHOM47 · L2 · VinUni AI20K K5.
- Fork public: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC
- Họ tên/MSSV cả bốn thành viên đã được cung cấp và xác nhận trong phiên Lead hoặc báo cáo cá nhân của chính người học.

| MSSV | Họ và tên | Phần việc | Người kiểm chéo (phân công) |
| --- | --- | --- | --- |
| 2A202604047 | Phạm Hải | Team Lead: scaffold/interface, công cụ review, tích hợp, kiểm thử, tổng hợp issue/prompt AI/Ô 4 và chốt hồ sơ | Hạ |
| 2A202603332 | Phạm Văn Dương | TODO-1/2: consent, split, coverage và danh tính nâng cao; kiểm hồ sơ | Hải |
| 2A202603353 | Lê Trần Phi Hùng | TODO-3/4/5: DMS, EAR, FL50; MAR/kịch bản và vị trí Bài 3; evidence DMS | Dương |
| 2A202603325 | Nguyễn Nhật Hạ | TODO-6/7: mask, pose và OMS nâng cao; kiểm toàn bộ OMS cao | Hùng |

PR #1/#3/#4/#2 đã merge bằng merge commit vào `lead/integration`, commit code tích hợp `b6338865c797ffe0c18bc5b80cf63176b77160fa`. Sau merge: 125/125 unittest PASS; CAB-L01 bắt buộc P26/30=86,67%, R26/26=100%. Lead chấp nhận các giới hạn A/B/C trên đầu vào bất thường ngoài hai lô; không sửa định nghĩa guideline/contract. CAB-B01 có 82 cờ, dữ liệu giữ nguyên.

| Bằng chứng | Trạng thái |
| --- | --- |
| Dương kiểm hồ sơ | 18 issue nguồn → 29 cờ riêng theo file; 3 nhóm consent → 14 cờ; DUONG-019 giữ ngoài số đếm |
| Hạ kiểm OMS | 16 cờ có kết luận từ handoff, gồm đủ 11 cao; đã đối chiếu máy với report chốt, 22/22 dòng OMS giống report branch được kiểm trước |
| Hùng kiểm DMS | PR #7: đã xác nhận 5 cờ lỗi thật sau kiểm video; HUNG-003/004 cùng nguyên nhân, tổng 4 nguyên nhân |
| Kiểm chéo | Hải review kỹ thuật với hỗ trợ Codex; Hùng có PR2_REVIEW; Dương có CROSS_REVIEW_PR3 ghi rõ AI hỗ trợ. Phân công không thay xác nhận đọc hiểu của thành viên |
| Quyết định lô | **Hold**, Hải xác nhận ngày 09/12/2026; lý do/việc cần làm trong Ô 4 |
| Hồ sơ nộp | Đủ 4/4 báo cáo cá nhân, 4/4 Ô 5; issue list 50 cờ có quyết định, 0 DMS chờ xác nhận |

Báo cáo cá nhân: [Hải](report/team/2A202604047_PhamHai.md), [Dương](report/team/2A202603332_PhamVanDuong.md), [Hạ](report/team/2A202603325_NguyenNhatHa.md). [Hùng](report/team/2A202603353_LeTranPhiHung.md) đã bổ sung qua PR #7.

Cập nhật 10/12/2026: PR #5 và #7 đã tích hợp, giữ 82 cờ, Hold và giới hạn A/B/C. Issue list có 50 cờ đã có quyết định (47 lỗi thật, 3 hợp lệ); số cờ không phải số nguyên nhân độc lập. Không tích hợp PR #6. Theo xác nhận mới của Coach, Ô 5 nộp bằng CSV trong repo; chỉ local/tu_cham_*.csv được phép đưa lên Git. Đủ 4/4 Ô 5 do thành viên tự điền; Hải đã APPROVE Ô 5 Hùng tại a8c695eae3a9fb7c3ae0e55d26e8b33700317036 và cho phép chốt main. Đủ hồ sơ repo; từng thành viên tự nộp URL LMS.
