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
| Hùng kiểm DMS | 5 mẫu còn chua_ro, chưa xác nhận xem video; cần Hùng hoàn tất |
| Kiểm chéo | Hải review kỹ thuật với hỗ trợ Codex; Hùng có PR2_REVIEW; Dương có CROSS_REVIEW_PR3 ghi rõ AI hỗ trợ. Phân công không thay xác nhận đọc hiểu của thành viên |
| Quyết định lô | **Hold**, Hải xác nhận ngày 09/12/2026; lý do/việc cần làm trong Ô 4 |
| Hồ sơ nộp | Đã có report/issue/prompt/Ô 4 và báo cáo Hải/Dương/Hạ; thiếu báo cáo cá nhân Hùng, xác nhận DMS và phần nộp riêng LMS |

Báo cáo cá nhân: [Hải](report/team/2A202604047_PhamHai.md), [Dương](report/team/2A202603332_PhamVanDuong.md), [Hạ](report/team/2A202603325_NguyenNhatHa.md). Hùng tự viết `report/team/2A202603353_LeTranPhiHung.md` theo mẫu và đóng góp thật.

Ô 5 giữ local, từng người tự duyệt điểm và nộp riêng LMS; không commit. Hải đã cho phép publish bản hiện tại lên lead/integration và main, giữ 82 cờ, Hold, 45 quyết định và 5 mục chua_ro. Báo cáo cá nhân Hùng và evidence DMS chờ bổ sung sau; không tích hợp code followup. Chưa nộp LMS.
