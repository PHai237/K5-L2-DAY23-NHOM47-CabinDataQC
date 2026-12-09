"""QC OMS — nhận L chỉ đọc và callback emit; ownership xem team/OWNERSHIP.md.

Triển khai oms_bai1_co_ban (giữ nguyên), todo6_bai2_mat_na, todo7_bai4_pose và
tuychon_oms_nang_cao theo guideline Day 22–23 và docs/ma-quy-tac.md.
"""
from collections import defaultdict
import math

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GHE, THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE)


def _parse_float(val):
    if val is None or isinstance(val, bool):
        return None
    text = str(val).strip()
    if not text:
        return None
    try:
        num = float(text)
    except ValueError:
        return None
    return num if math.isfinite(num) else None


def _is_flag_one(val):
    if isinstance(val, bool):
        return val
    if val is None:
        return False
    return str(val).strip() == "1"


def _is_visible(pt_row):
    """Visible cần có tọa độ hợp lệ và không occluded, không outside."""
    if not pt_row:
        return False
    if _is_flag_one(pt_row.get("occluded")) or _is_flag_one(pt_row.get("outside")):
        return False
    return _parse_float(pt_row.get("x")) is not None and _parse_float(pt_row.get("y")) is not None


def _point_xy(pt_row):
    if not _is_visible(pt_row):
        return None
    return (_parse_float(pt_row.get("x")), _parse_float(pt_row.get("y")))


def _image_sizes(L):
    sizes = {}
    coco = L.get("coco") or {}
    for im in coco.get("images") or ():
        img_id = im.get("id")
        w = im.get("width")
        h = im.get("height")
        if img_id is not None and isinstance(w, (int, float)) and isinstance(h, (int, float)) and w > 0 and h > 0:
            sizes[img_id] = (int(w), int(h))
    return sizes


def _resolve_canvas_size(img, anns, pose_map, sizes):
    """Lấy kích thước ảnh từ COCO images; fallback theo tọa độ lớn nhất nếu fixture tối giản."""
    if img in sizes:
        return sizes[img]
    max_x, max_y = 0.0, 0.0
    for a in anns:
        seg = a.get("segmentation")
        if isinstance(seg, list):
            for poly in seg:
                if isinstance(poly, (list, tuple)) and len(poly) >= 6:
                    for i in range(0, len(poly) - 1, 2):
                        px, py = _parse_float(poly[i]), _parse_float(poly[i + 1])
                        if px is not None and px > max_x:
                            max_x = px
                        if py is not None and py > max_y:
                            max_y = py
        bbox = a.get("bbox")
        if isinstance(bbox, (list, tuple)) and len(bbox) == 4:
            bx, by = _parse_float(bbox[0]), _parse_float(bbox[1])
            bw, bh = _parse_float(bbox[2]), _parse_float(bbox[3])
            if bx is not None and bw is not None and bx + bw > max_x:
                max_x = bx + bw
            if by is not None and bh is not None and by + bh > max_y:
                max_y = by + bh
        pts = pose_map.get(a.get("id"))
        if pts:
            for r in pts.values():
                xy = _point_xy(r)
                if xy is not None:
                    if xy[0] > max_x:
                        max_x = xy[0]
                    if xy[1] > max_y:
                        max_y = xy[1]
    return max(1, int(math.ceil(max_x)) + 2), max(1, int(math.ceil(max_y)) + 2)


def _rasterize_mask(segmentation, width, height):
    """Vẽ danh sách polygon COCO ra mặt nạ nhị phân (height, width); tính cả pixel biên."""
    if not isinstance(segmentation, list) or not segmentation or width <= 0 or height <= 0:
        return np.zeros((max(1, height), max(1, width)), dtype=bool), 0
    im = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(im)
    has_poly = False
    for poly in segmentation:
        if not isinstance(poly, (list, tuple)) or len(poly) < 6:
            continue
        pts = []
        valid = True
        for i in range(0, len(poly) - 1, 2):
            px, py = _parse_float(poly[i]), _parse_float(poly[i + 1])
            if px is None or py is None:
                valid = False
                break
            pts.append((px, py))
        if valid and len(pts) >= 3:
            draw.polygon(pts, fill=1, outline=1)
            has_poly = True
    if not has_poly:
        return np.zeros((height, width), dtype=bool), 0
    mask = np.asarray(im, dtype=np.uint8) > 0
    return mask, int(mask.sum())


def _point_in_mask(mask, x, y):
    h, w = mask.shape
    ix = int(round(x))
    iy = int(round(y))
    return 0 <= ix < w and 0 <= iy < h and bool(mask[iy, ix])


def _box_center_in_box(inner_bbox, outer_bbox):
    if (not isinstance(inner_bbox, (list, tuple)) or len(inner_bbox) != 4
            or not isinstance(outer_bbox, (list, tuple)) or len(outer_bbox) != 4):
        return False
    ix, iy, iw, ih = (_parse_float(v) for v in inner_bbox)
    ox, oy, ow, oh = (_parse_float(v) for v in outer_bbox)
    if None in (ix, iy, iw, ih, ox, oy, ow, oh) or iw <= 0 or ih <= 0 or ow <= 0 or oh <= 0:
        return False
    cx = ix + iw / 2.0
    cy = iy + ih / 2.0
    return ox <= cx <= ox + ow and oy <= cy <= oy + oh


def _seat_for_point(x, y, vung_ghe):
    if not vung_ghe:
        return None
    for seat, rect in vung_ghe.items():
        if not isinstance(rect, (list, tuple)) or len(rect) != 4:
            continue
        x1, y1, x2, y2 = (_parse_float(v) for v in rect)
        if None in (x1, y1, x2, y2):
            continue
        if x1 <= x <= x2 and y1 <= y <= y2:
            return seat
    return None


def oms_bai1_co_ban(L, emit):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                emit("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                emit("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                emit("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")


def todo6_bai2_mat_na(L, emit):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L.get("ten_lop") or {}
    anh = L.get("anh") or {}
    pose_map = L.get("pose") or {}
    sizes = _image_sizes(L)

    for img, anns in anh.items():
        persons = [a for a in anns if ten.get(a.get("category_id")) == "person"]
        belts = [a for a in anns if ten.get(a.get("category_id")) == "seatbelt"]

        belt_masks = []
        if belts:
            w, h = _resolve_canvas_size(img, anns, pose_map, sizes)
            for b in belts:
                mask, area = _rasterize_mask(b.get("segmentation"), w, h)
                belt_masks.append((b, mask, area))

        # 1. person belt=fastened mà ghế đó không có mặt nạ part=diagonal hợp lệ
        diag_seats = {
            b.get("attributes", {}).get("seat")
            for b, _, area in belt_masks
            if b.get("attributes", {}).get("part") == "diagonal"
            and b.get("attributes", {}).get("seat")
            and area > 0
        }
        for p in persons:
            at = p.get("attributes") or {}
            seat = at.get("seat")
            if at.get("belt") == "fastened" and seat and seat not in diag_seats:
                emit(
                    "oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                    f"ghế {seat} belt=fastened nhưng thiếu mặt nạ diagonal",
                )

        # 2. cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay
        diag_masks = [
            (b, mask)
            for b, mask, area in belt_masks
            if b.get("attributes", {}).get("part") == "diagonal" and area > 0
        ]
        if diag_masks:
            for p in persons:
                pts = pose_map.get(p["id"])
                if not pts:
                    continue
                wrists = []
                for pid in (10, 11):
                    xy = _point_xy(pts.get(pid))
                    if xy is not None:
                        wrists.append((pid, xy))
                if not wrists:
                    continue
                for b, mask in diag_masks:
                    covered = [pid for pid, (wx, wy) in wrists if _point_in_mask(mask, wx, wy)]
                    if covered:
                        emit(
                            "oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                            f"mặt nạ diagonal phủ cổ tay Visible {covered}",
                        )

        # 3. hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn (chỉ kiểm mỗi cặp 1 lần)
        for i in range(len(belt_masks)):
            b_i, mask_i, area_i = belt_masks[i]
            if area_i <= 0:
                continue
            for j in range(i + 1, len(belt_masks)):
                b_j, mask_j, area_j = belt_masks[j]
                if area_j <= 0:
                    continue
                min_area = min(area_i, area_j)
                inter = int(np.logical_and(mask_i, mask_j).sum())
                if inter * 10 > 3 * min_area:
                    ratio = inter / min_area
                    emit(
                        "oms", img, f"ann={b_i['id']};{b_j['id']}", "mat_na_trung", "cao", "Bài 2",
                        f"hai mặt nạ trùng {ratio:.1%} ({inter}/{min_area} px) > 30%",
                    )


def todo7_bai4_pose(L, emit):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L.get("ten_lop") or {}
    anh = L.get("anh") or {}
    pose_map = L.get("pose") or {}

    for img, anns in anh.items():
        for a in anns:
            if ten.get(a.get("category_id")) != "person":
                continue
            pid = a["id"]
            pts = pose_map.get(pid)
            if not pts:
                emit("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue

            # 1. điểm vừa occluded=1 vừa outside=1
            occ_out = [
                pt for pt, r in sorted(pts.items())
                if _is_flag_one(r.get("occluded")) and _is_flag_one(r.get("outside"))
            ]
            if occ_out:
                emit(
                    "oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                    f"điểm vừa occluded=1 vừa outside=1: {occ_out}",
                )

            # 2. dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5)
            visible_pts = [pt for pt, r in pts.items() if _is_visible(r)]
            has_head = any(pt in MOC_DAU for pt in visible_pts)
            has_uncertain_scope = any(
                str(r.get("scope", "")).strip() == "UNCERTAIN_SCOPE" for r in pts.values()
            )
            if has_head and len(visible_pts) < NGUONG_POSE_VISIBLE and not has_uncertain_scope:
                emit(
                    "oms", img, f"ann={pid}", "pose_thieu_scope", "tb", "Bài 4",
                    f"chỉ có {len(visible_pts)} điểm Visible (< {NGUONG_POSE_VISIBLE}), còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE",
                )

            # 3. L/R theo ảnh: x(7) < x(6) (vai) và x(13) < x(12) (hông). Không kiểm cổ tay.
            inverted = []
            p6, p7 = _point_xy(pts.get(6)), _point_xy(pts.get(7))
            if p6 is not None and p7 is not None and p7[0] > p6[0]:
                inverted.append(f"vai x(7)={p7[0]:.1f} > x(6)={p6[0]:.1f}")
            p12, p13 = _point_xy(pts.get(12)), _point_xy(pts.get(13))
            if p12 is not None and p13 is not None and p13[0] > p12[0]:
                inverted.append(f"hông x(13)={p13[0]:.1f} > x(12)={p12[0]:.1f}")
            if inverted:
                emit(
                    "oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                    "đảo trái/phải theo ảnh: " + "; ".join(inverted),
                )


def tuychon_oms_nang_cao(L, emit):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L.get("ten_lop") or {}
    anh = L.get("anh") or {}
    pose_map = L.get("pose") or {}
    vung_ghe = L.get("vung_ghe") or {}
    sizes = _image_sizes(L)

    for img, anns in anh.items():
        persons = [a for a in anns if ten.get(a.get("category_id")) == "person"]
        child_seats = [a for a in anns if ten.get(a.get("category_id")) == "child_seat"]
        belts = [a for a in anns if ten.get(a.get("category_id")) == "seatbelt"]

        # Ghế đã có mặt nạ dây nhìn thấy thật (rasterize trên canvas ảnh có area > 0 pixel)
        belt_seats = set()
        if belts:
            w, h = _resolve_canvas_size(img, anns, pose_map, sizes)
            for b in belts:
                b_seat = (b.get("attributes") or {}).get("seat")
                if not b_seat:
                    continue
                _, area = _rasterize_mask(b.get("segmentation"), w, h)
                if area > 0:
                    belt_seats.add(b_seat)

        for p in persons:
            pid = p["id"]
            at = p.get("attributes") or {}
            seat = at.get("seat")
            pts = pose_map.get(pid) or {}

            # 1. seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào)
            p12, p13 = _point_xy(pts.get(12)), _point_xy(pts.get(13))
            if seat and p12 is not None and p13 is not None:
                mx = (p12[0] + p13[0]) / 2.0
                my = (p12[1] + p13[1]) / 2.0
                hip_seat = _seat_for_point(mx, my, vung_ghe)
                if hip_seat and hip_seat != seat:
                    emit(
                        "oms", img, f"ann={pid}", "seat_theo_hong", "tb", "OMS nâng cao",
                        f"seat={seat} nhưng trung điểm hông ({mx:.1f},{my:.1f}) thuộc vùng {hip_seat}",
                    )

            # 2. belt=fastened mà hai vai không Visible và không có mặt nạ dây ở ghế đó
            if at.get("belt") == "fastened":
                s6_vis = _is_visible(pts.get(6))
                s7_vis = _is_visible(pts.get(7))
                has_belt_mask = bool(seat and seat in belt_seats)
                if not s6_vis and not s7_vis and not has_belt_mask:
                    emit(
                        "oms", img, f"ann={pid}", "belt_khong_can_cu", "tb", "OMS nâng cao",
                        f"ghế {seat or '?'} belt=fastened nhưng hai vai không Visible và không có mặt nạ dây",
                    )

        # 3 & 4. Quan hệ person <-> child_seat
        for cs in child_seats:
            cs_seat = (cs.get("attributes") or {}).get("seat")
            cs_bbox = cs.get("bbox")
            has_child = False
            for p in persons:
                p_at = p.get("attributes") or {}
                p_seat = p_at.get("seat")
                inside = _box_center_in_box(p.get("bbox"), cs_bbox)
                if inside and cs_seat and p_seat and p_seat != cs_seat:
                    emit(
                        "oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "OMS nâng cao",
                        f"person ghế {p_seat} nằm trong box child_seat ghế {cs_seat}",
                    )
                if p_at.get("age") == "child" and (inside or (not cs_bbox and cs_seat and p_seat == cs_seat)):
                    has_child = True
            if not has_child:
                emit(
                    "oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "OMS nâng cao",
                    f"child_seat ghế {cs_seat or '?'} không có person age=child (ứng viên: mở ảnh phân biệt ghế trống hay thiếu nhãn trẻ)",
                )
