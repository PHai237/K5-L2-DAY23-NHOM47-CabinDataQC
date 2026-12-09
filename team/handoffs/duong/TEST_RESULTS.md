# TEST_RESULTS — Dương · hồ sơ

Chạy ngày 2026-12-09 trên Windows 11, `.venv` tạo bằng `py -3.12 -m venv .venv` (Python 3.12.10), `pip install -r requirements.txt`. Log thô ở `local/duong/` (ignored); số liệu chép dưới đây.

## Unit test

| Lệnh | Exit | Kết quả |
| --- | --- | --- |
| `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_qc_hoso.py -v` | 0 | Ran 44 tests, OK |
| `.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v` | 0 | Ran 59 tests, OK (15 test chung + 44 hồ sơ) |
| Cùng file test chạy với `src/qc_hoso.py` của scaffold (stub) | 1 | FAILED failures=40, errors=1 → test thực sự kiểm hành vi, không pass rỗng |

Nhóm test: `ConsentTodo1Test` 15, `SplitMatrixTodo2Test` 12, `IdentityAdvancedTest` 13, `DispatcherRouteTest` 4. Có positive, negative/đối chứng, boundary (mục tiêu-1/bằng/+1), FP regression (GPS tắt, synthetic không phiếu), thiếu cột/bảng/người, mã/vị trí/mức, không mutate L, route không double-run.

## CAB-L01 (lô luyện, có đáp án)

`src/kiem_cabin.py luyen/CAB-L01 --out local/duong/report_luyen.csv` (exit 0) rồi `src/cham_report.py local/duong/report_luyen.csv luyen/dap_an_CAB-L01.csv` (exit 0).

| | Scaffold (baseline) | Sau (todo1 + TODO-2 + advanced) |
| --- | --- | --- |
| Tổng cờ | 30 | 24 |
| Cờ hồ sơ | 25 (22 thieu_phieu, 3 danh_tinh) | 19 |
| Trúng riêng biệt / trùng / cờ nhầm (toàn hệ thống) | 8 / 0 / 22 | 16 / 8 / 0 |
| Precision bắt buộc | 26.7% (8/30) | 100.0% (16/16) |
| Recall bắt buộc | 30.8% (8/26) | 61.5% (16/26) |
| Lỗi hồ sơ bắt buộc bắt được | 3/11 | 11/11 |

Chi tiết 11 lỗi hồ sơ bắt buộc (dòng "Recall theo loại lỗi" của grader): gps 1, ten_that 1, thieu_phieu 1, phieu_da_rut 1, phieu_thieu_muc 1, synth_trong_test 2, ro_ri_nguoi 1, o_thieu 3. Baseline chỉ bắt gps, ten_that, thieu_phieu (3/11). Bản trước của file này ghi nhầm 3/10 → 10/10 do cộng sai; sửa 2026-12-09 theo nhắc của Hải, đối chiếu lại `local/duong/grade_baseline.txt` và `grade_after.txt`.
| Điểm cộng | 0/5 (lô luyện không có lỗi danh tính nâng cao) | 0/5 |

- 8 cờ "trùng" đều là `phieu_khong_hop_le` trên nhiều file cùng trỏ tới một phiếu (C012 đã rút: 6 file; C015 thiếu tick lien_he: 4 file). Grader ghép 1 cờ/phiếu, phần còn lại là trùng, không tăng mẫu số precision. Giữ báo theo từng file đúng gợi ý docstring.
- 22 cờ nhầm của baseline: 21 `thieu_phieu` cho ảnh synthetic + 1 `danh_tinh` cho "GPS tắt". Sau thay thế: 0.
- Recall toàn hệ thống 61.5% còn thiếu do DMS/OMS (TODO-3…7 của Hùng/Hạ chưa tích hợp). Không áp target 80/70 cho riêng module hồ sơ.

## CAB-B01 (smoke, KHÔNG có đáp án — không tuyên bố precision/recall)

`src/kiem_cabin.py lo/CAB-B01 --out local/duong/report_CAB-B01.csv` exit 0: 34 cờ toàn hệ thống, 29 cờ hồ sơ.

| Mã | Số cờ |
| --- | ---: |
| thieu_phieu | 2 |
| phieu_sai_nguoi | 1 |
| phieu_khong_hop_le | 14 (3 phiếu: C021 ×5 file, C026 ×5, C045 ×4) |
| synth_trong_test | 3 |
| ro_ri_nguoi | 1 |
| o_thieu | 3 |
| danh_tinh_ten / danh_tinh_ten_nang_cao | 1 / 1 |
| danh_tinh_gps / danh_tinh_gps_nang_cao | 1 / 1 |
| danh_tinh_bien_so | 1 |

So với scaffold trên CAB-B01: baseline hồ sơ 59 cờ (56 thieu_phieu, trong đó 54 cho file synth; 3 danh_tinh gồm 1 "GPS tắt khi thu"). Đối chiếu bảng từng cờ: REVIEW_NOTES.md.

## Ca 5 sai / 5 đúng

Xem AI_RULES.md (output thật, chạy cùng ngày).

## Sau merge vào lead/integration (`d4b9ac5`, chạy 2026-12-09 trên worktree sạch)

| Lệnh | Exit | Kết quả |
| --- | --- | --- |
| `python -X utf8 -m unittest discover -s tests` | 0 | Ran 91 tests, OK (gồm test công cụ Lead) |
| `team/tools/integration_regression.py --lot luyen/CAB-L01` | 0 | ok=true; 3 lần cùng process + 2 CLI tái lập byte; input/FLAGS không đổi; 32 file dữ liệu không đổi hash; 24 cờ; report_content_sha256 `22c60d82…8c1d` |
| `team/tools/integration_regression.py --lot lo/CAB-B01` | 0 | ok=true; 60 file dữ liệu không đổi hash; 34 cờ (29 hồ sơ); report_content_sha256 `786ee8ee…d562` |
| `src/cham_report.py <cli_1 luyện> luyen/dap_an_CAB-L01.csv` | 0 | giống trên: 24 cờ, 16 trúng, 8 trùng, 0 nhầm; precision 100% (16/16), recall 61.5% (16/26) |
| `team/tools/review_pr.py --member duong --metadata <PR #4> --personal-report …` | 0 | ok=true; 4 commit mới đúng ownership, đủ 5 handoff, 44 hàm test |

CAB-B01 vẫn chỉ là smoke/regression, không có precision/recall.
