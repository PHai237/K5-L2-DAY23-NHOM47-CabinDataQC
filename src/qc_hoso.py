"""QC HOSO — nhận L chỉ đọc và callback emit; ownership xem team/OWNERSHIP.md.

Các TODO và optional vẫn là stub của đề, chưa triển khai.
"""
import re


# Dương đổi mode sau khi implementation và test của phần tương ứng hoàn tất.
# Mỗi dispatcher chỉ gọi một checker. Không bật bản cũ và bản thay thế cùng lúc.
CONSENT_MODE = "baseline"       # "baseline" | "todo1"
IDENTITY_MODE = "baseline"      # "baseline" | "advanced"


def kiem_phieu(L, emit):
    """Điểm gọi ổn định: baseline HOẶC TODO-1, không gọi cả hai."""
    choices = {"baseline": hoso_thieu_phieu_co_ban, "todo1": todo1_hoso_phieu}
    if CONSENT_MODE not in choices:
        raise ValueError(f"CONSENT_MODE không hợp lệ: {CONSENT_MODE}")
    choices[CONSENT_MODE](L, emit)


def kiem_danh_tinh(L, emit):
    """Advanced phải thay toàn bộ phạm vi baseline, kể cả tên/GPS cơ bản."""
    choices = {"baseline": hoso_danh_tinh_co_ban, "advanced": tuychon_danh_tinh_nang_cao}
    if IDENTITY_MODE not in choices:
        raise ValueError(f"IDENTITY_MODE không hợp lệ: {IDENTITY_MODE}")
    choices[IDENTITY_MODE](L, emit)


def hoso_danh_tinh_co_ban(L, emit):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            emit("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")


def hoso_thieu_phieu_co_ban(L, emit):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            emit("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")


def todo1_hoso_phieu(L, emit):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    pass


def todo2_hoso_chia_tap_ma_tran(L, emit):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    pass


def tuychon_danh_tinh_nang_cao(L, emit):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass
