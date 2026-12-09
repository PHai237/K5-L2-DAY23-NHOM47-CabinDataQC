"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.

Checker được tách theo ownership; xem team/README.md.
"""
import argparse
import csv
import json
import os
from collections import Counter, defaultdict

from cabin_chuan import doc_csv, doc_coco
from qc_common import COT_REPORT, tao_co
import qc_hoso
import qc_dms
import qc_oms
from qc_dms import gop_frame, diem_dung_duoc  # compatibility re-exports

# Chỉ dành cho API cũ/test cũ. Luồng CLI dùng collector cục bộ trong run_checks().
FLAGS = []


def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(tao_co(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet))


def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L


def hoso_danh_tinh_co_ban(L):
    """Wrapper API cũ; implementation/docstring tại qc_hoso.hoso_danh_tinh_co_ban."""
    return qc_hoso.hoso_danh_tinh_co_ban(L, flag)


def hoso_thieu_phieu_co_ban(L):
    """Wrapper API cũ; implementation/docstring tại qc_hoso.hoso_thieu_phieu_co_ban."""
    return qc_hoso.hoso_thieu_phieu_co_ban(L, flag)


def todo1_hoso_phieu(L):
    """Wrapper API cũ; implementation/docstring tại qc_hoso.todo1_hoso_phieu."""
    return qc_hoso.todo1_hoso_phieu(L, flag)


def todo2_hoso_chia_tap_ma_tran(L):
    """Wrapper API cũ; implementation/docstring tại qc_hoso.todo2_hoso_chia_tap_ma_tran."""
    return qc_hoso.todo2_hoso_chia_tap_ma_tran(L, flag)


def tuychon_danh_tinh_nang_cao(L):
    """Wrapper API cũ; implementation/docstring tại qc_hoso.tuychon_danh_tinh_nang_cao."""
    return qc_hoso.tuychon_danh_tinh_nang_cao(L, flag)


def dms_bang_su_kien(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.dms_bang_su_kien."""
    return qc_dms.dms_bang_su_kien(L, flag)


def todo3_dms_su_kien_vs_frame(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.todo3_dms_su_kien_vs_frame."""
    return qc_dms.todo3_dms_su_kien_vs_frame(L, flag)


def todo4_dms_ear(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.todo4_dms_ear."""
    return qc_dms.todo4_dms_ear(L, flag)


def todo5_bai3_cau_truc(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.todo5_bai3_cau_truc."""
    return qc_dms.todo5_bai3_cau_truc(L, flag)


def tuychon_dms_mar_kich_ban(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.tuychon_dms_mar_kich_ban."""
    return qc_dms.tuychon_dms_mar_kich_ban(L, flag)


def tuychon_bai3_vi_tri(L):
    """Wrapper API cũ; implementation/docstring tại qc_dms.tuychon_bai3_vi_tri."""
    return qc_dms.tuychon_bai3_vi_tri(L, flag)


def oms_bai1_co_ban(L):
    """Wrapper API cũ; implementation/docstring tại qc_oms.oms_bai1_co_ban."""
    return qc_oms.oms_bai1_co_ban(L, flag)


def todo6_bai2_mat_na(L):
    """Wrapper API cũ; implementation/docstring tại qc_oms.todo6_bai2_mat_na."""
    return qc_oms.todo6_bai2_mat_na(L, flag)


def todo7_bai4_pose(L):
    """Wrapper API cũ; implementation/docstring tại qc_oms.todo7_bai4_pose."""
    return qc_oms.todo7_bai4_pose(L, flag)


def tuychon_oms_nang_cao(L):
    """Wrapper API cũ; implementation/docstring tại qc_oms.tuychon_oms_nang_cao."""
    return qc_oms.tuychon_oms_nang_cao(L, flag)


def run_checks(L):
    """Một lần chạy có collector riêng; không sửa FLAGS hoặc dữ liệu L."""
    rows = []

    def emit(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
        rows.append(tao_co(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet))

    # Bốn checker cơ bản giữ thứ tự gốc. Dispatcher hồ sơ sở hữu việc thay thế.
    # Không gọi todo1/optional danh tính lần thứ hai ngoài dispatcher.
    for fn in (qc_hoso.kiem_danh_tinh, qc_hoso.kiem_phieu,
               qc_dms.dms_bang_su_kien, qc_oms.oms_bai1_co_ban,
               qc_hoso.todo2_hoso_chia_tap_ma_tran,
               qc_dms.todo3_dms_su_kien_vs_frame, qc_dms.todo4_dms_ear,
               qc_dms.todo5_bai3_cau_truc, qc_oms.todo6_bai2_mat_na,
               qc_oms.todo7_bai4_pose, qc_dms.tuychon_dms_mar_kich_ban,
               qc_oms.tuychon_oms_nang_cao, qc_dms.tuychon_bai3_vi_tri):
        fn(L, emit)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    rows = run_checks(nap_lo(a.lo))
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COT_REPORT)
        w.writeheader(); w.writerows(rows)
    c = Counter((x["phan"], x["quy_tac"]) for x in rows)
    print(f"{len(rows)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")


if __name__ == "__main__":
    main()
