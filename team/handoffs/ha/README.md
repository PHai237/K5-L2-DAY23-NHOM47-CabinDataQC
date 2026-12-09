# Handoff Hạ

Branch feat/ha-oms; [task](../../tasks/HA.md), [prompt](../../prompts/HA_CODEX.md). Reviewer Hùng, Hải final review. Hiện chỉ có hướng dẫn scaffold, chưa có implementation hoặc evidence được xác nhận.

Tự tạo năm file sau bằng kết quả thật:

| File | Nội dung tối thiểu |
| --- | --- |
| IMPLEMENTATION.md | Branch/commit được kiểm, hàm/rule, thiết kế/helper/mode, phần xong và còn stub |
| TEST_RESULTS.md | Python/dependency, lệnh/exit/count pass-fail; cờ/TP/FP/trùng/metrics luyện có mẫu số; trước/sau và giới hạn |
| QC_RULES.md | Rule → guideline/phiên bản/điều khoản → phan/mã/muc/đối tượng/vị trí; boundary/đối chứng/giới hạn |
| AI_RULES.md | Prompt bốn phần đã dùng, code sửa gì; kết quả thật 5 sai/5 đúng ít nhất một quy tắc, không bịa đã test |
| REVIEW_NOTES.md | Ca đã xem, dữ liệu/commit/report, ai thực sự kiểm, quyết định/việc làm; chưa kiểm/chưa rõ/blocker và kiểm chéo |

Có thể thêm issue_fragment.csv và ảnh cắt trong thư mục này. Fragment giữ header mau/issue_list.csv: ma_issue,phan,doi_tuong,vi_tri,anh_cat_hoac_toa_do,bai_phien_ban_dieu_khoan,quyet_dinh,viec_can_lam,nguoi_xu_ly,quy_tac_script,ghi_chu. ID tạm HA-001…; Hải chuẩn hoá mã sau tích hợp. Không chép example mẫu thành cờ thật. Evidence ảnh dùng đường dẫn tương đối từ gốc repo như team/handoffs/ha/issue/<tên_thật>.png, chỉ tạo khi có ảnh thực tế.

Hạ phải kiểm toàn bộ OMS mức cao trên report tích hợp cuối, không chỉ report branch mình. Có thể kiểm sơ bộ trước nhưng ghi commit/report và reconcile mọi ann/rule khi report cuối đổi. Nếu OMS cao >20 vẫn xem hết và nhóm thêm mẫu phần khác. Ghi image_id/ann/ảnh cắt hoặc tọa độ tương đối repo/guideline/quyết định; fragment/ảnh trong handoff ha, không sửa issue_list chính thức.

Log/report lớn dưới local/ha/. Tóm tắt kết quả đủ review trong TEST_RESULTS vì clone mới không có local; không dùng đường dẫn local làm bằng chứng duy nhất. Chưa kiểm thì ghi rõ, không xác nhận thay người học/reviewer. Không commit .venv/Ô5/keys/dữ liệu ngoài lab. Báo cáo cá nhân chỉ đúng file của mình sau khi xác nhận họ tên/MSSV; không tự điền.
