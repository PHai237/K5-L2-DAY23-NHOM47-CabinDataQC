"""Independent DMS acceptance cases with synthetic landmarks and labels."""
import sys
import unittest
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import qc_dms as qc


def frame(n, **overrides):
    return dict({"frame": str(n), "eye": "open", "mouth": "closed", "head": "front",
                 "gaze": "road", "face_x1": "0", "face_y1": "0", "face_x2": "100",
                 "face_y2": "100"}, **overrides)


def event(name, start, end):
    return {"event": name, "start": str(start), "end": str(end), "row": "1"}


def points(coords, group="A", **overrides):
    return [dict({"group": group, "point_id": str(p), "x": str(x), "y": str(y),
                  "skeleton": next(name for name, ids in qc.SKELETON.items() if p in ids),
                  "occluded": "0", "outside": "0"}, **overrides)
            for p, (x, y) in coords.items()]


def data(rows=(), events=(), landmarks=None):
    return {"frames": defaultdict(list, demo=list(rows)),
            "events": defaultdict(list, demo=list(events)),
            "diem": defaultdict(list, {("demo", n): rows
                                      for n, rows in (landmarks or {}).items()}),
            "manifest": [{"file": "demo.mp4", "scenario": "example"}],
            "kich_ban": {"example": {"su_kien_ky_vong": "-"}}}


def eye(n, height, horizontal):
    return {n: (horizontal, 20), n + 4: (horizontal + 10, 20),
            n + 1: (horizontal + 2, 20 - height / 2),
            n + 7: (horizontal + 2, 20 + height / 2),
            n + 3: (horizontal + 8, 20 - height / 2),
            n + 5: (horizontal + 8, 20 + height / 2)}


class DMSTest(unittest.TestCase):
    def flags(self, check, lot):
        before = deepcopy(lot)
        found = []
        self.assertIsNone(check(lot, lambda *args: found.append(args)))
        self.assertEqual(lot, before)
        for phan, clip, _, _, _, bai, detail in found:
            self.assertEqual((phan, clip), ("dms", "demo"))
            self.assertTrue(bai and detail)
        return [(rule, pos, level) for _, _, pos, rule, level, _, _ in found]

    def test_event_label_boundary_for_yawn_and_phone(self):
        for name, key in (("yawn", "mouth"), ("phone", "gaze")):
            for matching in (4, 5):
                with self.subTest(name=name, matching=matching):
                    lot = data([frame(n, **({key: name} if n < matching else {}))
                                for n in range(10)], [event(name, 0, 9)])
                    self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot),
                                     [("su_kien_vs_frame", "0-9", "cao")] if matching == 4 else [])

    def test_eyes_closed_open_and_invalid_label(self):
        lot = data([frame(40, head="other"), frame(41, eye="half")],
                   [event("eyes_closed", 40, 41)])
        self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot),
                         [("gia_tri_khong_hop_le", "40", "cao"),
                          ("su_kien_vs_frame", "40-41", "cao")])

    def test_short_runs_and_exact_event_coverage(self):
        for name, key, label, threshold in (("eyes_closed", "eye", "closed", 16),
                                             ("yawn", "mouth", "yawn", 30),
                                             ("phone", "gaze", "phone", 30)):
            for length, covered, missing in ((threshold - 1, 0, False),
                                              (threshold, threshold // 2, False),
                                              (threshold, threshold // 2 - 1, True)):
                with self.subTest(name=name, length=length, covered=covered):
                    lot = data([frame(n, **{key: label}) for n in range(20, 20 + length)],
                               [event(name, 20, 19 + covered)] if covered else [])
                    flags = self.flags(qc.todo3_dms_su_kien_vs_frame, lot)
                    self.assertEqual(flags, [("frame_thieu_su_kien",
                                              f"20-{19 + length}", "cao")] if missing else [])

    def test_overlap_only_same_type_and_valid_intervals(self):
        lot = data(events=[event("yawn", 6, 4), event("yawn", 2, 5),
                           event("phone", 3, 8), event("yawn", 5, 7)])
        self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot),
                         [("chong_lan", "4-5", "cao"), ("chong_lan", "5-6", "cao")])
        self.assertIn(("end_nho_hon_start", "4-6", "cao"),
                      self.flags(qc.dms_bang_su_kien, lot))

    def test_reversed_phone_event_still_covers_inclusive_frame_run(self):
        rows = [frame(n, gaze="phone") for n in range(100, 130)]
        for start, end, missing in ((129, 100, False), (114, 100, False),
                                    (113, 100, True)):
            with self.subTest(start=start, end=end):
                lot = data(rows, [event("phone", start, end)])
                expected = [("frame_thieu_su_kien", "100-129", "cao")] if missing else []
                self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot), expected)
                self.assertIn(("end_nho_hon_start", f"{end}-{start}", "cao"),
                              self.flags(qc.dms_bang_su_kien, lot))

    def test_reversed_event_uses_normalized_range_for_label_check(self):
        rows = [frame(n, mouth="yawn" if n < 4 else "closed") for n in range(10)]
        lot = data(rows, [event("yawn", 9, 0)])
        self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot),
                         [("su_kien_vs_frame", "0-9", "cao")])
        self.assertIn(("end_nho_hon_start", "0-9", "cao"),
                      self.flags(qc.dms_bang_su_kien, lot))

    def test_missing_frames_are_not_labels_or_continuous_runs(self):
        lot = data([frame(n, eye="closed") for n in range(19) if n != 4],
                   [event("phone", 0, 100)])
        self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot), [])

    def test_ear_duration_and_strict_ratio(self):
        for run, height, should_flag in ((4, 1, False), (5, 1, True), (5, 1.8, False)):
            with self.subTest(run=run, height=height):
                lot = data([frame(n) for n in range(15)], landmarks={
                    n: points(eye(14, height if n < run else 4, 10) | eye(22, 1, 60))
                    for n in range(15)})
                self.assertEqual(self.flags(qc.todo4_dms_ear, lot),
                                 [("ear_vs_nhan", "0-4", "tb")] if should_flag else [])

    def test_ear_low_reference_and_missing_visible_points(self):
        lot = data([frame(n) for n in range(15)], landmarks={
            n: points(eye(14, 1, 10)) if n != 4 else [] for n in range(15)})
        self.assertEqual(self.flags(qc.todo4_dms_ear, lot), [])
        lot["frames"]["demo"] = [frame(n, eye="closed") for n in range(15)]
        self.assertEqual(self.flags(qc.todo4_dms_ear, lot), [])
        lot["frames"]["demo"] = [frame(n) for n in range(15)]
        lot["diem"] = {("demo", n): points(eye(14, 0.2 if n < 6 else 1, 10))
                       for n in range(15) if n != 3}
        self.assertEqual(self.flags(qc.todo4_dms_ear, lot), [])

    def test_structure_groups_empty_frames_and_flag_positions(self):
        all_points = {p: (10 if p < 5 or 14 <= p < 22 else 40, 20) for p in range(50)}
        full = points(all_points)
        altered = points(all_points | {p: (70, 20) for p in (*range(5), *range(14, 22))})
        altered[10] |= {"occluded": "1", "outside": "1"}
        altered.append(altered[0].copy())
        lot = data([frame(n) for n in range(10, 14)], landmarks={
            10: full + points(all_points, group="B"), 11: altered, 12: altered})
        self.assertCountEqual(self.flags(qc.todo5_bai3_cau_truc, lot),
                              [("trung_point_id", "11-12", "cao"),
                               ("occ_va_out", "11-12", "cao"),
                               ("dao_trai_phai", "11-12", "cao"),
                               ("thieu_skeleton", "13", "cao")])
        # A row can exist without being visible. This skeleton is still present.
        self.assertEqual(self.flags(qc.todo5_bai3_cau_truc, data(
            [frame(1)], landmarks={1: points(all_points, outside="1")})), [])
        self.assertEqual(self.flags(qc.todo5_bai3_cau_truc, data(
            [frame(1)], landmarks={1: [r for r in full if r["skeleton"] != "songmui"]})),
            [("thieu_skeleton", "1", "cao")])

    def test_mar_duration_threshold_and_speech_control(self):
        for label, length, height, flagged in (("closed", 9, 7, False), ("closed", 10, 6, True),
                                                ("talk", 10, 3, False), ("yawn", 10, 9, False),
                                                ("occluded", 10, 9, False)):
            with self.subTest(label=label, length=length, height=height):
                lot = data([frame(n, mouth=label) for n in range(length)], landmarks={
                    n: points({42: (10, 40), 46: (20, 40), 44: (15, 40), 48: (15, 40 + height)})
                    for n in range(length)})
                self.assertEqual(self.flags(qc.tuychon_dms_mar_kich_ban, lot),
                                 [("mar_vs_nhan", "0-9", "tb")] if flagged else [])

    def test_scenario_counts_per_type_instead_of_total(self):
        lot = data([frame(1)], [event("yawn", 10, 50)])
        lot["kich_ban"]["example"]["su_kien_ky_vong"] = "eyes_closed=1;phone=0"
        self.assertEqual(self.flags(qc.tuychon_dms_mar_kich_ban, lot),
                         [("lech_kich_ban", "", "tb")])
        for expected in ("yawn=1", "", "bad=1"):
            lot["kich_ban"]["example"]["su_kien_ky_vong"] = expected
            self.assertEqual(self.flags(qc.tuychon_dms_mar_kich_ban, lot), [])

    def test_jump_boundary_gap_and_missing_evidence(self):
        lot = data([frame(n) for n in (0, 1, 2, 4, 5)], landmarks={
            0: points({p: (10, 30) for p in range(10, 14)}),
            1: points({p: (20, 30) for p in range(10, 14)}),
            2: points({p: (31, 30) for p in range(10, 14)}),
            4: points({p: (70, 30) for p in range(10, 14)}),
            5: points({10: (10, 30)}) + points({11: (10, 30)}, x="")})
        self.assertEqual(self.flags(qc.tuychon_bai3_vi_tri, lot), [("nhay_diem", "2", "tb")])

    def test_bbox_and_vertical_order_for_upward_face(self):
        coords = eye(14, 3, 10) | eye(22, 3, 60)
        coords |= {p: (45, 17) for p in range(10, 14)}
        coords |= {p: (45, 40) for p in range(30, 42)}
        lot = data([frame(13, head="up")], landmarks={
            13: points(coords) + points({0: (-1, 20)}, occluded="1")})
        self.assertCountEqual(self.flags(qc.tuychon_bai3_vi_tri, lot),
                              [("diem_ngoai_hop", "13", "tb"), ("thu_tu_doc", "13", "thap")])
        lot["diem"][("demo", 13)] = points(coords | {p: (45, 30) for p in range(10, 14)})
        self.assertEqual(self.flags(qc.tuychon_bai3_vi_tri, lot), [])

    def test_ai_event_label_rule_five_invalid_and_five_valid(self):
        cases = [
            ("eyes_closed", "eye", ["closed", "open"], True),
            ("yawn", "mouth", ["yawn", "closed", "closed"], True),
            ("phone", "gaze", ["phone", "road", "mirror"], True),
            ("yawn", "mouth", ["closed", "talk"], True),
            ("phone", "gaze", ["side", "cluster"], True),
            ("eyes_closed", "eye", ["closed", "half"], False),
            ("yawn", "mouth", ["closed", "yawn"], False),
            ("phone", "gaze", ["road", "phone"], False),
            ("yawn", "mouth", ["yawn", "yawn", "talk"], False),
            ("phone", "gaze", ["phone", "phone"], False),
        ]
        for name, field, labels, invalid in cases:
            with self.subTest(name=name, labels=labels):
                end = 100 + len(labels) - 1
                lot = data([frame(n, **{field: label}) for n, label in enumerate(labels, 100)],
                           [event(name, 100, end)])
                expected = [("su_kien_vs_frame", f"100-{end}", "cao")] if invalid else []
                self.assertEqual(self.flags(qc.todo3_dms_su_kien_vs_frame, lot), expected)
