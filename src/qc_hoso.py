"""QC HOSO — nhận L chỉ đọc và callback emit; ownership xem team/OWNERSHIP.md.

TODO-1 (phiếu đồng ý), TODO-2 (chia tập + ma trận phủ) và danh tính nâng cao đã triển khai.
Hai checker cơ bản giữ nguyên làm API cũ; dispatcher chỉ gọi đúng MỘT bản theo mode.
Mỗi cờ là câu hỏi cho người kiểm, chưa phải kết luận.
"""
import re


# Dương đổi mode sau khi implementation và test của phần tương ứng hoàn tất.
# Mỗi dispatcher chỉ gọi một checker. Không bật bản cũ và bản thay thế cùng lúc.
CONSENT_MODE = "todo1"          # "baseline" | "todo1"
IDENTITY_MODE = "advanced"      # "baseline" | "advanced"

# ---------- Hằng số theo guideline hồ sơ (README lô, docstring TODO-1/2) ----------
SOURCE_REAL = "real"
SOURCE_SYNTH = "synth"
TICK_BAT_BUOC = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
NGUOI_TICK_HOP_LE = "nguoi_tham_gia"     # tự nguyện: chính người tham gia tick
TRANG_THAI_DA_RUT = "da_rut"
SPLIT_TRAIN, SPLIT_TEST = "train", "test"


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


# ---------- helper riêng của hồ sơ (chỉ đọc L) ----------
def _bang(L, key):
    """Lấy bảng bắt buộc của L; thiếu bảng thì báo lỗi rõ thay vì bịa phiếu/người."""
    if key not in L:
        raise ValueError(f"L thiếu bảng hồ sơ bắt buộc: {key}")
    return L[key]


def _gt(row, col):
    """Giá trị chuỗi đã strip; cột thiếu trả None để phân biệt với ô trống."""
    v = row.get(col)
    return None if v is None else str(v).strip()


def todo1_hoso_phieu(L, emit):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.

    Một file nhận tối đa một cờ, theo thứ tự ưu tiên thieu_phieu -> phieu_khong_ton_tai
    -> phieu_sai_nguoi -> phieu_khong_hop_le (gộp mọi lý do không hợp lệ vào chi_tiet).
    source khác "real" (synth, trống, giá trị lạ) không bị đòi phiếu.
    """
    phieu = _bang(L, "phieu")
    for r in _bang(L, "manifest"):
        if _gt(r, "source") != SOURCE_REAL:
            continue
        f = r.get("file", "")
        cid = _gt(r, "consent_id") or ""
        pid = _gt(r, "person_id") or ""
        if not cid:
            ghi_chu = _gt(r, "ghi_chu")
            note = f"; ghi_chu='{ghi_chu}' không thay phiếu ký" if ghi_chu else ""
            emit("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip real của {pid or '?'} không có consent_id{note}")
            continue
        p = phieu.get(cid)
        if p is None:
            emit("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id {cid} không có trong phieu_dong_y.csv")
            continue
        p_pid = _gt(p, "person_id")
        if p_pid != pid:
            emit("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p_pid or '?'} nhưng clip của {pid or '?'}")
            continue
        ly_do = []
        thieu_cot = [c for c in TICK_BAT_BUOC if _gt(p, c) is None]
        chua_tick = [c for c in TICK_BAT_BUOC if _gt(p, c) is not None and _gt(p, c) != "1"]
        if thieu_cot:
            ly_do.append("phiếu không có cột tick " + ",".join(thieu_cot))
        if chua_tick:
            ly_do.append("chưa tick " + ",".join(chua_tick))
        nguoi_tick = _gt(p, "nguoi_tick")
        if nguoi_tick != NGUOI_TICK_HOP_LE:
            ly_do.append(f"nguoi_tick={nguoi_tick or 'trống'} (cần {NGUOI_TICK_HOP_LE})")
        if _gt(p, "trang_thai") == TRANG_THAI_DA_RUT:
            ngay = _gt(p, "ngay_rut")
            ly_do.append("trang_thai=da_rut" + (f" ngày {ngay}" if ngay else ""))
        if ly_do:
            emit("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))


def todo2_hoso_chia_tap_ma_tran(L, emit):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).

    File trong manifest mà không có trong chia_tap thì không suy đoán split (bỏ qua phần a).
    person_id không có trong nguoi_tham_gia thì không đếm vào ma trận (không bịa phụ kiện).
    Mỗi file chỉ đếm một lần dù manifest lặp dòng.
    """
    manifest = _bang(L, "manifest")
    chia_tap = _bang(L, "chia_tap")
    nguoi = _bang(L, "nguoi")
    muc_tieu = _bang(L, "muc_tieu")

    # a) synthetic trong test + rò rỉ người giữa train/test
    tap_cua_nguoi = {}            # person_id -> {split: [file,...]} theo thứ tự xuất hiện
    da_xet = set()
    for r in manifest:
        f = r.get("file", "")
        if f in da_xet:
            continue
        da_xet.add(f)
        split = chia_tap.get(f)
        if split is None:
            continue
        split = str(split).strip().lower()
        if _gt(r, "source") == SOURCE_SYNTH and split == SPLIT_TEST:
            emit("hoso", f, "split", "synth_trong_test", "cao", "Ô 3",
                 "ảnh synthetic nằm ở tập test (test chỉ dùng dữ liệu thật)")
        pid = _gt(r, "person_id")
        if pid and split in (SPLIT_TRAIN, SPLIT_TEST):
            tap_cua_nguoi.setdefault(pid, {}).setdefault(split, []).append(f)
    for pid, tap in tap_cua_nguoi.items():
        if SPLIT_TRAIN in tap and SPLIT_TEST in tap:
            tr, te = tap[SPLIT_TRAIN], tap[SPLIT_TEST]
            emit("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có {len(tr)} clip train và {len(te)} clip test; test: "
                 + ",".join(te[:5]) + ("…" if len(te) > 5 else ""))

    # b) ma trận phủ theo clip thật
    for k in ("muc_tieu_moi_o", "hang", "cot"):
        if k not in muc_tieu:
            raise ValueError(f"muc_tieu.json thiếu khoá {k}")
    target = int(muc_tieu["muc_tieu_moi_o"])
    dem = {}
    da_dem = set()
    for r in manifest:
        f = r.get("file", "")
        if _gt(r, "source") != SOURCE_REAL or f in da_dem:
            continue
        nguoi_row = nguoi.get(_gt(r, "person_id") or "")
        if nguoi_row is None:
            continue
        da_dem.add(f)
        o = (_gt(nguoi_row, "phu_kien"), _gt(r, "light"))
        dem[o] = dem.get(o, 0) + 1
    for hang in muc_tieu["hang"]:
        for cot in muc_tieu["cot"]:
            n = dem.get((hang, cot), 0)
            if n < target:
                emit("hoso", "ma_tran", f"{hang}|{cot}", "o_thieu", "tb", "Ô 1",
                     f"{n}/{target} clip thật cho phu_kien={hang}, light={cot}")


# ---------- danh tính nâng cao ----------
# Tên cơ bản (giữ phạm vi bản gốc): Ho_Ten chữ hoa đầu, gạch dưới.
_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
# Họ phổ biến người Việt (không dấu) + ít nhất HAI tiếng nữa, nối bằng . _ -, mọi kiểu chữ.
# Yêu cầu 3 tiếng để giảm cờ nhầm với từ ghép thường gặp ("ho_so", "do_kinh").
_HO_PHO_BIEN = ("nguyen", "tran", "le", "pham", "hoang", "huynh", "phan", "vu", "vo",
                "dang", "bui", "do", "ho", "ngo", "duong", "ly", "dinh", "truong", "mai",
                "trinh", "lam", "luong", "cao", "ta", "ha", "chau", "quach", "doan")
_TEN_NANG_CAO = re.compile(
    r"(?<![A-Za-z0-9])(?:" + "|".join(_HO_PHO_BIEN) + r")[._-][A-Za-z]{2,}[._-][A-Za-z]{2,}"
    r"(?![A-Za-z])", re.IGNORECASE)
# Toạ độ thập phân "vĩ độ, kinh độ" (>=3 chữ số thập phân), có hoặc không có chữ GPS.
_TOA_DO = re.compile(r"(?<![\d.])(-?\d{1,2}\.\d{3,})\s*[,;]\s*(-?\d{1,3}\.\d{3,})(?![\d.])")
# Toạ độ dạng độ-phút: 21°01'47"
_TOA_DO_DMS = re.compile(r"\d{1,3}\s*°\s*\d{1,2}\s*['′]")
_CHU_GPS = re.compile(r"gps", re.IGNORECASE)
# Biển số xe VN: 30A-512.34, 51G-12345, 29AB-123.45, 59X1-123.45
_BIEN_SO = re.compile(r"(?<![A-Za-z0-9])\d{2}[A-Z]{1,2}\d?-(?:\d{3}\.\d{2}|\d{4,5})(?![\dA-Za-z])")


def _co_toa_do(text):
    for m in _TOA_DO.finditer(text):
        lat, lon = float(m.group(1)), float(m.group(2))
        if abs(lat) <= 90 and abs(lon) <= 180:
            return True
    return bool(_TOA_DO_DMS.search(text))


def _vi_tri(cols):
    return "+".join(cols)


def tuychon_danh_tinh_nang_cao(L, emit):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.

    Thay toàn bộ hoso_danh_tinh_co_ban:
    - tên Ho_Ten (phạm vi cơ bản) -> danh_tinh_ten; chỉ mẫu họ phổ biến bắt -> danh_tinh_ten_nang_cao;
    - toạ độ có chữ GPS (phạm vi cơ bản) -> danh_tinh_gps; toạ độ không chữ GPS -> danh_tinh_gps_nang_cao;
      chữ GPS mà không có toạ độ ("GPS tắt") -> KHÔNG cờ;
    - biển số -> danh_tinh_bien_so.
    Mỗi file tối đa một cờ cho mỗi loại; vi_tri là cột thực sự chứa mẫu (file, ghi_chu hoặc file+ghi_chu).
    chi_tiet không chép lại giá trị nhạy cảm.
    """
    for r in _bang(L, "manifest"):
        f = r.get("file", "") or ""
        cot = {"file": f, "ghi_chu": r.get("ghi_chu", "") or ""}

        ten_cb = [c for c, t in cot.items() if _TEN_CO_BAN.search(t)]
        ten_nc = [c for c, t in cot.items() if _TEN_NANG_CAO.search(t)]
        if ten_cb:
            cols = [c for c in cot if c in ten_cb or c in ten_nc]
            emit("hoso", f, _vi_tri(cols), "danh_tinh_ten", "cao", "Ô 2",
                 "tên người dạng Ho_Ten trong " + _vi_tri(cols) + " (cần đổi sang mã ẩn danh)")
        elif ten_nc:
            emit("hoso", f, _vi_tri(ten_nc), "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                 "chuỗi họ phổ biến + tên (chữ thường/dấu chấm) trong " + _vi_tri(ten_nc))

        toa_do = [c for c, t in cot.items() if _co_toa_do(t)]
        if toa_do:
            co_chu_gps = any(_CHU_GPS.search(cot[c]) for c in toa_do)
            if co_chu_gps:
                emit("hoso", f, _vi_tri(toa_do), "danh_tinh_gps", "cao", "Ô 2",
                     "toạ độ GPS trong " + _vi_tri(toa_do) + " lộ vị trí thu")
            else:
                emit("hoso", f, _vi_tri(toa_do), "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                     "toạ độ (không ghi chữ GPS) trong " + _vi_tri(toa_do) + " lộ vị trí thu")

        bien_so = [c for c, t in cot.items() if _BIEN_SO.search(t)]
        if bien_so:
            emit("hoso", f, _vi_tri(bien_so), "danh_tinh_bien_so", "cao", "Ô 2",
                 "biển số xe trong " + _vi_tri(bien_so) + " có thể truy ra chủ xe")
