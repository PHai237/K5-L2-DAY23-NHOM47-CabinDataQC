# Đề xuất CI nhẹ — chưa bật workflow

Kiểm tra ngày 09/12/2026 trên fork PHai237/K5-L2-DAY23-NHOM47-CabinDataQC: public; API Actions permissions trả enabled=true, allowed_actions=all, sha_pinning_required=false. Workflow permissions trả default_workflow_permissions=read, can_approve_pull_request_reviews=false. API workflows trả total_count=0; API PR mở vào lead/integration trả danh sách rỗng tại lúc kiểm tra. Một số truy vấn đầu bị timeout/DNS, đã lấy được các kết quả này ở lần đọc thành công; không thay bất kỳ setting nào.

Local chạy được unittest và policy audit bằng Python stdlib nên phù hợp CI nhỏ. Chưa có run Actions để chứng minh runner/chi phí/quota hoặc lần chạy trên fork đã thành công. GitHub cho phép quản lý workflow riêng; trạng thái enabled không có nghĩa dự án đã có CI hoạt động ([tài liệu workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)).

Phương án để Hải duyệt trước khi tạo .github/workflows:

1. Trigger pull_request vào lead/integration, các event opened/synchronize/reopened, có timeout khoảng 10 phút. Không schedule, không auto-merge, không pull_request_target để chạy code head. [GitHub mô tả trigger PR và giới hạn ở đây](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request).
2. permissions chỉ contents: read, pull-requests: read khi cần API metadata. Không secrets, không environment production, không quyền ghi/check-approve/comment; persist-credentials=false khi checkout. [Cú pháp permissions chính thức](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions).
3. Job policy trước: dùng review_pr.py từ SHA base đã được Hải review, không dùng phiên bản tool do PR tự sửa; metadata lấy event PR, fetch exact base/head SHA rồi audit --metadata. Không chạy code domain trong job policy. Không nội suy PR title/body/branch chưa kiểm vào shell. Base/head SHA phải ghi vào kết quả; rerun nếu SHA đổi.
4. Job unittest sau khi policy đạt và PR được giao kiểm: Python 3.12, cài requirements, unittest discover -s tests -v. Runner Linux nhẹ là một lựa chọn; khi giao diện/file trên Windows khác cần xác nhận lại local Windows. Không cần FFmpeg nếu chỉ unittest (test viewer mock lỗi FFmpeg); không chạy video/inference/GPU.
5. Có thể thêm regression CAB-L01 sau unittest khi cần; CAB-B01 smoke không cần chạy mỗi PR và không đặt target 30 cờ. Không tải report hoặc dữ liệu/evidence riêng tư lên artifact tự động.
6. Checkout/setup-python phải pin full commit SHA đã kiểm từ repo action chính thức lúc triển khai. Không thêm workflow runnable với placeholder SHA/tag chưa kiểm trong phiên readiness này.

Cần Hải quyết định trước: có cài workflow không, runner/quota, thời điểm job thực thi code PR, có require status checks hay không ở giai đoạn sau và reviewer nào xác nhận metadata/login. Chưa sửa branch protection, Actions policy, repository settings hoặc tạo file trong .github/workflows. Chỉ dùng bản công cụ đã được review và publish vào base phù hợp khi triển khai CI; phiên PHASE 04-A ưu tiên review PR local, chưa triển khai workflow.
