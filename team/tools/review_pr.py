"""Read-only PR policy audit against Git objects; never checkout or execute PR code."""
import argparse
import ast
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

REPO = "PHai237/K5-L2-DAY23-NHOM47-CabinDataQC"
SCAFFOLD = "2ca0f79638ea1f7198d0eb30f3ac891aac4a7d2b"
MEMBERS = {"duong": ("feat/duong-hoso", "hoso"),
           "hung": ("feat/hung-dms", "dms"), "ha": ("feat/ha-oms", "oms")}
HANDOFFS = ("IMPLEMENTATION.md", "TEST_RESULTS.md", "QC_RULES.md", "AI_RULES.md", "REVIEW_NOTES.md")
SECRET = re.compile(rb"(?:sk-(?:proj-)?[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{30,}|"
                    rb"github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
LITERAL_SECRET = re.compile(rb"(?i)(?:api[_-]?key|token|password)\s*=\s*['\"][^'\"\r\n]{16,}['\"]")
ARTIFACT_SUFFIXES = {".zip", ".7z", ".tar", ".gz", ".mp4", ".avi", ".exe", ".dll", ".pyc",
                     ".log", ".pt", ".pth", ".pkl", ".npy", ".bin"}


def git(root, *args, check=True):
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=60)
    if check and proc.returncode:
        raise ValueError(f"git {args[0]} failed (exit {proc.returncode}); verify objects/refs locally")
    return proc


def allowed(path, member, personal_report=None):
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or "\\" in path:
        return False
    part = MEMBERS[member][1]
    if path in {f"src/qc_{part}.py", f"tests/test_qc_{part}.py"}:
        return True
    if path.startswith(f"team/handoffs/{member}/"):
        return True
    return (path == personal_report and path != "report/team/group_report.md"
            and bool(re.fullmatch(r"report/team/[A-Za-z0-9-]+_[^/]+\.md", path)))


def inspect_blob(path, data, mode):
    """Return reasons only, never secret values or source snippets."""
    errors = []
    p = PurePosixPath(path)
    low = path.lower()
    if mode not in {"100644", "100755"}:
        errors.append("symlink_submodule_or_nonregular_file")
    if (any(part in {"local", ".venv", "venv", "__pycache__"} for part in p.parts)
            or p.name.lower().startswith((".env", "tu_cham_")) or p.suffix.lower() in ARTIFACT_SUFFIXES
            or re.search(r"(?:^|/)report[^/]*\.csv$", low)):
        errors.append("artifact_secret_file_or_private_self_assessment")
    if len(data) > 5 * 1024 * 1024:
        errors.append("file_over_5MiB_review_size_policy")
    if SECRET.search(data) or LITERAL_SECRET.search(data):
        errors.append("credential_pattern_redacted")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        image = ((p.suffix.lower() == ".png" and data.startswith(b"\x89PNG\r\n\x1a\n"))
                 or (p.suffix.lower() in {".jpg", ".jpeg"} and data.startswith(b"\xff\xd8\xff")))
        if not image:
            errors.append("unexpected_binary_or_non_utf8_file")
    return errors


def validate_metadata(meta, member):
    if (not isinstance(meta, dict) or any(not isinstance(meta.get(side), dict)
            or not isinstance(meta[side].get("repo"), dict) for side in ("base", "head"))):
        return ["invalid_PR_metadata_shape"]
    errors = []
    for side in ("base", "head"):
        value = meta.get(side) or {}
        if (value.get("repo") or {}).get("full_name") != REPO:
            errors.append(f"{side}_repository_must_be_team_fork")
        if not isinstance(value.get("sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", value.get("sha", "")):
            errors.append(f"invalid_{side}_sha")
    if meta.get("base", {}).get("ref") != "lead/integration":
        errors.append("base_branch_must_be_lead_integration")
    if meta.get("head", {}).get("ref") != MEMBERS[member][0]:
        errors.append("head_branch_does_not_match_member")
    return errors


def audit(root, meta, member, personal_report=None):
    errors = validate_metadata(meta, member)
    if errors:
        return {"ok": False, "member": member, "errors": errors}
    sides = {side: {"ref": meta.get(side, {}).get("ref"), "sha": meta.get(side, {}).get("sha"),
                    "repo": (meta.get(side, {}).get("repo") or {}).get("full_name")}
             for side in ("base", "head")}
    result = {"member": member, **sides,
              "errors": errors, "files": [], "handoffs": {},
              "limitations": ["Presence is not proof of real tests/manual QC or author identity.",
                              "Secret scanning uses patterns; human review remains required.",
                              "This tool never executes PR code; regression is a separate step."]}
    base, head = meta["base"]["sha"], meta["head"]["sha"]
    for label, sha in (("base", base), ("head", head)):
        git(root, "cat-file", "-e", f"{sha}^{{commit}}")
        if git(root, "merge-base", "--is-ancestor", SCAFFOLD, sha, check=False).returncode:
            errors.append(f"{label}_does_not_descend_from_scaffold")
    merge_base = git(root, "merge-base", base, head).stdout.decode().strip()
    result["merge_base"] = merge_base
    raw = git(root, "diff", "--raw", "--no-abbrev", "--no-renames", "-z", merge_base, head).stdout.split(b"\0")
    for i in range(0, len(raw) - 1, 2):
        info, path = raw[i].decode().split(), raw[i + 1].decode("utf-8")
        old_mode, new_mode, status = info[0][1:], info[1], info[4]
        item = {"path": path, "status": status, "errors": []}
        if not allowed(path, member, personal_report):
            item["errors"].append("outside_member_ownership")
        # Scan both removed and added blobs, so a secret added then removed from a diff
        # still triggers review of the visible sides. Intermediate commits need history scan below.
        for sha, mode in ((merge_base, old_mode), (head, new_mode)):
            if mode != "000000":
                data = git(root, "show", f"{sha}:{path}").stdout
                item["errors"].extend(inspect_blob(path, data, mode))
        item["errors"] = sorted(set(item["errors"]))
        result["files"].append(item)
        errors.extend(f"{path}: {reason}" for reason in item["errors"])
    if git(root, "diff", "--check", merge_base, head, check=False).returncode:
        errors.append("git_diff_check_failed")
    # Check every new commit too: a reverted dataset/secret edit must not disappear from audit.
    history = git(root, "rev-list", head, "--not", base).stdout.decode().splitlines()
    for commit in history:
        parents = git(root, "rev-list", "--parents", "-n", "1", commit).stdout.decode().split()[1:]
        reviewed_parents = [p for p in parents if not git(root, "merge-base", "--is-ancestor", p, base, check=False).returncode]
        changes = git(root, "diff-tree", "--root", "-m", "--no-commit-id", "--name-only", "-r",
                      "--no-renames", "-z", commit).stdout.split(b"\0")
        for entry in set(changes) - {b""}:
            path = entry.decode("utf-8")
            blob = git(root, "show", f"{commit}:{path}", check=False)
            base_blob = git(root, "show", f"{base}:{path}", check=False)
            # A merge of reviewed integration commits may inherit protected files.
            # Ignore such paths only when their exact blob equals the reviewed base.
            inherited_base = (blob.returncode == base_blob.returncode and blob.stdout == base_blob.stdout)
            if not inherited_base and not allowed(path, member, personal_report):
                for parent in reviewed_parents:
                    inherited = git(root, "show", f"{parent}:{path}", check=False)
                    if blob.returncode == inherited.returncode and blob.stdout == inherited.stdout:
                        inherited_base = True
                        break
            if not allowed(path, member, personal_report) and not inherited_base:
                errors.append(f"history:{commit}:{path}: outside_member_ownership")
            if blob.returncode == 0:
                errors.extend(f"history:{commit}:{path}: {why}"
                              for why in inspect_blob(path, blob.stdout, "100644"))
    result["new_commits_audited"] = len(history)
    for name in HANDOFFS:
        path = f"team/handoffs/{member}/{name}"
        blob = git(root, "show", f"{head}:{path}", check=False)
        content = blob.stdout.decode("utf-8", errors="replace").strip()
        has_body = any(line.strip() and not line.lstrip().startswith("#") for line in content.splitlines())
        present = blob.returncode == 0 and has_body and "\ufffd" not in content
        result["handoffs"][name] = present
        if not present:
            errors.append(f"missing_or_empty_handoff:{path}")
    test_path = f"tests/test_qc_{MEMBERS[member][1]}.py"
    blob = git(root, "show", f"{head}:{test_path}", check=False)
    try:
        tree = ast.parse(blob.stdout.decode("utf-8-sig"))
        count = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
                    for n in ast.walk(tree))
    except (SyntaxError, UnicodeError):
        count = 0
    if not count:
        errors.append("member_test_file_missing_or_no_test_functions")
    result["test_functions_static_count"] = count
    result["errors"] = sorted(set(errors))
    result["ok"] = not result["errors"]
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--member", choices=MEMBERS, required=True)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--metadata", type=Path, help="Raw GitHub REST pull JSON; commits must exist locally")
    source.add_argument("--pr", type=int, help="Read metadata with gh; fetch exact SHAs from team origin")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--personal-report", help="Explicitly approved own report path; Lead must confirm identity")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.out and not args.out.resolve().is_relative_to(args.root.resolve() / "local"):
        print(json.dumps({"ok": False, "errors": ["audit output must stay under repository local/"]}))
        return 1
    try:
        if args.metadata:
            meta = json.loads(args.metadata.read_text(encoding="utf-8-sig"))
        else:
            meta = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/pulls/{args.pr}"], timeout=30))
            if not validate_metadata(meta, args.member):
                remote = git(args.root, "remote", "get-url", "origin").stdout.decode().strip()
                if remote not in {f"https://github.com/{REPO}.git", f"https://github.com/{REPO}"}:
                    raise ValueError("origin must be exact team HTTPS fork before fetch")
                for side in ("base", "head"):
                    git(args.root, "fetch", "--no-tags", "origin", meta[side]["sha"])
        result = audit(args.root, meta, args.member, args.personal_report)
    except (ValueError, OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        result = {"ok": False, "errors": [str(exc)]}
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
