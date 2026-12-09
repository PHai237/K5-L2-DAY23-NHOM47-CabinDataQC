"""Lead-tool tests with artificial fixtures only; no lab answers or manual-QC claims."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "team" / "tools"))
import review_pr as policy
import integration_regression as regression
import report_readiness as reports
from report_support import COT_REPORT, digest, identified, read_report, rule_scope, validate_rows, write_csv


def flag(part="oms", obj="1", pos="ann=2", rule="thieu_pose", detail="artificial test fixture"):
    return dict(zip(COT_REPORT, (part, obj, pos, rule, "cao", "fixture guideline", detail)))


def metadata(base="a" * 40, head="b" * 40):
    return {"base": {"ref": "lead/integration", "sha": base, "repo": {"full_name": policy.REPO}},
            "head": {"ref": "feat/duong-hoso", "sha": head, "repo": {"full_name": policy.REPO}}}


class PolicyTest(unittest.TestCase):
    def test_metadata_accepts_only_correct_repo_branches_and_shas(self):
        self.assertEqual(policy.validate_metadata(metadata(), "duong"), [])
        self.assertFalse(policy.audit(ROOT, [], "duong")["ok"])
        for side, key, value in [("base", "ref", "main"), ("head", "ref", "feat/ha-oms"),
                                  ("head", "sha", "bad")]:
            meta = metadata()
            meta[side][key] = value
            self.assertTrue(policy.validate_metadata(meta, "duong"))
        meta = metadata()
        meta["head"]["repo"]["full_name"] = "unrelated/fixture"
        self.assertIn("head_repository_must_be_team_fork", policy.validate_metadata(meta, "duong"))

    def test_ownership_disjoint_and_protected_paths_rejected(self):
        for member, (_, part) in policy.MEMBERS.items():
            self.assertTrue(policy.allowed(f"src/qc_{part}.py", member))
            self.assertTrue(policy.allowed(f"team/handoffs/{member}/QC_RULES.md", member))
            for name in ["lo/fixture.csv", "luyen/fixture.csv", "src/cham_report.py", "src/cabin_chuan.py",
                         "src/qc_common.py", "src/kiem_cabin.py", "team/INTERFACE_CONTRACT.md", "tests/test_qc.py"]:
                self.assertFalse(policy.allowed(name, member), name)
            for other, (_, other_part) in policy.MEMBERS.items():
                if other != member:
                    self.assertFalse(policy.allowed(f"src/qc_{other_part}.py", member))

    def test_personal_report_requires_explicit_exact_path(self):
        path = "report/team/FIXTURE_Student.md"
        self.assertFalse(policy.allowed(path, "duong"))
        self.assertTrue(policy.allowed(path, "duong", path))
        self.assertFalse(policy.allowed("report/team/group_report.md", "duong", "report/team/group_report.md"))
        self.assertFalse(policy.allowed("team/handoffs/duong/../../../src/qc_common.py", "duong"))

    def test_artifacts_symlinks_private_self_assessment_and_binary(self):
        for path, data, mode in [("team/handoffs/duong/tu_cham_FIXTURE.csv", b"a,b", "100644"),
                                 ("team/handoffs/duong/test.log", b"test", "100644"),
                                 ("team/handoffs/duong/.env", b"test", "100644"),
                                 ("src/qc_hoso.py", b"somewhere", "120000"),
                                 ("team/handoffs/duong/data.bin", b"\xff\0", "100644")]:
            self.assertTrue(policy.inspect_blob(path, data, mode), path)
        self.assertEqual(policy.inspect_blob("team/handoffs/duong/crop.png", b"\x89PNG\r\n\x1a\n\xff", "100644"), [])

    def test_secret_scan_redacts_value(self):
        artificial = b"ghp_" + b"A" * 40
        errors = policy.inspect_blob("src/qc_hoso.py", artificial, "100644")
        self.assertIn("credential_pattern_redacted", errors)
        self.assertNotIn(artificial.decode(), json.dumps(errors))


class GitAuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Artificial QC fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.put("src/qc_hoso.py", "# original fixture\n")
        self.put("src/qc_common.py", "# protected fixture\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-c", "feat/duong-hoso")
        self.put("src/qc_hoso.py", "# member fixture\n")
        self.put("tests/test_qc_hoso.py", "import unittest\nclass Fixture(unittest.TestCase):\n def test_signal(self):\n  self.assertTrue(True)\n")
        for name in policy.HANDOFFS:
            self.put(f"team/handoffs/duong/{name}", "# Artificial tool-test document\nNo real implementation or human QC evidence is asserted here.\n")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args], stderr=subprocess.PIPE,
                                       text=True, encoding="utf-8")

    def put(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")

    def commit(self):
        self.git("add", "--all")  # isolated synthetic test repo only
        self.git("commit", "-qm", "artificial fixture")

    def audit(self):
        with patch.object(policy, "SCAFFOLD", self.base):
            return policy.audit(self.root, metadata(self.base, self.git("rev-parse", "HEAD").strip()), "duong")

    def test_valid_owned_pr_passes_without_checkout_or_executing_code(self):
        before = self.git("rev-parse", "HEAD")
        result = self.audit()
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(self.git("rev-parse", "HEAD"), before)

    def test_shared_edit_fails(self):
        self.put("src/qc_common.py", "# unauthorized fixture\n")
        self.commit()
        self.assertFalse(self.audit()["ok"])

    def test_reverted_shared_edit_still_fails_history_audit(self):
        self.put("src/qc_common.py", "# unauthorized intermediate fixture\n")
        self.commit()
        self.put("src/qc_common.py", "# protected fixture\n")
        self.commit()
        result = self.audit()
        self.assertFalse(result["ok"])
        self.assertTrue(any(e.startswith("history:") for e in result["errors"]))

    def test_missing_handoff_rejected(self):
        (self.root / "team/handoffs/duong/AI_RULES.md").unlink()
        self.commit()
        self.assertFalse(self.audit()["ok"])

    def test_whitespace_error_rejected(self):
        self.put("src/qc_hoso.py", "# fixture trailing whitespace   \n")
        self.commit()
        self.assertIn("git_diff_check_failed", self.audit()["errors"])

    def test_intermediate_secret_rejected_even_when_removed(self):
        self.put("src/qc_hoso.py", "# " + "ghp_" + "A" * 40 + "\n")
        self.commit()
        self.put("src/qc_hoso.py", "# cleaned artificial fixture\n")
        self.commit()
        self.assertTrue(any("credential_pattern_redacted" in e for e in self.audit()["errors"]))

    def test_inherited_reviewed_base_change_is_not_member_ownership_violation(self):
        self.git("switch", "-c", "lead/integration", self.base)
        self.put("src/qc_common.py", "# legitimate reviewed base fixture\n")
        self.commit()
        integration = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "feat/duong-hoso")
        self.git("merge", "--no-edit", "lead/integration")
        with patch.object(policy, "SCAFFOLD", self.base):
            result = policy.audit(self.root, metadata(integration, self.git("rev-parse", "HEAD").strip()), "duong")
        self.assertTrue(result["ok"], result["errors"])
        head = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "lead/integration")
        self.put("src/qc_common.py", "# later reviewed base fixture\n")
        self.commit()
        later_base = self.git("rev-parse", "HEAD").strip()
        with patch.object(policy, "SCAFFOLD", self.base):
            result = policy.audit(self.root, metadata(later_base, head), "duong")
        self.assertTrue(result["ok"], result["errors"])


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.report = self.root / "report.csv"
        self.issue_path, self.bind_path = self.root / "issues.csv", self.root / "bindings.csv"
        self.rows = [flag()]
        self.save_report()

    def save_report(self):
        write_csv(self.report, COT_REPORT, self.rows)

    def review(self, decision="loi_that"):
        evidence = "toa_do=1,2,30,40"
        issue = dict.fromkeys(reports.ISSUE_COLUMNS, "")
        issue.update(ma_issue="FIXTURE-1", phan=self.rows[0]["phan"], doi_tuong=self.rows[0]["doi_tuong"],
                     vi_tri=self.rows[0]["vi_tri"], anh_cat_hoac_toa_do=evidence,
                     bai_phien_ban_dieu_khoan="Artificial fixture clause", quyet_dinh=decision,
                     viec_can_lam="Artificial test action", nguoi_xu_ly="fixture handler",
                     quy_tac_script=self.rows[0]["quy_tac"])
        binding = dict(zip(reports.BINDING_COLUMNS, ("FIXTURE-1", identified(self.rows)[0]["flag_id"],
                       digest(self.report.read_bytes()), "artificial reviewer fixture", "2000-01-01T00:00:00+00:00",
                       digest(evidence.encode()))))
        return issue, binding

    def audit(self, issues, bindings):
        write_csv(self.issue_path, reports.ISSUE_COLUMNS, issues)
        write_csv(self.bind_path, reports.BINDING_COLUMNS, bindings)
        return reports.check_issues(self.report, self.issue_path, self.bind_path, self.root)

    def test_header_and_qc_validation(self):
        self.assertEqual(read_report(self.report), self.rows)
        for key, value in [("quy_tac", "invented"), ("muc", "critical"), ("vi_tri", "bbox=1")]:
            row = {**flag(), key: value}
            with self.assertRaises(ValueError):
                validate_rows([row])
        write_csv(self.report, (*COT_REPORT, "extra"), [{**flag(), "extra": "x"}])
        with self.assertRaises(ValueError):
            read_report(self.report)

    def test_scope_groups_are_explicitly_not_ground_truth(self):
        self.assertEqual(rule_scope(flag()), "bat_buoc")
        self.assertEqual(rule_scope(flag("dms", "fixture", "", "lech_kich_ban")), "diem_cong")
        self.rows.append(flag("dms", "fixture", "", "lech_kich_ban"))
        self.save_report()
        with patch.object(reports, "ROOT", self.root):
            summary = reports.prepare(self.report, self.root / "local/queue")
        self.assertEqual(summary["by_rule_scope"], {"bat_buoc": 1, "diem_cong": 1})
        self.assertFalse(summary["human_review_confirmed_by_tool"])
        text = (self.root / "local/queue/review_queue.csv").read_text(encoding="utf-8")
        self.assertIn("chua_kiem", text)
        bindings = reports.read_csv(self.root / "local/queue/review_bindings_template.csv", reports.BINDING_COLUMNS)
        self.assertTrue(all(not r["reviewed_by"] and not r["ma_issue"] for r in bindings))

    def test_preparation_never_overwrites_existing_bindings(self):
        with patch.object(reports, "ROOT", self.root):
            reports.prepare(self.report, self.root / "local/queue")
            with self.assertRaises(ValueError):
                reports.prepare(self.report, self.root / "local/queue")

    def test_duplicate_flags_have_separate_occurrence_ids(self):
        flags = identified([flag(), flag()])
        self.assertNotEqual(flags[0]["flag_id"], flags[1]["flag_id"])

    def test_structurally_complete_review_not_human_certification_or_20_flag_coverage(self):
        result = self.audit(*([v] for v in self.review()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["distinct_flags_with_structurally_complete_reviews"], 1)
        self.assertFalse(result["rubric_coverage_ready"])
        self.assertIn("human", result["human_review_authenticity"])

    def test_missing_evidence_or_binding_rejected(self):
        issue, binding = self.review()
        issue["anh_cat_hoac_toa_do"] = ""
        self.assertFalse(self.audit([issue], [binding])["ok"])
        issue, _ = self.review()
        self.assertFalse(self.audit([issue], [])["ok"])

    def test_final_report_change_invalidates_old_evidence_binding(self):
        issue, binding = self.review()
        self.rows[0]["chi_tiet"] = "changed artificial observation"
        self.save_report()
        result = self.audit([issue], [binding])
        self.assertFalse(result["ok"])
        self.assertIn("stale_report_binding", result["errors"][0]["reasons"])

    def test_wrong_issue_rule_does_not_match_report(self):
        issue, binding = self.review()
        issue["quy_tac_script"] = "pose_occ_out"
        self.assertFalse(self.audit([issue], [binding])["ok"])

    def test_changed_evidence_missing_reviewer_and_duplicate_issue_rejected(self):
        issue, binding = self.review()
        binding["evidence_sha256"] = "0" * 64
        binding["reviewed_by"] = ""
        self.assertFalse(self.audit([issue, issue], [binding])["ok"])

    def test_unknown_decision_is_unresolved_not_covered(self):
        issue, binding = self.review("chua_ro")
        result = self.audit([issue], [binding])
        self.assertTrue(result["ok"])
        self.assertEqual(result["distinct_flags_with_structurally_complete_reviews"], 0)
        self.assertEqual(len(result["oms_high_unreviewed"]), 1)

    def test_evidence_outside_repo_and_non_image_rejected(self):
        issue, _ = self.review()
        issue["anh_cat_hoac_toa_do"] = "../outside.png"
        with self.assertRaisesRegex(ValueError, "outside_repository"):
            reports.evidence(self.root, issue)
        file = self.root / "not_image.png"
        file.write_bytes(b"not an image")
        issue["anh_cat_hoac_toa_do"] = "not_image.png"
        with self.assertRaisesRegex(ValueError, "not_png_jpeg"):
            reports.evidence(self.root, issue)

    def test_dossier_evidence_needs_table_key_column(self):
        issue, _ = self.review()
        issue.update(phan="hoso", doi_tuong="fixture.mp4", vi_tri="consent_id",
                     anh_cat_hoac_toa_do="manifest.csv / fixture.mp4 / consent_id")
        self.assertEqual(len(reports.evidence(self.root, issue)), 64)
        issue["anh_cat_hoac_toa_do"] = "manifest.csv"
        with self.assertRaises(ValueError):
            reports.evidence(self.root, issue)

    def test_compare_detects_changed_fields_without_auto_carryover(self):
        previous = self.root / "snapshot.json"
        previous.write_text(json.dumps(reports.snapshot(self.report)), encoding="utf-8")
        self.rows[0]["muc"] = "tb"
        self.save_report()
        result = reports.compare(previous, self.report)
        self.assertEqual(len(result["added_flag_ids"]), 1)
        self.assertEqual(len(result["removed_or_changed_flag_ids"]), 1)
        self.assertFalse(result["auto_approved_carryover"])

    def test_clip_level_issue_may_have_empty_position(self):
        self.rows = [flag("dms", "fixture", "", "lech_kich_ban")]
        self.save_report()
        issue, binding = self.review()
        self.assertTrue(self.audit([issue], [binding])["ok"])

    def test_coverage_requires_twenty_distinct_flags_all_oms_high_and_other_domains(self):
        self.rows = [flag(obj=str(i), pos=f"ann={i}") for i in range(1, 21)]
        self.rows += [flag("dms", "fixture", "3-5", "ear_vs_nhan"),
                      flag("hoso", "fixture.mp4", "consent_id", "thieu_phieu")]
        self.save_report()
        issues, bindings = [], []
        for index, row in enumerate(self.rows):
            issue, binding = self.review()
            evidence = ("manifest.csv / fixture.mp4 / consent_id" if row["phan"] == "hoso"
                        else "toa_do=1,2,30,40")
            issue.update(ma_issue=f"FIXTURE-{index}", phan=row["phan"], doi_tuong=row["doi_tuong"],
                         vi_tri=row["vi_tri"], quy_tac_script=row["quy_tac"], anh_cat_hoac_toa_do=evidence)
            binding.update(ma_issue=issue["ma_issue"], flag_id=identified(self.rows)[index]["flag_id"],
                           evidence_sha256=digest(evidence.encode()))
            issues.append(issue)
            bindings.append(binding)
        self.assertFalse(self.audit(issues[:20], bindings[:20])["rubric_coverage_ready"])
        self.assertTrue(self.audit(issues, bindings)["rubric_coverage_ready"])
        self.assertFalse(self.audit(issues[1:], bindings[1:])["rubric_coverage_ready"])


class RegressionTest(unittest.TestCase):
    def test_arbitrary_count_and_zero_count_are_supported(self):
        for n in (0, 2, 37):
            runner = SimpleNamespace(FLAGS=[], run_checks=lambda data, n=n: [flag() for _ in range(n)])
            self.assertEqual(len(regression.repeat_checks(runner, {"nested": []})), n)

    def test_mutating_input_is_rejected(self):
        def bad(data):
            data["nested"].append(1)
            return []
        with self.assertRaisesRegex(ValueError, "mutated input"):
            regression.repeat_checks(SimpleNamespace(FLAGS=[], run_checks=bad), {"nested": []})

    def test_accumulating_global_flags_is_rejected(self):
        runner = SimpleNamespace(FLAGS=[])
        def bad(data):
            runner.FLAGS.append(flag())
            return [flag()]
        runner.run_checks = bad
        with self.assertRaisesRegex(ValueError, "legacy FLAGS"):
            regression.repeat_checks(runner, {})

    def test_reused_collector_and_nondeterminism_are_rejected(self):
        shared = []
        with self.assertRaisesRegex(ValueError, "collector list reused"):
            regression.repeat_checks(SimpleNamespace(FLAGS=[], run_checks=lambda data: shared), {})
        calls = []
        def changed(data):
            calls.append(1)
            return [flag(detail=str(len(calls)))]
        with self.assertRaisesRegex(ValueError, "differ"):
            regression.repeat_checks(SimpleNamespace(FLAGS=[], run_checks=changed), {})

    def test_routing_in_each_mode_and_double_run_detection(self):
        hoso = SimpleNamespace(CONSENT_MODE="baseline", IDENTITY_MODE="baseline")
        for name in ("hoso_thieu_phieu_co_ban", "todo1_hoso_phieu", "hoso_danh_tinh_co_ban", "tuychon_danh_tinh_nang_cao"):
            setattr(hoso, name, lambda data, emit: None)
        def good(data):
            getattr(hoso, "hoso_thieu_phieu_co_ban" if hoso.CONSENT_MODE == "baseline" else "todo1_hoso_phieu")(data, None)
            getattr(hoso, "hoso_danh_tinh_co_ban" if hoso.IDENTITY_MODE == "baseline" else "tuychon_danh_tinh_nang_cao")(data, None)
        runner = SimpleNamespace(run_checks=good)
        for consent in ("baseline", "todo1"):
            for identity in ("baseline", "advanced"):
                hoso.CONSENT_MODE, hoso.IDENTITY_MODE = consent, identity
                self.assertEqual(sum(regression.check_routing(runner, hoso, {}).values()), 2)
        def bad(data):
            good(data)
            hoso.hoso_thieu_phieu_co_ban(data, None)
        runner.run_checks = bad
        with self.assertRaisesRegex(ValueError, "routing invalid"):
            regression.check_routing(runner, hoso, {})


if __name__ == "__main__":
    unittest.main()
