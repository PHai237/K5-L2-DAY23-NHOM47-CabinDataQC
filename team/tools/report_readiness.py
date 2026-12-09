"""Summarize flags and audit issue evidence; never certify human review or infer ground truth."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import json
from pathlib import Path, PureWindowsPath
import re

from report_support import (ROOT, COT_REPORT, canonical, digest, identified, local_output,
                            read_report, rule_scope, write_csv)

OWNERS = {"hoso": "duong", "dms": "hung", "oms": "ha"}
BINDING_COLUMNS = ("ma_issue", "flag_id", "report_sha256", "reviewed_by", "reviewed_at", "evidence_sha256")
ISSUE_COLUMNS = ("ma_issue", "phan", "doi_tuong", "vi_tri", "anh_cat_hoac_toa_do",
                 "bai_phien_ban_dieu_khoan", "quyet_dinh", "viec_can_lam", "nguoi_xu_ly",
                 "quy_tac_script", "ghi_chu")


def snapshot(report):
    rows = read_report(report)
    return {"report_sha256": digest(Path(report).read_bytes()),
            "content_sha256": digest(canonical(rows)), "flags": identified(rows)}


def prepare(report, out):
    snap = snapshot(report)
    flags = snap["flags"]
    summary = {**snap, "total": len(flags),
               "by_domain": dict(Counter(r["phan"] for r in flags)),
               "by_rule": dict(Counter(r["quy_tac"] for r in flags)),
               "by_severity": dict(Counter(r["muc"] for r in flags)),
               "by_domain_rule_severity": [{"domain": k[0], "rule": k[1], "severity": k[2], "count": n}
                                           for k, n in sorted(Counter((r["phan"], r["quy_tac"], r["muc"])
                                                                      for r in flags).items())],
               "by_rule_scope": {scope: sum(rule_scope(r) == scope for r in flags)
                                 for scope in ("bat_buoc", "diem_cong")},
               "scope_basis": "QC-code groups only; not GT outcomes or precision/recall",
               "human_review_confirmed_by_tool": False}
    out = local_output(ROOT, out)
    if any((out / name).exists() for name in ("summary.json", "review_queue.csv", "oms_cao.csv", "review_bindings_template.csv")):
        raise ValueError("choose a fresh output folder; do not overwrite existing queue/bindings")
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    queue = [{"flag_id": r["flag_id"], "report_sha256": snap["report_sha256"],
              "suggested_owner": OWNERS[r["phan"]], "manual_status": "chua_kiem",
              **{k: r[k] for k in COT_REPORT}} for r in flags]
    columns = ("flag_id", "report_sha256", "suggested_owner", "manual_status", *COT_REPORT)
    write_csv(out / "review_queue.csv", columns, queue)
    write_csv(out / "oms_cao.csv", columns, [r for r in queue if r["phan"] == "oms" and r["muc"] == "cao"])
    # Template only: no issue IDs/reviewers/timestamps or evidence are fabricated.
    write_csv(out / "review_bindings_template.csv", BINDING_COLUMNS,
              [{"flag_id": r["flag_id"], "report_sha256": snap["report_sha256"]} for r in flags])
    return {k: v for k, v in summary.items() if k != "flags"}


def read_csv(path, columns):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(columns):
            raise ValueError(f"{path}: wrong header/order")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"{path}: malformed row")
    return rows


def evidence(root, issue):
    text = issue["anh_cat_hoac_toa_do"].strip()
    if not text or text.lower() in {"todo", "...", "chua_kiem", "n/a"}:
        raise ValueError("missing_evidence")
    if re.search(r"\.(png|jpg|jpeg)$", text, re.I):
        file = (root / text).resolve()
        if PureWindowsPath(text).drive or Path(text).is_absolute() or not file.is_relative_to(root.resolve()):
            raise ValueError("evidence_path_outside_repository")
        if not file.is_file() or file.stat().st_size == 0:
            raise ValueError("evidence_file_missing_or_empty")
        data = file.read_bytes()
        if not (data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff")):
            raise ValueError("evidence_is_not_png_jpeg")
        return digest(data)
    if issue["phan"] == "hoso":
        tokens = issue["vi_tri"].replace("+", " ").split()
        if ".csv" not in text.lower() or issue["doi_tuong"] not in text or any(k not in text for k in tokens):
            raise ValueError("dossier_evidence_needs_table_row_key_and_column")
    elif not re.fullmatch(r"toa_do=-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?", text):
        raise ValueError("visual_evidence_needs_image_or_toa_do=x1,y1,x2,y2")
    else:
        x1, y1, x2, y2 = map(float, text[7:].split(","))
        if x2 <= x1 or y2 <= y1:
            raise ValueError("invalid_evidence_rectangle")
    return digest(text.encode("utf-8"))


def check_issues(report, issues_path, bindings_path, root=ROOT):
    root = Path(root).resolve()
    snap = snapshot(report)
    flags = {r["flag_id"]: r for r in snap["flags"]}
    issues = read_csv(issues_path, ISSUE_COLUMNS)
    bindings = read_csv(bindings_path, BINDING_COLUMNS)
    errors, pending, covered, seen_ids, bound_flags = [], [], set(), set(), set()
    by_issue = {}
    for binding in bindings:
        if not binding["ma_issue"]:  # blank rows in generated template are deliberately unreviewed
            continue
        by_issue.setdefault(binding["ma_issue"], []).append(binding)
    for issue in issues:
        issue_id = issue["ma_issue"].strip()
        reasons = []
        if not issue_id or issue_id in seen_ids:
            reasons.append("missing_or_duplicate_issue_id")
        seen_ids.add(issue_id)
        if any(not issue[k].strip() for k in ISSUE_COLUMNS if k not in {"ghi_chu", "vi_tri"}):
            reasons.append("missing_required_issue_field")
        if issue["quyet_dinh"] not in {"loi_that", "hop_le", "chua_ro"}:
            reasons.append("invalid_decision")
        links = by_issue.get(issue_id, [])
        if len(links) != 1:
            reasons.append("need_exactly_one_report_binding")
        try:
            evidence_hash = evidence(root, issue)
        except ValueError as exc:
            reasons.append(str(exc))
            evidence_hash = None
        for link in links:
            flag = flags.get(link["flag_id"])
            if not flag:
                reasons.append("flag_not_in_final_report")
            elif any(issue[a] != flag[b] for a, b in (("phan", "phan"), ("doi_tuong", "doi_tuong"),
                         ("vi_tri", "vi_tri"), ("quy_tac_script", "quy_tac"))):
                reasons.append("issue_does_not_match_bound_report_flag")
            if link["report_sha256"] != snap["report_sha256"]:
                reasons.append("stale_report_binding")
            if not link["reviewed_by"].strip():
                reasons.append("missing_actual_reviewer")
            try:
                datetime.fromisoformat(link["reviewed_at"])
            except ValueError:
                reasons.append("missing_or_invalid_review_time")
            if link["evidence_sha256"] != evidence_hash:
                reasons.append("missing_or_changed_evidence_hash")
            if link["flag_id"] in bound_flags:
                reasons.append("flag_already_bound_by_another_issue")
            bound_flags.add(link["flag_id"])
        if reasons:
            errors.append({"ma_issue": issue_id, "reasons": sorted(set(reasons))})
        elif issue["quyet_dinh"] == "chua_ro":
            pending.append(issue_id)
        else:
            covered.add(links[0]["flag_id"])
    for orphan in set(by_issue) - seen_ids:
        errors.append({"ma_issue": orphan, "reasons": ["binding_has_no_issue"]})
    oms_high = {key for key, r in flags.items() if r["phan"] == "oms" and r["muc"] == "cao"}
    domains = {flags[key]["phan"] for key in covered}
    missing_domains = sorted({r["phan"] for r in flags.values()} - domains)
    return {"ok": not errors, "rubric_coverage_ready": not errors and not pending and len(covered) >= 20
            and oms_high <= covered and not missing_domains,
            "report_sha256": snap["report_sha256"], "errors": errors, "unresolved_issues": pending,
            "distinct_flags_with_structurally_complete_reviews": len(covered),
            "oms_high_total": len(oms_high), "oms_high_unreviewed": sorted(oms_high - covered),
            "domains_without_review_sample": missing_domains,
            "human_review_authenticity": "Requires human verification; structural checks do not certify truth."}


def compare(previous, report):
    previous, current = json.loads(Path(previous).read_text(encoding="utf-8")), snapshot(report)
    a, b = {r["flag_id"] for r in previous["flags"]}, {r["flag_id"] for r in current["flags"]}
    return {"previous_report_sha256": previous["report_sha256"], "current_report_sha256": current["report_sha256"],
            "same_report_bytes": previous["report_sha256"] == current["report_sha256"],
            "added_flag_ids": sorted(b - a), "removed_or_changed_flag_ids": sorted(a - b),
            "unchanged_flag_ids": sorted(a & b), "auto_approved_carryover": False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--report", type=Path, required=True)
    prep.add_argument("--out-dir", type=Path, required=True)
    audit = sub.add_parser("check-issues")
    audit.add_argument("--report", type=Path, required=True)
    audit.add_argument("--issues", type=Path, required=True)
    audit.add_argument("--bindings", type=Path, required=True)
    diff = sub.add_parser("compare")
    diff.add_argument("--previous", type=Path, required=True)
    diff.add_argument("--report", type=Path, required=True)
    args = ap.parse_args()
    try:
        if args.command == "prepare":
            result = prepare(args.report, args.out_dir)
        elif args.command == "compare":
            result = compare(args.previous, args.report)
        else:
            result = check_issues(args.report, args.issues, args.bindings)
    except (ValueError, OSError, csv.Error) as exc:
        result = {"ok": False, "errors": [str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.command == "check-issues":
        return 0 if result.get("rubric_coverage_ready") else 1
    return 0 if result.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
