# Kiểm chéo PR #3 (Hùng · DMS) — reviewer Dương

- PR: https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC/pull/3, head `feat/hung-dms` @ `519e9ba`, base `lead/integration` @ `d4b9ac5`, mergeable=true (GitHub API, 2026-12-09).
- Cách chạy: worktree tạm từ `d4b9ac5`, merge thử `519e9ba` **chỉ trên máy** (không push), Python 3.12.10 `.venv` của Dương. Không sửa file của Hùng.
- Người thực hiện: trợ lý AI (Claude Code) trong phiên của Dương chạy lệnh, đọc diff và soạn nhận xét. **Dương đọc lại ngày 9/12/2026, đồng ý** với mục "Kết luận theo vấn đề" ở cuối file (kết luận cuối). Chưa xem video/frame bằng mắt.

## Kết quả chạy thật

| Kiểm tra | Kết quả |
| --- | --- |
| `team/tools/review_pr.py --member hung --metadata <PR #3>` | ok=true; 2 commit mới đúng ownership (`src/qc_dms.py`, `tests/test_qc_dms.py`, `team/handoffs/hung/**`); đủ 5 handoff; 13 hàm test |
| `unittest -p test_qc_dms.py` | 13 OK |
| `unittest discover -s tests` (integration + PR #3) | 104 OK |
| `integration_regression.py` CAB-L01 / CAB-B01 | ok=true cả hai; input/FLAGS không đổi, CLI tái lập byte; 40 / 63 cờ |
| Grader CAB-L01 (integration + PR #3) | 40 cờ, 24 trúng, 10 trùng, 6 nhầm. Bắt buộc: precision 91,7% (22/24), recall 84,6% (22/26). Điểm cộng: precision 33,3% (2/6), recall 40% (2/5). DMS bắt buộc 8/8; 4 lỗi còn lọt đều OMS (chờ PR #2 của Hạ) |

## Đọc code — đạt

- Chỉ import `cabin_chuan`; không import `kiem_cabin`/domain khác, không FLAGS. Đọc `L` bằng `.get` nên không chèn key vào defaultdict; regression xác nhận L không đổi.
- `gop_frame`, `diem_dung_duoc` giữ tên/hành vi cho re-export (test kiến trúc pass).
- TODO-3: kiểm giá trị ngoài `GIA_TRI`, sự kiện ↔ nhãn hai chiều, chồng lấn cùng loại. TODO-4: ngưỡng 45% trung vị EAR eye=open theo từng clip, mỗi mắt riêng, đoạn ≥5 frame — đúng docstring, không dùng ngưỡng chung 0,2 (clip đeo kính cab_9002 không bị cờ nhầm).
- TODO-5: trùng point_id, thiếu skeleton, occ+out, đảo trái/phải theo ảnh với ngưỡng Visible tối thiểu; báo theo đoạn bằng `gop_frame`.

## Vấn đề đề nghị Hùng xem (cờ không khớp đáp án CAB-L01)

Bảng dưới là đề xuất ban đầu. Với #2–#4, kết luận cuối ở mục "Kết luận theo vấn đề" thay thế cột "Đề xuất" (không yêu cầu sửa checker); #1 giữ yêu cầu sửa.

| # | Cờ | Nguyên nhân trong code | Đề xuất |
| --- | --- | --- | --- |
| 1 | `cab_9003 100-239 frame_thieu_su_kien` (phone 0/140) — **bắt buộc** | TODO-3 `if start > end ...: continue` bỏ sự kiện đảo start/end khỏi `intervals`, nên đoạn gaze=phone thật bị coi là không có sự kiện. Cùng gốc với cờ đúng `end_nho_hon_start` của dòng 5 | Khi tính độ phủ, dùng `(min(start,end), max(start,end))` cho sự kiện đảo (lỗi đảo đã do `dms_bang_su_kien` báo) |
| 2 | `cab_9004 48-53 su_kien_vs_frame` — **bắt buộc** | Sự kiện eyes_closed 6 frame (đã có cờ đúng `su_kien_qua_ngan`) có 1 frame open nên bị cờ thêm | Cân nhắc không xét `su_kien_vs_frame` cho sự kiện đã bị cờ quá ngắn, hoặc chỉ cờ khi phần lớn frame mâu thuẫn; cần căn cứ guideline, không đổi chỉ để làm đẹp số |
| 3 | `cab_9002 160` và `191 nhay_diem` — điểm cộng | Hai frame là biên của đoạn đảo trái/phải 160–190 (đã có cờ đúng `dao_trai_phai`): tâm skeleton "nhảy" vì nhãn đổi bên, không phải điểm trôi | Bỏ qua bước nhảy tại frame mà cặp trái/phải đảo trạng thái, hoặc ghi rõ giới hạn trong QC_RULES |
| 4 | `cab_9002`, `cab_9004 lech_kich_ban` — điểm cộng | Số sự kiện lệch do chính lỗi khác (thiếu sự kiện eyes_closed ở cab_9002 80–123; sự kiện quá ngắn ở cab_9004) | Ghi giới hạn: lech_kich_ban trùng gốc với lỗi sự kiện; cân nhắc mức `thap` |

## Handoff của Hùng

- `TEST_RESULTS.md` ghi số trên nhánh riêng trước tích hợp (46 cờ, 28 FP, gồm hồ sơ scaffold). Sau khi PR #1 đã merge, số trên integration + PR #3 là bảng ở trên; đề nghị Hùng cập nhật để Hải không đọc nhầm.
- `REVIEW_NOTES.md` ghi rõ chưa có người xem video xác nhận — đúng quy định; 5 mẫu CAB-B01 có bảng/dòng/frame cụ thể.

## Kết luận đề xuất

Không thấy vấn đề interface/ownership. Kết luận cuối của reviewer (Dương đồng ý 9/12/2026): chỉ vấn đề #1 cần Hùng sửa hoặc giải trình; #2–#4 không yêu cầu sửa checker. Chi tiết ở mục "Kết luận theo vấn đề".

## Rà soát lại trên integration

- PR #3 đã merge vào `lead/integration` tại `79f9255`; lần kiểm tra dưới đây dùng integration `5e35c27` (đã gồm PR #4). Đây là rà soát mã và test của trợ lý AI trong phiên hỗ trợ; Dương đã đọc lại ngày 9/12/2026 và đồng ý với kết luận bên dưới.
- Worktree tạm tại `5e35c27`; toàn suite `unittest discover -s tests -v`: 104 test pass. CAB-L01: 40 cờ, 24 trúng riêng biệt, 10 trùng, 6 cờ nhầm; bắt buộc precision 91,7% (22/24), recall 84,6% (22/26). Đây là metrics của lô luyện, không phải CAB-B01.

### Kết luận theo vấn đề

1. **Cần Hùng sửa hoặc giải trình trước khi coi TODO-3 hoàn tất.** Trong `src/qc_dms.py` ở integration `5e35c27`, `todo3_dms_su_kien_vs_frame` bỏ event có `start > end` khỏi `intervals` (dòng 109–111); phần coverage sau đó coi đoạn `gaze=phone` là không có event (dòng 134–138). Với `cab_9003`, event phone bị đảo đầu/cuối vẫn bao phủ đoạn nhãn phone, nhưng checker phát `frame_thieu_su_kien`. `dms_bang_su_kien` đã phát riêng `end_nho_hon_start`; nên dùng khoảng đã chuẩn hoá cho đối chiếu/coverage, vẫn giữ cờ đảo đầu-cuối. Test hiện có event đảo trong ca overlap nhưng không kiểm tra coverage với nhãn khớp, nên chưa bắt regression này.
2. **Không kết luận là lỗi checker.** `eyes_closed` có một frame `open` thì vi phạm trực tiếp điều kiện TODO-3, kể cả khi event đồng thời quá ngắn. Có thể là hai cờ cho hai vấn đề trên cùng event; không nên bỏ cờ nhãn sai chỉ để khớp grader nếu chưa có quyết định quy tắc.
3. **Cờ `nhay_diem` trùng với `dao_trai_phai` cần xem như cảnh báo chồng lấn, chưa đủ căn cứ yêu cầu sửa.** Một lần đảo trái/phải có thể làm tâm skeleton dịch mạnh, nhưng cả hai rule đều đang được áp dụng.
4. **`lech_kich_ban` không tự nó chứng minh checker sai.** Nếu số event gán khác số kỳ vọng thì điều kiện của rule đã xảy ra; cờ này có thể cùng nguyên nhân với một event lỗi khác.

## Kiểm lại bản sửa của Hùng — PR #6 (2026-12-09)

- PR #6: head `feat/hung-dms-followup` @ `33f130b` ("Fix TODO-3 coverage for reversed DMS events"), nhánh tạo từ integration `b633886`. **Base của PR đang là `main`** (WORKFLOW yêu cầu `lead/integration`); nếu merge vào main sẽ kéo theo toàn bộ 38 file của integration. Đề nghị Hùng đổi base sang `lead/integration` và thêm mô tả PR (body đang trống).
- Diff so với `lead/integration` chỉ 3 file trong ownership của Hùng: `src/qc_dms.py` (bỏ `start > end` khỏi điều kiện `continue`, chuẩn hoá `min/max` trước khi tính nhãn/overlap/coverage), `tests/test_qc_dms.py` (+2 test: event đảo phủ 30/30, 15/30 không cờ, 14/30 cờ; đối chiếu nhãn trên khoảng đảo), `team/handoffs/hung/TEST_RESULTS.md`. `dms_bang_su_kien` không đổi nên `end_nho_hon_start` vẫn được báo.
- Test `chong_lan` cũ đổi expected từ `5` thành `4-5`, `5-6`: hợp lý vì sự kiện đảo (6,4) nay tham gia phép so giao — không phải đổi expected để che lỗi.
- Chạy thật (worktree tạm: integration `142ca63` + merge thử `33f130b`, chỉ trên máy): test DMS OK; toàn suite **127/127 OK**; CAB-L01 51 cờ, bắt buộc precision 89,7% (26/29), recall 100% (26/26); điểm cộng 41,7% (5/12), 5/5; cờ `cab_9003 100-239 frame_thieu_su_kien` **không còn**. Regression CAB-L01 / CAB-B01 ok=true (51 / 81 cờ, input không đổi, CLI tái lập). Số khớp TEST_RESULTS của Hùng.
- DMS còn 5 cờ không khớp đáp án luyện (`su_kien_vs_frame` 1, `nhay_diem` 2, `lech_kich_ban` 2) đúng là các vấn đề #2–#4 đã kết luận không yêu cầu sửa.
- Kết luận đề xuất: vấn đề #1 **đã được sửa đúng**; sẵn sàng để Hải review sau khi đổi base. AI chạy lệnh trong phiên của Dương; Dương đọc lại ngày 9/12/2026, đồng ý.
