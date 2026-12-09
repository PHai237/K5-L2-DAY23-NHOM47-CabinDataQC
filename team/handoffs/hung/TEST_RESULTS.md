# Kết quả kiểm thử DMS

Chạy trên Windows, nhánh `feat/hung-dms`, Python 3.12.10 trong `.venv`. NumPy 2.5.5, Pillow 13.0.0, matplotlib 3.11.2. Viewer đọc video bằng OpenCV 5.1.0.95 trong venv vì FFmpeg không có trong PATH. `pip check` exit 0.

Các lệnh dưới đây dùng `.venv/Scripts/python.exe -X utf8` từ gốc repo. Với viewer, chuyển thư mục chạy sang `local/hung` và điều chỉnh đường dẫn tương đối để giữ PNG ở đó.

| Lệnh hoặc kiểm chứng | Kết quả |
| --- | --- |
| `-m unittest discover -s tests -p test_qc_dms.py -v` | 13 đạt, 0 fail/error, exit 0. Ca biên EAR đúng 45% ban đầu fail vì làm tròn số thực. Thêm dung sai số nhỏ và chạy lại với kỳ vọng giữ nguyên. |
| `-m unittest discover -s tests -v` | 28 đạt, 0 fail/error, exit 0 (13 DMS + 15 test gốc/kiến trúc). |
| `src/kiem_cabin.py luyen/CAB-L01 --out local/hung/report_luyen.csv` | 46 cờ, exit 0. |
| `src/cham_report.py local/hung/report_luyen.csv luyen/dap_an_CAB-L01.csv` | Exit 0. 16 TP, 28 FP, 2 trùng. |
| `src/kiem_cabin.py lo/CAB-B01 --out local/hung/report_CAB-B01.csv` | Exit 0. 93 cờ, gồm 31 DMS. Smoke trên nhánh riêng, chưa tích hợp. |
| `src/xem.py ear luyen/CAB-L01 cab_9002` và `src/xem.py dms luyen/CAB-L01 cab_9002 85` | Hai lệnh exit 0. |
| `src/xem.py dms lo/CAB-B01 <clip> <frame>` | Năm lệnh exit 0 với các mẫu trong REVIEW_NOTES. Pillow verify cả bảy PNG thành công. |

| CAB-L01 | Cờ | TP | FP | Trùng | Precision bắt buộc | Recall bắt buộc |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scaffold, theo báo cáo PHASE 02 của Lead | 30 | 8 | 22 | 0 | 8/30 = 26,7% | 8/26 = 30,8% |
| Nhánh DMS | 46 | 16 | 28 | 2 | 14/38 = 36,8% | 14/26 = 53,8% |

Điểm cộng trên nhánh DMS là P=2/6=33,3% và R=2/5=40,0%. TP/FP tổng gộp cả bắt buộc và điểm cộng. Hệ số là của script thử, gồm hồ sơ/OMS còn ở scaffold. CAB-B01 không có ground truth công khai nên chỉ báo số cờ và kết quả chạy.
