# Gate shared scaffold — PHASE 02

Ngày: 09/12/2026 (GMT+7). Base trước refactor: `5a1bdeeed38d3699a0165cb55916ce466d57d208`. Đây là chuẩn bị kiến trúc và ownership, chưa triển khai lời giải TODO hoặc evidence kiểm tay của thành viên.

## Kiến trúc đã kiểm

Trước: loader, 4 checker cơ bản, 7 TODO và 4 optional, FLAGS/CLI cùng ở kiem_cabin.py. Sau: loader/CLI/collector tại kiem_cabin; callback-record chung tại qc_common; hồ sơ/DMS/OMS trong ba module tương ứng, không import ngược. Helper DMS đặt trong qc_dms; wrapper/re-export ở kiem_cabin giữ API cũ. Collector CLI cục bộ, không cộng dồn FLAGS legacy giữa lần chạy.

Interface đã chốt tại [INTERFACE_CONTRACT](../../INTERFACE_CONTRACT.md). Dương có thể thay consent/danh tính qua hai mode độc quyền trong qc_hoso, không sửa main và không chạy hai phiên bản cùng lúc. Hai mode hiện vẫn baseline. Bốn checker cơ bản và loader được so AST với bản gốc: chỉ đổi signature/callback của checker. **11/11 docstring TODO/optional giữ nguyên và cả 11 hàm vẫn pass stub.**

## Kết quả thực thi

Python 3.12.1, .venv riêng; numpy 2.5.5, Pillow 13.0.0, matplotlib 3.11.2; FFmpeg có trong PATH. Không thêm dependency, không đổi requirements hay .gitignore.

| Gate | Kết quả |
| --- | --- |
| Toàn bộ 8 test gốc, trước và sau refactor | 8 PASS, 0 fail/error |
| Full unittest discover sau refactor | 15 PASS: 8 gốc + 7 architecture, 0 fail/error |
| Architecture | Không import ngược/FLAGS domain; mode chọn đúng một checker và báo mode sai; collector độc lập; wrapper/patch FLAGS và helper legacy tương thích |
| CLI --help và lo --out | Exit 0, giao diện gốc giữ nguyên |
| Checker CAB-L01 trước/sau | 30 cờ; header và từng dòng/cột theo thứ tự giống nhau, byte CSV giống nhau |
| Grader CAB-L01 | 8 TP, 22 FP, 0 trùng, 26 lỗi bắt buộc; P=8/30=26,6667%, R=8/26=30,7692%; khớp cả baseline PHASE 01 |
| Smoke CAB-B01 trước/sau | 64 cờ baseline, CSV giống từng dòng/cột và byte; output local, không là kết quả cuối, không có GT metrics |
| Ba lệnh xem | EAR cab_9002, DMS cab_9002 frame85, OMS image9 đều exit 0; PNG verify/load thành công |
| PNG | EAR 1430×770, DMS/OMS 1280×800; viewer gốc không đổi |
| Data integrity | 93/93 file Git-tracked trong luyen/lo, gồm đáp án luyện, giữ nguyên SHA-256 |
| File gốc khác | 113 file tracked ban đầu; chỉ TEAM.md và src/kiem_cabin.py thay đổi có chủ đích, 111 file còn lại giữ nguyên hash |
| Docs/ownership | 19 Markdown được đọc lại UTF-8 trước khi thêm tài liệu này, relative links hợp lệ; allowlist ba thành viên không chồng nhau; bốn prompt có nhiệm vụ/input/rule/test/evidence/branch/PR rõ |
| pip check / git diff --check | Exit 0 |

SHA-256 CSV CAB-L01 trước/sau: `c39a57c10181a34f09bf4c7895e16d643b921a66eb634e5ee0834c12751297d5`.

SHA-256 CSV smoke CAB-B01 trước/sau: `812a5d815374b96fb2fdf00ac4dd82f50e123773a4cc13f01308d37dc8badfa7`.

## Lệnh đã dùng

Từ gốc repo bằng .venv/Scripts/python.exe -X utf8:

```text
-m unittest discover -s tests -v
-m unittest discover -s tests -p test_qc.py -v
src/kiem_cabin.py --help
src/kiem_cabin.py luyen/CAB-L01 --out local/phase02/after_luyen.csv
src/cham_report.py local/phase02/after_luyen.csv luyen/dap_an_CAB-L01.csv --submitted local/phase02/before_luyen.csv
src/kiem_cabin.py lo/CAB-B01 --out local/phase02/after_b01.csv
src/xem.py ear luyen/CAB-L01 cab_9002
src/xem.py dms luyen/CAB-L01 cab_9002 85
src/xem.py oms luyen/CAB-L01 9
-m pip check
```

CSV được đọc bằng csv.reader, so cả header, thứ tự record và toàn bộ ô, đồng thời so bytes; không chỉ so số cờ. Log chi tiết/hash snapshot/audit đặt local/phase02 trên máy Lead, tài liệu này giữ kết quả đủ review cho clone mới. Không track venv/local/Ô5 hoặc artifact tạm.

## Bàn giao và giới hạn

Điểm bắt đầu [team/README](../../README.md) dẫn đủ bốn task/prompt và handoff. Task riêng quy định module/test/handoff, fixture positive/negative/boundary/FP/missing/output; test nghiệp vụ do thành viên viết trong PHASE 03, chưa có test file domain giả lập PASS trong scaffold.

MSSV/họ tên đầy đủ còn placeholder. Invitation/acceptance và quyền collaborator từng người cần Hải kiểm thực tế, không được suy ra từ push của Lead. Cần người học kiểm tay và Coach xác nhận mục/hạn LMS. Chưa lập 20 issue, chưa quyết định lô, chưa có PR thành viên hoặc kết quả chính thức CAB-B01.

SHA scaffold và SHA remote main/lead/integration thực tế chỉ có sau commit/push; Hải ghi trong bàn giao cuối phiên/local/phase02/PHASE02_REPORT.md và gửi cho thành viên. Không tự ghi SHA giả hoặc sửa commit chỉ để tự chứa SHA của nó. Dừng sau PHASE 02; việc publish không thay triển khai/kiểm tay/nộp LMS.
