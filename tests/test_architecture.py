"""Shared interface regressions; domain acceptance tests belong to each owner."""
import ast
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import kiem_cabin as qc
import qc_hoso
import qc_dms
import qc_oms
from qc_common import COT_REPORT, tao_co


class ArchitectureTest(unittest.TestCase):
    def test_domain_modules_never_import_orchestrator(self):
        for module in (qc_hoso, qc_dms, qc_oms):
            tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom):
                    imports.append(node.module or "")
            self.assertNotIn("kiem_cabin", imports)
            self.assertNotIn("FLAGS", vars(module))

    def test_consent_modes_select_exactly_one_checker(self):
        for mode, selected in (("baseline", "hoso_thieu_phieu_co_ban"),
                               ("todo1", "todo1_hoso_phieu")):
            with patch.object(qc_hoso, "CONSENT_MODE", mode), \
                 patch.object(qc_hoso, "hoso_thieu_phieu_co_ban") as basic, \
                 patch.object(qc_hoso, "todo1_hoso_phieu") as full:
                data, emit = {}, lambda *args: None
                qc_hoso.kiem_phieu(data, emit)
                expected, other = (basic, full) if selected.startswith("hoso_") else (full, basic)
                expected.assert_called_once_with(data, emit)
                other.assert_not_called()

    def test_identity_modes_select_exactly_one_checker(self):
        for mode in ("baseline", "advanced"):
            with patch.object(qc_hoso, "IDENTITY_MODE", mode), \
                 patch.object(qc_hoso, "hoso_danh_tinh_co_ban") as basic, \
                 patch.object(qc_hoso, "tuychon_danh_tinh_nang_cao") as advanced:
                data, emit = {}, lambda *args: None
                qc_hoso.kiem_danh_tinh(data, emit)
                expected, other = (basic, advanced) if mode == "baseline" else (advanced, basic)
                expected.assert_called_once_with(data, emit)
                other.assert_not_called()

    def test_unknown_modes_fail_explicitly(self):
        with patch.object(qc_hoso, "CONSENT_MODE", "typo"):
            with self.assertRaisesRegex(ValueError, "CONSENT_MODE"):
                qc_hoso.kiem_phieu({}, lambda *args: None)
        with patch.object(qc_hoso, "IDENTITY_MODE", "typo"):
            with self.assertRaisesRegex(ValueError, "IDENTITY_MODE"):
                qc_hoso.kiem_danh_tinh({}, lambda *args: None)

    def test_collector_is_local_and_dispatchers_are_not_called_twice(self):
        row = ("hoso", "example.mp4", "consent_id", "thieu_phieu", "cao", "Ô 2", "test")
        calls = []

        def emit_one(data, emit):
            calls.append(data)
            emit(*row)

        # Mock all checker implementations: this tests orchestration, not TODO behavior.
        from contextlib import ExitStack
        stages = [
            (qc_hoso, "kiem_danh_tinh"), (qc_hoso, "kiem_phieu"),
            (qc_dms, "dms_bang_su_kien"), (qc_oms, "oms_bai1_co_ban"),
            (qc_hoso, "todo2_hoso_chia_tap_ma_tran"),
            (qc_dms, "todo3_dms_su_kien_vs_frame"), (qc_dms, "todo4_dms_ear"),
            (qc_dms, "todo5_bai3_cau_truc"), (qc_oms, "todo6_bai2_mat_na"),
            (qc_oms, "todo7_bai4_pose"), (qc_dms, "tuychon_dms_mar_kich_ban"),
            (qc_oms, "tuychon_oms_nang_cao"), (qc_dms, "tuychon_bai3_vi_tri"),
        ]
        with ExitStack() as stack:
            for module, name in stages:
                stack.enter_context(patch.object(module, name, side_effect=emit_one))
            no_duplicate = [stack.enter_context(patch.object(qc_hoso, name)) for name in
                            ("todo1_hoso_phieu", "tuychon_danh_tinh_nang_cao")]
            stack.enter_context(patch.object(qc, "FLAGS", ["legacy sentinel"]))
            data = {"test": []}
            before = deepcopy(data)
            first, second = qc.run_checks(data), qc.run_checks(data)
            self.assertEqual(first, [tao_co(*row)] * len(stages))
            self.assertEqual(second, first)
            self.assertIsNot(first, second)
            self.assertEqual(len(calls), 2 * len(stages))
            self.assertEqual(data, before)
            self.assertEqual(qc.FLAGS, ["legacy sentinel"])
            for checker in no_duplicate:
                checker.assert_not_called()

    def test_legacy_wrapper_uses_patched_flags(self):
        def checker(data, emit):
            emit("oms", 7, "ann=8", "thieu_pose", "cao", "Bài 4", "test")
        with patch.object(qc_oms, "todo7_bai4_pose", side_effect=checker), \
             patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose({})
            self.assertEqual(qc.FLAGS[0]["doi_tuong"], "7")
            self.assertEqual(tuple(qc.FLAGS[0]), COT_REPORT)

    def test_helpers_remain_available_to_legacy_callers(self):
        self.assertIs(qc.gop_frame, qc_dms.gop_frame)
        self.assertIs(qc.diem_dung_duoc, qc_dms.diem_dung_duoc)
        self.assertEqual(qc.gop_frame([5, 3, 4, 4, 9]), [[3, 5], [9, 9]])


if __name__ == "__main__":
    unittest.main()
