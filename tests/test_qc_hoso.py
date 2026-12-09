"""Domain tests cho src/qc_hoso.py (Dương). Fixture nhỏ tự dựng, không đọc dữ liệu lô/đáp án."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import qc_hoso

TICKS = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")


def clip(file, pid, source="real", cid="", light="ngay", ghi_chu="", scenario="DMS-01"):
    return {"file": file, "person_id": pid, "scenario": scenario, "camera": "guong",
            "light": light, "source": source, "consent_id": cid, "ghi_chu": ghi_chu}


def phieu(cid, pid, **over):
    row = {"consent_id": cid, "person_id": pid, "phien_ban": "v2",
           "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": ""}
    row.update({t: "1" for t in TICKS})
    row.update(over)
    return row


def lo(manifest, phieu_rows=(), nguoi=None, chia_tap=None, muc_tieu=None):
    return {"manifest": list(manifest),
            "phieu": {p["consent_id"]: p for p in phieu_rows},
            "nguoi": nguoi or {},
            "chia_tap": chia_tap or {},
            "muc_tieu": muc_tieu or {"muc_tieu_moi_o": 1, "hang": [], "cot": []}}


def chay(fn, L):
    out = []
    fn(L, lambda *a: out.append(a))
    return out


def ma(rows):
    return [(r[1], r[2], r[3]) for r in rows]


class ConsentTodo1Test(unittest.TestCase):
    def run1(self, manifest, phieu_rows=()):
        L = lo(manifest, phieu_rows)
        before = deepcopy(L)
        rows = chay(qc_hoso.todo1_hoso_phieu, L)
        self.assertEqual(L, before, "checker không được mutate L")
        for r in rows:
            self.assertEqual(len(r), 7)
            self.assertEqual((r[0], r[4], r[5]), ("hoso", "cao", "Ô 2"))
        return rows

    def test_real_thieu_phieu(self):
        rows = self.run1([clip("a.mp4", "P1", cid="", ghi_chu="đã đồng ý miệng")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "thieu_phieu")])
        self.assertIn("không thay phiếu", rows[0][6])

    def test_ma_phieu_khong_ton_tai(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C9")], [phieu("C1", "P1")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_ton_tai")])

    def test_phieu_sai_nguoi(self):
        rows = self.run1([clip("a.mp4", "P2", cid="C1")], [phieu("C1", "P1")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_sai_nguoi")])

    def test_phieu_da_rut(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C1")],
                         [phieu("C1", "P1", trang_thai="da_rut", ngay_rut="2026-12-01")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_hop_le")])
        self.assertIn("da_rut", rows[0][6])

    def test_thieu_tung_tick(self):
        for t in TICKS:
            with self.subTest(tick=t):
                rows = self.run1([clip("a.mp4", "P1", cid="C1")], [phieu("C1", "P1", **{t: "0"})])
                self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_hop_le")])
                self.assertIn(t, rows[0][6])

    def test_tick_trong_cung_la_chua_tick(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C1")], [phieu("C1", "P1", lien_he="")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_hop_le")])

    def test_nguoi_tick_khong_phai_nguoi_tham_gia(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C1")], [phieu("C1", "P1", nguoi_tick="nhan_vien")])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_hop_le")])
        self.assertIn("nhan_vien", rows[0][6])

    def test_nhieu_ly_do_gop_mot_co(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C1")],
                         [phieu("C1", "P1", du_lieu="0", nguoi_tick="nhan_vien", trang_thai="da_rut")])
        self.assertEqual(len(rows), 1)
        for s in ("du_lieu", "nhan_vien", "da_rut"):
            self.assertIn(s, rows[0][6])

    def test_doi_chung_phieu_hop_le_khong_co(self):
        self.assertEqual(self.run1([clip("a.mp4", "P1", cid="C1")], [phieu("C1", "P1")]), [])

    def test_doi_chung_synthetic_khong_can_phieu(self):
        self.assertEqual(self.run1([clip("syn.png", "SYN-1", source="synth", cid="")]), [])

    def test_source_trong_hoac_la_khong_doi_phieu(self):
        self.assertEqual(self.run1([clip("x.mp4", "P1", source="", cid=""),
                                    clip("y.mp4", "P1", source="unknown", cid="")]), [])

    def test_khoang_trang_khong_gay_co_nham(self):
        rows = self.run1([clip("a.mp4", " P1 ", source=" real ", cid=" C1 ")],
                         [phieu("C1", "P1", muc_dich=" 1 ")])
        self.assertEqual(rows, [])

    def test_bao_theo_tung_file_cung_phieu(self):
        rows = self.run1([clip("a.mp4", "P1", cid="C1"), clip("b.mp4", "P1", cid="C1")],
                         [phieu("C1", "P1", trang_thai="da_rut")])
        self.assertEqual([r[1] for r in rows], ["a.mp4", "b.mp4"])

    def test_thieu_cot_tick_bao_ro_khong_bia(self):
        p = phieu("C1", "P1")
        del p["don_vi"]
        rows = self.run1([clip("a.mp4", "P1", cid="C1")], [p])
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "phieu_khong_hop_le")])
        self.assertIn("không có cột tick don_vi", rows[0][6])

    def test_thieu_bang_phieu_bao_loi_ro(self):
        with self.assertRaisesRegex(ValueError, "phieu"):
            qc_hoso.todo1_hoso_phieu({"manifest": []}, lambda *a: None)


class SplitMatrixTodo2Test(unittest.TestCase):
    NGUOI = {"P1": {"person_id": "P1", "phu_kien": "kinh"},
             "P2": {"person_id": "P2", "phu_kien": "khong"},
             "SYN-1": {"person_id": "SYN-1", "phu_kien": "kinh"}}

    def run2(self, manifest, chia_tap, muc_tieu=None, nguoi=None):
        L = lo(manifest, nguoi=self.NGUOI if nguoi is None else nguoi, chia_tap=chia_tap,
               muc_tieu=muc_tieu)
        before = deepcopy(L)
        rows = chay(qc_hoso.todo2_hoso_chia_tap_ma_tran, L)
        self.assertEqual(L, before)
        return rows

    def test_synthetic_o_test_bi_co(self):
        rows = self.run2([clip("s1.png", "SYN-1", source="synth")], {"s1.png": "test"})
        self.assertEqual(ma(rows), [("s1.png", "split", "synth_trong_test")])
        self.assertEqual((rows[0][4], rows[0][5]), ("cao", "Ô 3"))

    def test_doi_chung_synthetic_o_train(self):
        self.assertEqual(self.run2([clip("s1.png", "SYN-1", source="synth")], {"s1.png": "train"}), [])

    def test_ro_ri_nguoi_train_va_test(self):
        m = [clip("a.mp4", "P1"), clip("b.mp4", "P1"), clip("c.mp4", "P1")]
        rows = self.run2(m, {"a.mp4": "train", "b.mp4": "test", "c.mp4": "test"})
        self.assertEqual(ma(rows), [("P1", "split", "ro_ri_nguoi")])
        self.assertIn("1 clip train và 2 clip test", rows[0][6])

    def test_doi_chung_nhieu_clip_cung_tap(self):
        m = [clip("a.mp4", "P1"), clip("b.mp4", "P1"), clip("c.mp4", "P2"), clip("d.mp4", "P2")]
        self.assertEqual(self.run2(m, {"a.mp4": "train", "b.mp4": "train",
                                       "c.mp4": "test", "d.mp4": "test"}), [])

    def test_file_khong_co_trong_chia_tap_khong_suy_doan(self):
        m = [clip("a.mp4", "P1"), clip("s.png", "SYN-1", source="synth")]
        self.assertEqual(self.run2(m, {"a.mp4": "train"}), [])

    def test_split_khac_train_test_khong_tinh_ro_ri(self):
        m = [clip("a.mp4", "P1"), clip("b.mp4", "P1")]
        self.assertEqual(self.run2(m, {"a.mp4": "train", "b.mp4": "val"}), [])

    MT = {"muc_tieu_moi_o": 2, "hang": ["kinh", "khong"], "cot": ["ngay", "ham"]}

    def o_thieu(self, rows):
        return {r[2]: r[6] for r in rows if r[3] == "o_thieu"}

    def test_ma_tran_bien_muc_tieu(self):
        # kinh|ngay = 1 (mục tiêu-1), kinh|ham = 2 (bằng), khong|ngay = 3 (mục tiêu+1), khong|ham = 0
        m = [clip("a.mp4", "P1", light="ngay"),
             clip("b.mp4", "P1", light="ham"), clip("c.mp4", "P1", light="ham"),
             clip("d.mp4", "P2", light="ngay"), clip("e.mp4", "P2", light="ngay"),
             clip("f.mp4", "P2", light="ngay")]
        rows = self.run2(m, {}, self.MT)
        self.assertEqual(sorted(self.o_thieu(rows)), ["khong|ham", "kinh|ngay"])
        for r in rows:
            self.assertEqual((r[0], r[1], r[3], r[4], r[5]), ("hoso", "ma_tran", "o_thieu", "tb", "Ô 1"))
        self.assertIn("1/2", self.o_thieu(rows)["kinh|ngay"])
        self.assertIn("0/2", self.o_thieu(rows)["khong|ham"])

    def test_ma_tran_duyet_du_o_theo_json(self):
        rows = self.run2([], {}, {"muc_tieu_moi_o": 1, "hang": ["a", "b", "c"], "cot": ["x", "y"]})
        self.assertEqual([r[2] for r in rows], ["a|x", "a|y", "b|x", "b|y", "c|x", "c|y"])

    def test_ma_tran_khong_dem_synthetic(self):
        m = [clip("a.mp4", "P1", light="ngay"), clip("s.png", "SYN-1", source="synth", light="ngay")]
        rows = self.run2(m, {}, {"muc_tieu_moi_o": 2, "hang": ["kinh"], "cot": ["ngay"]})
        self.assertEqual(list(self.o_thieu(rows)), ["kinh|ngay"])
        self.assertIn("1/2", rows[0][6])

    def test_ma_tran_dem_theo_file_khong_dem_dong_lap(self):
        m = [clip("a.mp4", "P1", light="ngay"), clip("a.mp4", "P1", light="ngay")]
        rows = self.run2(m, {}, {"muc_tieu_moi_o": 2, "hang": ["kinh"], "cot": ["ngay"]})
        self.assertIn("1/2", rows[0][6])

    def test_ma_tran_nguoi_khong_co_trong_bang_khong_bia_phu_kien(self):
        m = [clip("a.mp4", "P404", light="ngay")]
        rows = self.run2(m, {}, {"muc_tieu_moi_o": 1, "hang": ["kinh", "khong"], "cot": ["ngay"]})
        self.assertEqual(sorted(self.o_thieu(rows)), ["khong|ngay", "kinh|ngay"])

    def test_muc_tieu_thieu_khoa_bao_loi_ro(self):
        with self.assertRaisesRegex(ValueError, "muc_tieu_moi_o"):
            self.run2([], {}, {"hang": [], "cot": []})


class IdentityAdvancedTest(unittest.TestCase):
    def run3(self, *manifest):
        L = lo(manifest)
        before = deepcopy(L)
        rows = chay(qc_hoso.tuychon_danh_tinh_nang_cao, L)
        self.assertEqual(L, before)
        for r in rows:
            self.assertEqual((r[0], r[4], r[5]), ("hoso", "cao", "Ô 2"))
        return ma(rows)

    def test_ten_co_ban_chu_hoa_gach_duoi(self):
        self.assertEqual(self.run3(clip("Le_Thi_Hoa_dms02.mp4", "P1", cid="C1")),
                         [("Le_Thi_Hoa_dms02.mp4", "file", "danh_tinh_ten")])

    def test_ten_nang_cao_chu_thuong_dau_cham(self):
        self.assertEqual(self.run3(clip("tran.thi.binh_dms03.mp4", "P1")),
                         [("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao")])

    def test_ten_trong_ghi_chu(self):
        self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu="nguoi thu: nguyen-van-an")),
                         [("cab_1.mp4", "ghi_chu", "danh_tinh_ten_nang_cao")])

    def test_gps_co_toa_do(self):
        self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu="GPS 10.1234,106.5678")),
                         [("cab_1.mp4", "ghi_chu", "danh_tinh_gps")])

    def test_toa_do_khong_chu_gps(self):
        self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu="bãi thử 21.0100, 105.7000")),
                         [("cab_1.mp4", "ghi_chu", "danh_tinh_gps_nang_cao")])

    def test_toa_do_do_phut(self):
        self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu="vị trí 21°01'47\" N")),
                         [("cab_1.mp4", "ghi_chu", "danh_tinh_gps_nang_cao")])

    def test_bien_so(self):
        for bs in ("30A-512.34", "51G-12345", "29AB-123.45"):
            with self.subTest(bs=bs):
                self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu=f"xe {bs}, cửa trái")),
                                 [("cab_1.mp4", "ghi_chu", "danh_tinh_bien_so")])

    def test_false_positive_regression_gps_tat(self):
        # bản cơ bản cờ mọi chữ GPS; không có toạ độ thì không lộ vị trí
        m = clip("cab_1.mp4", "P1", ghi_chu="GPS tắt khi thu")
        basic = chay(qc_hoso.hoso_danh_tinh_co_ban, lo([m]))
        self.assertEqual(len(basic), 1)
        self.assertEqual(self.run3(m), [])

    def test_doi_chung_khong_co_danh_tinh(self):
        self.assertEqual(self.run3(clip("cab_2001.mp4", "P1", ghi_chu="phiếu gửi sau"),
                                   clip("syn_0001.png", "SYN-1", source="synth"),
                                   clip("cab_2.mp4", "P1", ghi_chu="ngày 2026-12-01, DMS-02, v2.1"),
                                   clip("cab_3.mp4", "P1", ghi_chu="ho_so xe, do_kinh")), [])

    def test_nhieu_loai_cung_dong_va_hai_cot(self):
        got = self.run3(clip("Pham_Van_Long.mp4", "P1", ghi_chu="Pham_Van_Long GPS 10.1234,106.5678 xe 30A-512.34"))
        self.assertEqual(got, [("Pham_Van_Long.mp4", "file+ghi_chu", "danh_tinh_ten"),
                               ("Pham_Van_Long.mp4", "ghi_chu", "danh_tinh_gps"),
                               ("Pham_Van_Long.mp4", "ghi_chu", "danh_tinh_bien_so")])

    def test_advanced_bao_phu_moi_ca_dung_cua_basic(self):
        # mọi ca basic bắt đúng (tên Ho_Ten, GPS kèm toạ độ) advanced vẫn bắt
        cases = [clip("Nguyen_Van_An_ngap.mp4", "P1"), clip("cab_1.mp4", "P1", ghi_chu="GPS 21.0285,105.8542")]
        for m in cases:
            with self.subTest(file=m["file"]):
                self.assertEqual(len(chay(qc_hoso.hoso_danh_tinh_co_ban, lo([m]))), 1)
                self.assertEqual(len(self.run3(m)), 1)

    def test_toa_do_ngoai_mien_khong_co(self):
        self.assertEqual(self.run3(clip("cab_1.mp4", "P1", ghi_chu="đo 95.1234, 200.5678")), [])

    def test_gioi_han_ma_giong_ten_nguoi(self):
        # Giới hạn đã biết: mã kỹ thuật có dạng Ho_Ten hoặc họ + 2 tiếng vẫn bị cờ (cần người kiểm)
        self.assertEqual(self.run3(clip("Ban_Dem_test.mp4", "P1")),
                         [("Ban_Dem_test.mp4", "file", "danh_tinh_ten")])


class DispatcherRouteTest(unittest.TestCase):
    def test_mode_da_bat_sau_khi_hoan_tat(self):
        self.assertEqual(qc_hoso.CONSENT_MODE, "todo1")
        self.assertEqual(qc_hoso.IDENTITY_MODE, "advanced")

    def test_kiem_phieu_chi_chay_mot_ban(self):
        L = lo([clip("a.mp4", "P1", cid="")])
        rows = chay(qc_hoso.kiem_phieu, L)
        self.assertEqual(ma(rows), [("a.mp4", "consent_id", "thieu_phieu")])
        with patch.object(qc_hoso, "hoso_thieu_phieu_co_ban") as basic:
            chay(qc_hoso.kiem_phieu, L)
            basic.assert_not_called()

    def test_kiem_danh_tinh_chi_chay_mot_ban(self):
        L = lo([clip("Le_Thi_Hoa.mp4", "P1", ghi_chu="GPS tắt")])
        rows = chay(qc_hoso.kiem_danh_tinh, L)
        self.assertEqual(ma(rows), [("Le_Thi_Hoa.mp4", "file", "danh_tinh_ten")])
        with patch.object(qc_hoso, "hoso_danh_tinh_co_ban") as basic:
            chay(qc_hoso.kiem_danh_tinh, L)
            basic.assert_not_called()

    def test_khong_co_khong_phai_fallback(self):
        # 0 cờ là kết quả hợp lệ, dispatcher không gọi bản cơ bản bù
        L = lo([clip("cab_1.mp4", "P1", cid="C1")], [phieu("C1", "P1")])
        with patch.object(qc_hoso, "hoso_thieu_phieu_co_ban") as b1, \
             patch.object(qc_hoso, "hoso_danh_tinh_co_ban") as b2:
            self.assertEqual(chay(qc_hoso.kiem_phieu, L) + chay(qc_hoso.kiem_danh_tinh, L), [])
            b1.assert_not_called()
            b2.assert_not_called()


if __name__ == "__main__":
    unittest.main()
