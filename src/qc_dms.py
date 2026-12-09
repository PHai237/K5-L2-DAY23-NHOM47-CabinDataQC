"""QC DMS — nhận L chỉ đọc và callback emit; ownership xem team/OWNERSHIP.md."""
import math
import statistics
from collections import Counter, defaultdict
from pathlib import PurePosixPath

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM,
                         NGUONG_VISIBLE, ear_mat, mar)

NHAN_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"),
                "phone": ("gaze", "phone")}
# Ngưỡng rà soát thử trên CAB-L01; xem QC_RULES.md về độ chồng lấn.
MAR_RAO_SOAT = 0.60


def _vi_tri(start, end):
    return str(start) if start == end else f"{start}-{end}"


def _bao_doan(emit, clip, rule, frames, detail, muc="tb", bai="Bài 3", minimum=1):
    for start, end in gop_frame(frames):
        if end - start + 1 >= minimum:
            emit("dms", clip, _vi_tri(start, end), rule, muc, bai, detail)


def _theo_nhom(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row)
    return groups


def _toa_do(row, fields):
    try:
        coords = tuple(float(row.get(field, "")) for field in fields)
    except (ValueError, TypeError):
        return None
    return coords if all(map(math.isfinite, coords)) else None


def _diem_co_toa_do(rows, *, visible_only=True):
    counts = Counter(int(row["point_id"]) for row in rows)
    points = {}
    for row in rows:
        point = int(row["point_id"])
        if counts[point] == 1 and row["outside"] == "0" and (
                not visible_only or row["occluded"] == "0"):
            coords = _toa_do(row, ("x", "y"))
            if coords is not None:
                points[point] = coords
    return points


def _tam(points, ids, minimum):
    coords = [points[p] for p in ids if p in points]
    if len(coords) >= minimum:
        return tuple(map(statistics.mean, zip(*coords)))


def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"].get((clip, frame), ()) if p["x"] != "" and p["outside"] == "0"}


def dms_bang_su_kien(L, emit):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                emit("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                emit("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")


def todo3_dms_su_kien_vs_frame(L, emit):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    for clip in dict.fromkeys((*L["frames"], *L["events"])):
        rows = {int(row["frame"]): row for row in L["frames"].get(clip, ())}
        for frame, row in rows.items():
            invalid = [f"{field}={row.get(field)!r}" for field, values in GIA_TRI.items()
                       if row.get(field) not in values]
            if invalid:
                emit("dms", clip, str(frame), "gia_tri_khong_hop_le", "cao", "DMS",
                     ", ".join(invalid))

        intervals = defaultdict(list)
        for event in L["events"].get(clip, ()):
            start, end = int(event["start"]), int(event["end"])
            rule = event["event"]
            if rule not in NHAN_SU_KIEN:
                continue
            start, end = min(start, end), max(start, end)
            intervals[rule].append((start, end))
            field, expected = NHAN_SU_KIEN[rule]
            labels = [row.get(field) for frame, row in rows.items() if start <= frame <= end]
            length = end - start + 1
            opposing = sum(label in GIA_TRI[field] and label != expected for label in labels)
            mismatch = "open" in labels if rule == "eyes_closed" else 2 * opposing > length
            if mismatch:
                emit("dms", clip, _vi_tri(start, end), "su_kien_vs_frame", "cao", "DMS",
                     f"{rule}: {labels.count(expected)}/{length} frame khớp, "
                     f"{opposing} frame có nhãn khác, {labels.count('open')} frame nhãn open.")

        for rule, (field, expected) in NHAN_SU_KIEN.items():
            latest_end = None
            for start, end in sorted(intervals[rule]):
                if latest_end is not None and start <= latest_end:
                    emit("dms", clip, _vi_tri(start, min(end, latest_end)), "chong_lan", "cao",
                         "DMS", f"Hai sự kiện {rule} cùng phủ đoạn này.")
                latest_end = end if latest_end is None else max(end, latest_end)
            for start, end in gop_frame(frame for frame, row in rows.items()
                                        if row.get(field) == expected):
                length = end - start + 1
                if length < SO_FRAME_TOI_THIEU[rule]:
                    continue
                coverage = max((max(0, min(end, b) - max(start, a) + 1)
                                for a, b in intervals[rule]), default=0)
                if 2 * coverage < length:
                    emit("dms", clip, _vi_tri(start, end), "frame_thieu_su_kien", "cao",
                         "DMS", f"{rule}: sự kiện phủ nhiều nhất {coverage}/{length} frame.")


def todo4_dms_ear(L, emit):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        samples = {eye: {} for eye in EAR_DIEM}
        for row in rows:
            if row.get("eye") != "open":
                continue
            frame = int(row["frame"])
            groups = _theo_nhom(L["diem"].get((clip, frame), ()))
            if len(groups) != 1:
                continue
            points = _diem_co_toa_do(next(iter(groups.values())))
            for eye in EAR_DIEM:
                value = ear_mat(points, eye)
                if value is not None:
                    samples[eye][frame] = value

        low_runs = {}
        for eye, values in samples.items():
            if values:
                threshold = 0.45 * statistics.median(values.values())
                below = (f for f, v in values.items()
                         if v < threshold and not math.isclose(v, threshold, rel_tol=1e-9))
                for start, end in gop_frame(below):
                    if end - start + 1 >= 5:
                        low_runs.setdefault((start, end), []).append(eye)
        for (start, end), eyes in sorted(low_runs.items()):
            emit("dms", clip, _vi_tri(start, end), "ear_vs_nhan", "tb", "DMS / Bài 3",
                 f"{', '.join(eyes)}: EAR < 45% trung vị eye=open của clip. "
                 "Xem video để phân biệt nhãn, điểm và lóa kính.")


def todo5_bai3_cau_truc(L, emit):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    keys = dict.fromkeys((clip, int(row["frame"])) for clip, rows in L["frames"].items()
                         for row in rows)
    keys.update(dict.fromkeys(L["diem"]))
    flags = defaultdict(lambda: defaultdict(dict))
    for clip, frame in sorted(keys):
        groups = _theo_nhom(L["diem"].get((clip, frame), ())) or {"?": []}
        for group, rows in sorted(groups.items()):
            counts = Counter(int(row["point_id"]) for row in rows)
            present = {row["skeleton"] for row in rows
                       if int(row["point_id"]) in SKELETON.get(row["skeleton"], ())}
            points = _diem_co_toa_do(rows)
            swapped = []
            for left, right in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                a = _tam(points, SKELETON[left], NGUONG_VISIBLE[left])
                b = _tam(points, SKELETON[right], NGUONG_VISIBLE[right])
                if a and b and a[0] >= b[0]:
                    swapped.append(f"{left}/{right}")
            checks = {
                "trung_point_id": sorted(p for p, count in counts.items() if count > 1),
                "thieu_skeleton": [name for name in SKELETON if name not in present],
                "occ_va_out": sorted({int(row["point_id"]) for row in rows
                                     if row["occluded"] == row["outside"] == "1"}),
                "dao_trai_phai": swapped,
            }
            for rule, problems in checks.items():
                if problems:
                    flags[clip][rule].setdefault(frame, []).append(f"{group}: {problems}")
    for clip, rules in flags.items():
        for rule, frames in rules.items():
            for start, end in gop_frame(frames):
                examples = "; ".join(frames[start])
                emit("dms", clip, _vi_tri(start, end), rule, "cao", "Bài 3",
                     f"Ví dụ frame {start}, group/điểm hoặc skeleton: {examples}")


def tuychon_dms_mar_kich_ban(L, emit):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    for clip, rows in L["frames"].items():
        high = []
        for row in rows:
            if row.get("mouth") not in ("closed", "talk"):
                continue
            frame = int(row["frame"])
            groups = _theo_nhom(L["diem"].get((clip, frame), ()))
            if len(groups) == 1:
                value = mar(_diem_co_toa_do(next(iter(groups.values()))))
                if value is not None and value >= MAR_RAO_SOAT:
                    high.append(frame)
        _bao_doan(emit, clip, "mar_vs_nhan", high,
                  "MAR cao khi nhãn mouth là closed/talk; đối chiếu video và điểm môi.",
                  bai="DMS / Bài 3", minimum=10)

    clips = L["frames"].keys() | L["events"].keys()
    seen = set()
    for record in L["manifest"]:
        clip = PurePosixPath(record["file"].replace("\\", "/")).stem
        if clip not in clips or clip in seen:
            continue
        scenario = L["kich_ban"].get(record["scenario"], {})
        expected = _so_su_kien(scenario.get("su_kien_ky_vong", ""))
        if expected is None:
            continue
        seen.add(clip)
        actual = Counter(row["event"] for row in L["events"].get(clip, ())
                         if row["event"] in SU_KIEN)
        differences = [f"{name}: {actual[name]}/{expected.get(name, 0)}"
                       for name in SU_KIEN if actual[name] != expected.get(name, 0)]
        if differences:
            emit("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 "Số sự kiện đã gán/kỳ vọng: " + ", ".join(differences))


def _so_su_kien(raw):
    if raw.strip() == "-":
        return {}
    counts = {}
    for item in raw.split(";"):
        name, _, value = item.partition("=")
        name, value = name.strip(), value.strip()
        if name not in SU_KIEN or name in counts or not value.isdecimal():
            return None
        counts[name] = int(value)
    return counts


def tuychon_bai3_vi_tri(L, emit):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, rows in L["frames"].items():
        outside, jumps, order = [], [], []
        previous = None
        for row in rows:
            frame = int(row["frame"])
            box = _toa_do(row, ("face_x1", "face_y1", "face_x2", "face_y2"))
            raw_groups = _theo_nhom(L["diem"].get((clip, frame), ()))
            groups = {group: _diem_co_toa_do(points) for group, points in raw_groups.items()}
            valid_box = box is not None and box[0] < box[2] and box[1] < box[3]
            for group, points in groups.items():
                if valid_box:
                    x1, y1, x2, y2 = box
                    located = _diem_co_toa_do(raw_groups[group], visible_only=False)
                    if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x, y in located.values()):
                        outside.append(frame)
                centers = [_tam(points, SKELETON[name], NGUONG_VISIBLE[name])
                           for name in ("mattrai", "matphai", "songmui", "moingoai")]
                if all(centers):
                    left, right, nose, mouth = centers
                    if not (max(left[1], right[1]) < nose[1] < mouth[1]):
                        order.append(frame)
                if previous is not None and previous[0] + 1 == frame and previous[1] is not None:
                    before = previous[2].get(group, {})
                    if _skeleton_nhay(before, points, previous[1]):
                        jumps.append(frame)
            previous = (frame, box[2] - box[0] if valid_box else None, groups)

        _bao_doan(emit, clip, "diem_ngoai_hop", outside,
                  "Có điểm được gán tọa độ ngoài hộp mặt, kể cả điểm Occluded.")
        _bao_doan(emit, clip, "nhay_diem", jumps,
                  "Tâm skeleton dịch >10% bề rộng hộp mặt frame trước, xét các ID Visible chung.")
        _bao_doan(emit, clip, "thu_tu_doc", order,
                  "Tâm mắt–mũi–miệng lệch thứ tự dọc; ngửa mặt có thể hợp lệ.", muc="thap")


def _skeleton_nhay(before, after, width):
    for skeleton, ids in SKELETON.items():
        shared = [p for p in ids if p in before and p in after]
        if len(shared) < NGUONG_VISIBLE[skeleton]:
            continue
        a = _tam(before, shared, len(shared))
        b = _tam(after, shared, len(shared))
        distance = math.dist(a, b)
        limit = 0.10 * width
        if distance > limit and not math.isclose(distance, limit, rel_tol=1e-9):
            return True
    return False
