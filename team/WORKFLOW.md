# Workflow branch và PR của fork NHOM47

Chỉ push https://github.com/PHai237/K5-L2-DAY23-NHOM47-CabinDataQC. PR head/base đều trong fork, base lead/integration; không VinUni, force push/tự merge. PHASE 02 chỉ tạo lead/integration; từng thành viên tự tạo branch từ cùng scaffold sau nhận việc.

## Nhận scaffold

Accept invitation, dùng clone riêng. Kiểm origin fetch/push đúng fork, WIP phải giữ nguyên; không reset/stash/xoá tùy tiện.

```powershell
git status --short --branch
git remote -v
git remote get-url --push origin
git switch main
git pull --ff-only origin main
git fetch origin lead/integration
```

Hải gửi SHA scaffold trong bàn giao. Có thể tìm commit bằng subject chính xác trên lịch sử origin/main: chore(team): prepare conflict-free Day23 QC scaffold and member workflows. Không dùng tip lead/integration sau merge PR làm mốc ban đầu.

```powershell
# Thay <SHA_scaffold> bằng SHA thật Hải gửi trước khi chạy.
git show --no-patch --format=fuller <SHA_scaffold>
git switch -c feat/duong-hoso <SHA_scaffold>
# Hùng dùng feat/hung-dms; Hạ feat/ha-oms; Hải lead/integration đã có.
```

Branch tồn tại: kiểm local/remote/status/ancestry bằng git merge-base --is-ancestor <SHA_scaffold> <branch>; dùng đúng branch hợp lệ, không tạo lại/reset/force. Remote-only thì fetch rồi switch --track origin/<branch>. Sai ancestry/chủ branch báo Hải. Không tự rebase branch lên integration đang thay đổi.

## Môi trường và test

Python>=3.10, venv riêng, không cần activation:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
New-Item -ItemType Directory -Force local/duong | Out-Null
.\.venv\Scripts\python.exe src/kiem_cabin.py luyen/CAB-L01 --out local/duong/report_luyen.csv
.\.venv\Scripts\python.exe src/cham_report.py local/duong/report_luyen.csv luyen/dap_an_CAB-L01.csv
```

Thay local/duong bằng tên mình. Task có lệnh test module; 0 test không phải PASS. Một module không phải đạt target toàn hệ thống. CAB-B01 chỉ smoke/evidence, không GT metrics. CSV/log thử ở local, không ghi đè kết quả nhóm.

## Bàn giao, commit và PR

Tạo năm handoff IMPLEMENTATION.md, TEST_RESULTS.md, QC_RULES.md, AI_RULES.md, REVIEW_NOTES.md trong thư mục mình. Fragment/evidence riêng; không chép example mau thành cờ thật. Chưa kiểm tay ghi chưa kiểm.

```powershell
git status --short --branch
git diff --check
git diff --name-only
git diff
# Stage tường minh allowlist; không git add .
git add src/qc_hoso.py tests/test_qc_hoso.py team/handoffs/duong
git diff --cached --name-only
git diff --cached
git commit -m "feat(hoso): implement consent and coverage QC with evidence"
git push -u origin feat/duong-hoso
```

Hùng/Hạ thay đúng file/branch/message. Báo cáo cá nhân chỉ stage đúng file đã xác nhận thông tin nếu có. Không push main hoặc lead/integration từ branch thành viên. Quyền thiếu báo lỗi Git thật, giữ local commit.

PR qua UI: base repository PHai237/K5-L2-DAY23-NHOM47-CabinDataQC, base lead/integration, compare branch mình. Nếu gh có sẵn:

```powershell
# Viết body thật vào local/duong/pr_body.md trước.
gh pr create --repo PHai237/K5-L2-DAY23-NHOM47-CabinDataQC --base lead/integration --head feat/duong-hoso --title "feat(hoso): consent and coverage QC" --body-file local/duong/pr_body.md
```

Không chấp nhận default upstream. PR nêu vấn đề/hành vi, rule/mã, file đổi, test/metrics thật, handoff/evidence và giới hạn. Không tự merge/gửi thông báo hoặc invitation ngoài yêu cầu. Reviewer nhận task riêng và thực sự kiểm.

## Hải tích hợp sau này

Hải review Dương; Dương kiểm Hùng; Hùng kiểm Hạ; Hạ kiểm tích hợp Hải; Hải final review. Chỉ merge vào integration khi được giao rõ, chạy suite/tái tạo/grader giữa PR. Sau tích hợp, report cuối/issue IDs thống nhất, >=20 cờ gồm mọi OMS cao và mẫu phần khác, tổng hợp Ô4/prompt AI. Chỉ merge main/release khi Hải phê duyệt bước đó. PHASE 02 dừng sau push scaffold main, tạo/push lead/integration từ đúng commit, không làm TODO.
