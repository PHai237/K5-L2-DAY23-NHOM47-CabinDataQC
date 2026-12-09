"""Unit tests độc lập cho module src/qc_oms.py (TODO-6, TODO-7, OMS nâng cao)."""
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import re
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import qc_oms
from qc_common import tao_co

ANN_PATTERN = re.compile(r"^ann=\d+(?:;\d+)*$")

DEFAULT_VUNG_GHE = {
    "S1": [770, 430, 1190, 800],
    "S2": [90, 430, 510, 800],
    "S3": [830, 120, 1100, 400],
    "S4": [530, 120, 750, 400],
    "S5": [180, 120, 450, 400],
}


def make_rect_poly(x1, y1, x2, y2):
    """Tạo polygon hình chữ nhật COCO [x1, y1, x2, y1, x2, y2, x1, y2]."""
    return [x1, y1, x2, y1, x2, y2, x1, y2]


def make_pt(x, y, occluded="0", outside="0", scope=""):
    return {
        "x": "" if x is None else str(x),
        "y": "" if y is None else str(y),
        "occluded": str(occluded),
        "outside": str(outside),
        "scope": scope,
    }


def make_valid_pose(cx=980.0, cy=500.0, scope=""):
    """Pose 17 điểm hợp lệ (L = số lẻ nằm bên trái ảnh -> x(L) < x(R))."""
    return {
        1: make_pt(cx, cy - 60, scope=scope),
        2: make_pt(cx + 15, cy - 70, scope=scope),
        3: make_pt(cx - 15, cy - 70, scope=scope),
        4: make_pt(cx + 35, cy - 65, scope=scope),
        5: make_pt(cx - 35, cy - 65, scope=scope),
        6: make_pt(cx + 80, cy + 10, scope=scope),
        7: make_pt(cx - 80, cy + 10, scope=scope),
        8: make_pt(cx + 100, cy + 80, scope=scope),
        9: make_pt(cx - 100, cy + 80, scope=scope),
        10: make_pt(cx + 60, cy + 90, scope=scope),
        11: make_pt(cx - 60, cy + 90, scope=scope),
        12: make_pt(cx + 50, cy + 190, scope=scope),
        13: make_pt(cx - 50, cy + 190, scope=scope),
        14: make_pt(cx + 55, cy + 260, scope=scope),
        15: make_pt(cx - 55, cy + 260, scope=scope),
        16: make_pt(None, None, occluded="0", outside="1", scope=scope),
        17: make_pt(None, None, occluded="0", outside="1", scope=scope),
    }


def make_lot(anns_by_img, pose_by_pid=None, image_sizes=None, vung_ghe=None):
    anh = defaultdict(list)
    for img_id, anns in anns_by_img.items():
        anh[img_id] = list(anns)
    pose = defaultdict(dict)
    for pid, pts in (pose_by_pid or {}).items():
        pose[pid] = dict(pts)
    images = []
    resolved_sizes = {img: (1280, 800) for img in anns_by_img} if image_sizes is None else image_sizes
    for img_id, (w, h) in resolved_sizes.items():
        images.append({"id": img_id, "file_name": f"oms_{img_id:04d}.jpg", "width": w, "height": h})
    return {
        "coco": {"images": images, "annotations": [], "categories": []},
        "ten_lop": {1: "person", 2: "child_seat", 3: "item", 4: "seatbelt"},
        "anh": anh,
        "pose": pose,
        "vung_ghe": dict(DEFAULT_VUNG_GHE if vung_ghe is None else vung_ghe),
    }


def run_checker(checker, L):
    out = []

    def emit(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
        out.append(tao_co(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet))

    checker(L, emit)
    return out


class ContractTest(unittest.TestCase):
    def test_checkers_do_not_mutate_input_or_insert_defaultdict_keys(self):
        L = make_lot(
            {
                1: [
                    {"id": 10, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                ]
            },
            pose_by_pid={},
        )
        before_pose_keys = set(L["pose"].keys())
        before_anh_keys = set(L["anh"].keys())
        snapshot = deepcopy(L)
        for fn in (qc_oms.todo6_bai2_mat_na, qc_oms.todo7_bai4_pose, qc_oms.tuychon_oms_nang_cao):
            rows = run_checker(fn, L)
            for row in rows:
                self.assertEqual(row["phan"], "oms")
                self.assertRegex(row["vi_tri"], ANN_PATTERN)
                self.assertIn(row["muc"], ("cao", "tb", "thap"))
        self.assertEqual(set(L["pose"].keys()), before_pose_keys)
        self.assertEqual(set(L["anh"].keys()), before_anh_keys)
        self.assertEqual(L, snapshot)


class Todo6SeatbeltMaskTest(unittest.TestCase):
    def test_thieu_mat_na_positive_and_wrong_part_or_seat(self):
        # S1 chỉ có lap, S2 có diagonal của ghế khác -> person S1 vẫn thiếu diagonal
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 2, "category_id": 4, "bbox": [900, 680, 120, 20],
                     "segmentation": [make_rect_poly(900, 680, 1020, 700)],
                     "attributes": {"part": "lap", "seat": "S1"}},
                    {"id": 3, "category_id": 4, "bbox": [200, 500, 100, 180],
                     "segmentation": [make_rect_poly(200, 500, 300, 680)],
                     "attributes": {"part": "diagonal", "seat": "S2"}},
                ]
            }
        )
        flags = run_checker(qc_oms.todo6_bai2_mat_na, L)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "thieu_mat_na")
        self.assertEqual(flags[0]["vi_tri"], "ann=1")
        self.assertEqual(flags[0]["muc"], "cao")

    def test_thieu_mat_na_negative_valid_diagonal_and_unfastened(self):
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 2, "category_id": 4, "bbox": [920, 500, 100, 180],
                     "segmentation": [make_rect_poly(920, 500, 1020, 680)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 3, "category_id": 1, "bbox": [180, 400, 200, 350],
                     "attributes": {"seat": "S2", "age": "adult", "belt": "not_fastened"}},
                    {"id": 4, "category_id": 1, "bbox": [550, 130, 140, 180],
                     "attributes": {"seat": "S4", "age": "adult", "belt": "unknown"}},
                ]
            }
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L), [])

    def test_thieu_mat_na_missing_seat_does_not_false_positive(self):
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"age": "adult", "belt": "fastened"}},
                ]
            }
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L), [])

    def test_mat_na_phu_tay_visible_wrist_inside_diagonal_mask(self):
        pose = make_valid_pose(cx=980.0, cy=500.0)
        pose[10] = make_pt(960.0, 580.0)  # nằm trong polygon [920..1000, 500..660]
        L = make_lot(
            {
                9: [
                    {"id": 48, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 49, "category_id": 4, "bbox": [920, 500, 80, 160],
                     "segmentation": [make_rect_poly(920, 500, 1000, 660)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ]
            },
            pose_by_pid={48: pose},
        )
        flags = run_checker(qc_oms.todo6_bai2_mat_na, L)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "mat_na_phu_tay")
        self.assertEqual(flags[0]["vi_tri"], "ann=49;48")
        self.assertEqual(flags[0]["muc"], "cao")

    def test_mat_na_phu_tay_split_mask_excluding_hand_is_valid(self):
        # Bbox tổng bao trùm y=500..680 nhưng 2 polygon đã chừa khe hở y=570..610 nơi cổ tay đặt
        pose = make_valid_pose(cx=980.0, cy=500.0)
        pose[10] = make_pt(960.0, 590.0)
        L = make_lot(
            {
                11: [
                    {"id": 63, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 64, "category_id": 4, "bbox": [920, 500, 80, 180],
                     "segmentation": [
                         make_rect_poly(920, 500, 1000, 570),
                         make_rect_poly(920, 610, 1000, 680),
                     ],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ]
            },
            pose_by_pid={63: pose},
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L), [])

    def test_mat_na_phu_tay_occluded_or_outside_wrist_not_flagged(self):
        pose = make_valid_pose(cx=980.0, cy=500.0)
        pose[10] = make_pt(960.0, 580.0, occluded="1", outside="0")
        pose[11] = make_pt(960.0, 580.0, occluded="0", outside="1")
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 2, "category_id": 4, "bbox": [920, 500, 80, 160],
                     "segmentation": [make_rect_poly(920, 500, 1000, 660)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ]
            },
            pose_by_pid={1: pose},
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L), [])

    def test_mat_na_trung_boundary_exact_30_percent_vs_above_30_percent(self):
        # Hình chữ nhật [0..9, 0..9] có đúng 10x10 = 100 pixel (vì outline=1 bao gồm biên 0..9)
        # Chồng x=7..9 (3 cột) -> 30/100 = 30.0% (KHÔNG cờ)
        L_eq = make_lot(
            {
                1: [
                    {"id": 10, "category_id": 4, "bbox": [0, 0, 10, 10],
                     "segmentation": [make_rect_poly(0, 0, 9, 9)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 11, "category_id": 4, "bbox": [7, 0, 10, 10],
                     "segmentation": [make_rect_poly(7, 0, 16, 9)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ]
            },
            image_sizes={1: (50, 50)},
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L_eq), [])

        # Chồng x=6..9 (4 cột) -> 40/100 = 40.0% > 30% -> cờ đúng 1 lần (không lặp đảo chiều)
        L_gt = make_lot(
            {
                1: [
                    {"id": 10, "category_id": 4, "bbox": [0, 0, 10, 10],
                     "segmentation": [make_rect_poly(0, 0, 9, 9)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 11, "category_id": 4, "bbox": [6, 0, 10, 10],
                     "segmentation": [make_rect_poly(6, 0, 15, 9)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ]
            },
            image_sizes={1: (50, 50)},
        )
        flags = run_checker(qc_oms.todo6_bai2_mat_na, L_gt)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "mat_na_trung")
        self.assertEqual(flags[0]["vi_tri"], "ann=10;11")

    def test_mat_na_trung_zero_area_and_multi_polygon_and_missing_image_size(self):
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 4, "bbox": [0, 0, 0, 0],
                     "segmentation": [],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 2, "category_id": 4, "bbox": [10, 10, 40, 20],
                     "segmentation": [
                         make_rect_poly(10, 10, 19, 19),
                         make_rect_poly(30, 10, 39, 19),
                     ],
                     "attributes": {"part": "diagonal", "seat": "S2"}},
                    {"id": 3, "category_id": 4, "bbox": [10, 10, 10, 10],
                     "segmentation": [make_rect_poly(10, 10, 19, 19)],
                     "attributes": {"part": "lap", "seat": "S2"}},
                ]
            },
            image_sizes={},  # kiểm fallback tính canvas từ tọa độ
        )
        self.assertEqual(L["coco"]["images"], [])
        flags = run_checker(qc_oms.todo6_bai2_mat_na, L)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "mat_na_trung")
        self.assertEqual(flags[0]["vi_tri"], "ann=2;3")


class Todo7PoseTest(unittest.TestCase):
    def test_thieu_pose(self):
        L = make_lot(
            {
                1: [
                    {"id": 20, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "not_fastened"}},
                ]
            },
            pose_by_pid={},
        )
        flags = run_checker(qc_oms.todo7_bai4_pose, L)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "thieu_pose")
        self.assertEqual(flags[0]["vi_tri"], "ann=20")
        self.assertEqual(flags[0]["muc"], "cao")

    def test_pose_occ_out_positive_and_negative(self):
        pose_bad = make_valid_pose()
        pose_bad[14] = make_pt(1030, 760, occluded="1", outside="1")
        pose_bad[15] = make_pt(910, 760, occluded="1", outside="1")
        L = make_lot(
            {1: [{"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}}]},
            pose_by_pid={1: pose_bad},
        )
        flags = run_checker(qc_oms.todo7_bai4_pose, L)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["quy_tac"], "pose_occ_out")
        self.assertEqual(flags[0]["vi_tri"], "ann=1")
        self.assertIn("14", flags[0]["chi_tiet"])
        self.assertIn("15", flags[0]["chi_tiet"])

    def test_pose_thieu_scope_boundary_5_vs_6_and_uncertain_scope_and_no_head(self):
        # 5 điểm Visible còn mốc đầu, scope trống -> cờ
        p_five = {i: make_pt(100 + i * 10, 200) for i in (1, 2, 3, 4, 5)}
        p_five[6] = make_pt(None, None, occluded="0", outside="1")
        # 6 điểm Visible còn mốc đầu, scope trống -> hợp lệ
        p_six = dict(p_five)
        p_six[6] = make_pt(180, 240)
        # 5 điểm Visible còn mốc đầu, có UNCERTAIN_SCOPE -> hợp lệ
        p_scoped = {i: make_pt(100 + i * 10, 200, scope="UNCERTAIN_SCOPE") for i in (1, 2, 3, 4, 5)}
        # 4 điểm Visible nhưng HẾT mốc đầu (1–5) -> không bịa cờ
        p_no_head = {
            1: make_pt(None, None, occluded="0", outside="1"),
            6: make_pt(200, 240),
            7: make_pt(150, 240),
            12: make_pt(190, 320),
            13: make_pt(160, 320),
        }
        # Điểm thiếu tọa độ dù occ=0, out=0 -> không tính là Visible
        p_missing_xy = {
            1: make_pt(100, 200),
            2: make_pt(110, 195),
            3: make_pt(90, 195),
            4: make_pt(120, 200),
            5: make_pt(80, 200),
            6: make_pt(None, None, occluded="0", outside="0"),
        }
        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [0, 0, 100, 100], "attributes": {}},
                    {"id": 2, "category_id": 1, "bbox": [0, 0, 100, 100], "attributes": {}},
                    {"id": 3, "category_id": 1, "bbox": [0, 0, 100, 100], "attributes": {}},
                    {"id": 4, "category_id": 1, "bbox": [0, 0, 100, 100], "attributes": {}},
                    {"id": 5, "category_id": 1, "bbox": [0, 0, 100, 100], "attributes": {}},
                ]
            },
            pose_by_pid={1: p_five, 2: p_six, 3: p_scoped, 4: p_no_head, 5: p_missing_xy},
        )
        flags = run_checker(qc_oms.todo7_bai4_pose, L)
        self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in flags], [
            ("ann=1", "pose_thieu_scope"),
            ("ann=5", "pose_thieu_scope"),
        ])

    def test_pose_dao_lr_shoulders_hips_and_crossed_wrists_valid(self):
        # Đảo vai
        p_swap_sh = make_valid_pose()
        p_swap_sh[6], p_swap_sh[7] = p_swap_sh[7], p_swap_sh[6]
        # Đảo hông
        p_swap_hip = make_valid_pose()
        p_swap_hip[12], p_swap_hip[13] = p_swap_hip[13], p_swap_hip[12]
        # Khoanh tay (đảo cổ tay 10/11) -> HỢP LỆ, không cờ
        p_crossed = make_valid_pose()
        p_crossed[10], p_crossed[11] = p_crossed[11], p_crossed[10]
        # Một vai bị occluded -> không đủ căn cứ để cờ đảo vai
        p_occ_sh = make_valid_pose()
        p_occ_sh[7] = make_pt(1100, 510, occluded="1", outside="0")

        L = make_lot(
            {
                1: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}},
                    {"id": 2, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}},
                    {"id": 3, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}},
                    {"id": 4, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}},
                ]
            },
            pose_by_pid={1: p_swap_sh, 2: p_swap_hip, 3: p_crossed, 4: p_occ_sh},
        )
        flags = run_checker(qc_oms.todo7_bai4_pose, L)
        self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in flags], [
            ("ann=1", "pose_dao_lr"),
            ("ann=2", "pose_dao_lr"),
        ])

    def test_pose_dao_lr_equal_x_tie_not_flagged(self):
        # Giữ hành vi hiện tại: x(L) == x(R) là trường hợp hòa, chưa đủ chứng minh đảo trái/phải.
        p_tie = make_valid_pose()
        p_tie[6] = make_pt(950.0, 510.0)
        p_tie[7] = make_pt(950.0, 510.0)
        p_tie[12] = make_pt(950.0, 690.0)
        p_tie[13] = make_pt(950.0, 690.0)
        L = make_lot(
            {1: [{"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350], "attributes": {}}]},
            pose_by_pid={1: p_tie},
        )
        self.assertEqual(run_checker(qc_oms.todo7_bai4_pose, L), [])

    def test_pose_thieu_scope_mixed_scope_assumption(self):
        # Giả định hiện tại: chỉ cần ít nhất 1 dòng của skeleton mang UNCERTAIN_SCOPE thì xem là đã gắn scope.
        p_mixed = {
            1: make_pt(100, 200, scope="UNCERTAIN_SCOPE"),
            2: make_pt(110, 195, scope=""),
            3: make_pt(90, 195, scope=""),
            4: make_pt(120, 200, scope=""),
            5: make_pt(80, 200, scope=""),
        }
        L = make_lot(
            {1: [{"id": 1, "category_id": 1, "bbox": [0, 0, 150, 250], "attributes": {}}]},
            pose_by_pid={1: p_mixed},
        )
        self.assertEqual(run_checker(qc_oms.todo7_bai4_pose, L), [])


class OmsAdvancedTest(unittest.TestCase):
    def test_seat_theo_hong_positive_and_negative(self):
        # Hông ở vùng S5 (x=315, y=310) nhưng nhãn ghi S4 -> cờ seat_theo_hong
        pose_s5 = make_valid_pose(cx=315.0, cy=120.0)
        # Hông ở vùng S1 (x=980, y=690) và nhãn S1 -> hợp lệ
        pose_s1 = make_valid_pose(cx=980.0, cy=500.0)
        L = make_lot(
            {
                3: [
                    {"id": 19, "category_id": 1, "bbox": [240, 130, 330, 190],
                     "attributes": {"seat": "S4", "age": "adult", "belt": "not_fastened"}},
                    {"id": 16, "category_id": 1, "bbox": [850, 400, 250, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "not_fastened"}},
                ]
            },
            pose_by_pid={19: pose_s5, 16: pose_s1},
        )
        flags = run_checker(qc_oms.tuychon_oms_nang_cao, L)
        self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in flags], [("ann=19", "seat_theo_hong")])

    def test_belt_khong_can_cu_occluded_shoulders_without_vs_with_belt_mask(self):
        # Cả hai vai occluded, KHÔNG có mask dây -> cờ belt_khong_can_cu
        pose_occ = make_valid_pose(cx=640.0, cy=130.0)
        pose_occ[6] = make_pt(680, 200, occluded="1", outside="0")
        pose_occ[7] = make_pt(600, 200, occluded="1", outside="0")
        # Cả hai vai occluded NHƯNG CÓ mask dây S5 -> hợp lệ (vai che nhưng thấy dây)
        pose_occ_s5 = make_valid_pose(cx=315.0, cy=130.0)
        pose_occ_s5[6] = make_pt(350, 200, occluded="1", outside="0")
        pose_occ_s5[7] = make_pt(280, 200, occluded="1", outside="0")

        L = make_lot(
            {
                13: [
                    {"id": 73, "category_id": 1, "bbox": [560, 130, 150, 170],
                     "attributes": {"seat": "S4", "age": "adult", "belt": "fastened"}},
                    {"id": 74, "category_id": 1, "bbox": [240, 130, 150, 170],
                     "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
                    {"id": 75, "category_id": 4, "bbox": [260, 200, 90, 110],
                     "segmentation": [make_rect_poly(260, 200, 350, 310)],
                     "attributes": {"part": "diagonal", "seat": "S5"}},
                ]
            },
            pose_by_pid={73: pose_occ, 74: pose_occ_s5},
        )
        flags = run_checker(qc_oms.tuychon_oms_nang_cao, L)
        self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in flags], [("ann=73", "belt_khong_can_cu")])

    def test_belt_khong_can_cu_zero_pixel_or_out_of_canvas_mask_still_flags(self):
        # P2 regression: mask rasterize ra 0 pixel (tọa độ lỗi hoặc nằm hoàn toàn ngoài canvas)
        # không được xem là bằng chứng dây hợp lệ.
        def make_occ_shoulders(cx, cy):
            p = make_valid_pose(cx=cx, cy=cy)
            p[6] = make_pt(cx + 40, cy + 70, occluded="1", outside="0")
            p[7] = make_pt(cx - 40, cy + 70, occluded="1", outside="0")
            return p

        L = make_lot(
            {
                1: [
                    # S1: không mask -> cờ
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    # S2: mask hợp lệ trong canvas (area > 0) -> không cờ
                    {"id": 2, "category_id": 1, "bbox": [180, 400, 200, 350],
                     "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                    {"id": 12, "category_id": 4, "bbox": [210, 510, 80, 140],
                     "segmentation": [make_rect_poly(210, 510, 290, 650)],
                     "attributes": {"part": "diagonal", "seat": "S2"}},
                    # S3: polygon nằm hoàn toàn ngoài canvas 1280x800 (rasterize 0 pixel) -> cờ
                    {"id": 3, "category_id": 1, "bbox": [880, 130, 150, 180],
                     "attributes": {"seat": "S3", "age": "adult", "belt": "fastened"}},
                    {"id": 13, "category_id": 4, "bbox": [2000, 2000, 50, 50],
                     "segmentation": [make_rect_poly(2000, 2000, 2050, 2050)],
                     "attributes": {"part": "diagonal", "seat": "S3"}},
                    # S4: polygon đủ 6 phần tử nhưng chứa tọa độ không hợp lệ (rasterize 0 pixel) -> cờ
                    {"id": 4, "category_id": 1, "bbox": [560, 130, 150, 180],
                     "attributes": {"seat": "S4", "age": "adult", "belt": "fastened"}},
                    {"id": 14, "category_id": 4, "bbox": [580, 200, 80, 100],
                     "segmentation": [["bad", 200, 660, 200, 660, 300]],
                     "attributes": {"part": "diagonal", "seat": "S4"}},
                    # S5: có 1 mask ngoài canvas NHƯNG có thêm 1 mask hợp lệ (area > 0) -> không cờ
                    {"id": 5, "category_id": 1, "bbox": [240, 130, 150, 180],
                     "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
                    {"id": 15, "category_id": 4, "bbox": [2000, 2000, 50, 50],
                     "segmentation": [make_rect_poly(2000, 2000, 2050, 2050)],
                     "attributes": {"part": "diagonal", "seat": "S5"}},
                    {"id": 16, "category_id": 4, "bbox": [260, 200, 80, 100],
                     "segmentation": [make_rect_poly(260, 200, 340, 300)],
                     "attributes": {"part": "diagonal", "seat": "S5"}},
                ]
            },
            pose_by_pid={
                1: make_occ_shoulders(980.0, 500.0),
                2: make_occ_shoulders(300.0, 500.0),
                3: make_occ_shoulders(960.0, 130.0),
                4: make_occ_shoulders(640.0, 130.0),
                5: make_occ_shoulders(315.0, 130.0),
            },
            image_sizes={1: (1280, 800)},
        )
        flags = [f for f in run_checker(qc_oms.tuychon_oms_nang_cao, L) if f["quy_tac"] == "belt_khong_can_cu"]
        self.assertEqual([f["vi_tri"] for f in flags], ["ann=1", "ann=3", "ann=4"])

    def test_child_seat_lech_and_khong_tre_and_valid_child(self):
        L = make_lot(
            {
                1: [
                    # Ghế S5 có trẻ đúng ghế -> 0 cờ
                    {"id": 1, "category_id": 2, "bbox": [270, 175, 90, 155], "attributes": {"seat": "S5"}},
                    {"id": 2, "category_id": 1, "bbox": [275, 200, 80, 110],
                     "attributes": {"seat": "S5", "age": "child", "belt": "unknown"}},
                    # Ghế S4 có person nằm trong box nhưng ghi seat=S3 -> ghe_tre_lech (không cờ ghe_tre_khong_tre vì đã có child trong box)
                    {"id": 3, "category_id": 2, "bbox": [595, 175, 90, 155], "attributes": {"seat": "S4"}},
                    {"id": 4, "category_id": 1, "bbox": [600, 200, 80, 110],
                     "attributes": {"seat": "S3", "age": "child", "belt": "unknown"}},
                    # Ghế S3 không có trẻ -> ứng viên ghe_tre_khong_tre mức thấp
                    {"id": 5, "category_id": 2, "bbox": [915, 175, 90, 155], "attributes": {"seat": "S3"}},
                ]
            }
        )
        flags = run_checker(qc_oms.tuychon_oms_nang_cao, L)
        self.assertEqual(
            [(f["vi_tri"], f["quy_tac"], f["muc"]) for f in flags],
            [
                ("ann=4;3", "ghe_tre_lech", "tb"),
                ("ann=5", "ghe_tre_khong_tre", "thap"),
            ],
        )


class AiRuleFiveFaultyFiveValidTest(unittest.TestCase):
    """Kiểm chứng 5 ca sai cố ý (ra 5 cờ) và 5 ca đúng (ra 0 cờ) cho quy tắc TODO-6 mặt nạ dây."""

    def test_five_faulty_cases_produce_five_flags(self):
        pose_cover_10 = make_valid_pose(cx=980.0, cy=500.0)
        pose_cover_10[10] = make_pt(950.0, 560.0)
        pose_cover_11 = make_valid_pose(cx=300.0, cy=500.0)
        pose_cover_11[11] = make_pt(250.0, 560.0)

        L_bad = make_lot(
            {
                # Ca sai 1: belt=fastened không có mask nào
                101: [
                    {"id": 1, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                ],
                # Ca sai 2: belt=fastened chỉ có mask lap, thiếu diagonal
                102: [
                    {"id": 2, "category_id": 1, "bbox": [850, 400, 200, 350],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 3, "category_id": 4, "bbox": [910, 680, 120, 20],
                     "segmentation": [make_rect_poly(910, 680, 1030, 700)],
                     "attributes": {"part": "lap", "seat": "S1"}},
                ],
                # Ca sai 3: cổ tay phải (10) Visible nằm trong polygon diagonal
                103: [
                    {"id": 4, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 5, "category_id": 4, "bbox": [920, 500, 80, 160],
                     "segmentation": [make_rect_poly(920, 500, 1000, 660)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ],
                # Ca sai 4: cổ tay trái (11) Visible nằm trong polygon diagonal
                104: [
                    {"id": 6, "category_id": 1, "bbox": [180, 400, 240, 380],
                     "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                    {"id": 7, "category_id": 4, "bbox": [210, 500, 80, 160],
                     "segmentation": [make_rect_poly(210, 500, 290, 660)],
                     "attributes": {"part": "diagonal", "seat": "S2"}},
                ],
                # Ca sai 5: hai mặt nạ trùng nhau 50% (> 30%)
                105: [
                    {"id": 8, "category_id": 4, "bbox": [100, 100, 20, 20],
                     "segmentation": [make_rect_poly(100, 100, 119, 119)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 9, "category_id": 4, "bbox": [110, 100, 20, 20],
                     "segmentation": [make_rect_poly(110, 100, 129, 119)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ],
            },
            pose_by_pid={4: pose_cover_10, 6: pose_cover_11},
        )
        flags = run_checker(qc_oms.todo6_bai2_mat_na, L_bad)
        self.assertEqual(len(flags), 5)
        self.assertEqual(
            [f["quy_tac"] for f in flags],
            ["thieu_mat_na", "thieu_mat_na", "mat_na_phu_tay", "mat_na_phu_tay", "mat_na_trung"],
        )

    def test_five_valid_cases_produce_zero_flags(self):
        pose_clear = make_valid_pose(cx=980.0, cy=500.0)
        pose_clear[10] = make_pt(1080.0, 580.0)  # ngoài polygon
        pose_clear[11] = make_pt(880.0, 580.0)   # ngoài polygon
        pose_split = make_valid_pose(cx=980.0, cy=500.0)
        pose_split[10] = make_pt(960.0, 590.0)   # nằm trong khe hở giữa 2 mảnh polygon
        pose_split[11] = make_pt(880.0, 590.0)   # ngoài polygon
        pose_occ = make_valid_pose(cx=980.0, cy=500.0)
        pose_occ[10] = make_pt(960.0, 560.0, occluded="1", outside="0")
        pose_occ[11] = make_pt(880.0, 560.0)     # ngoài polygon

        L_ok = make_lot(
            {
                # Ca đúng 1: fastened có diagonal đúng ghế, cổ tay ngoài mask
                201: [
                    {"id": 11, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 12, "category_id": 4, "bbox": [920, 500, 80, 160],
                     "segmentation": [make_rect_poly(920, 500, 1000, 660)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ],
                # Ca đúng 2: mask đã cắt chừa phần tay đè lên dây (2 polygon tách rời)
                202: [
                    {"id": 13, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 14, "category_id": 4, "bbox": [920, 500, 80, 180],
                     "segmentation": [
                         make_rect_poly(920, 500, 1000, 570),
                         make_rect_poly(920, 610, 1000, 680),
                     ],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ],
                # Ca đúng 3: cổ tay bị occluded nên không phải lỗi mặt nạ phủ tay
                203: [
                    {"id": 15, "category_id": 1, "bbox": [850, 400, 240, 380],
                     "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                    {"id": 16, "category_id": 4, "bbox": [920, 500, 80, 160],
                     "segmentation": [make_rect_poly(920, 500, 1000, 660)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                ],
                # Ca đúng 4: belt=not_fastened không có mask là hợp lệ
                204: [
                    {"id": 17, "category_id": 1, "bbox": [180, 400, 240, 380],
                     "attributes": {"seat": "S2", "age": "adult", "belt": "not_fastened"}},
                ],
                # Ca đúng 5: hai mặt nạ chỉ chạm nhau đúng 30% (không vượt 30%)
                205: [
                    {"id": 18, "category_id": 4, "bbox": [0, 0, 10, 10],
                     "segmentation": [make_rect_poly(0, 0, 9, 9)],
                     "attributes": {"part": "diagonal", "seat": "S1"}},
                    {"id": 19, "category_id": 4, "bbox": [7, 0, 10, 10],
                     "segmentation": [make_rect_poly(7, 0, 16, 9)],
                     "attributes": {"part": "lap", "seat": "S1"}},
                ],
            },
            pose_by_pid={11: pose_clear, 13: pose_split, 15: pose_occ},
        )
        self.assertEqual(run_checker(qc_oms.todo6_bai2_mat_na, L_ok), [])


if __name__ == "__main__":
    unittest.main()
