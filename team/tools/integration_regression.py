"""Exercise an already-reviewed checkout; no baseline-count target or business-rule implementation."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import pickle
import subprocess
import sys
from unittest.mock import patch

from report_support import ROOT, COT_REPORT, canonical, digest, local_output, read_report, validate_rows


def fingerprint(value):
    return digest(pickle.dumps(value, protocol=4))


def repeat_checks(runner, data, repeats=3):
    """Compare same-process runs and both input/global-state fingerprints; no expected flag count."""
    if repeats < 2:
        raise ValueError("need at least two runs")
    original = fingerprint(data)
    legacy = fingerprint(runner.FLAGS)
    first = None
    objects = []
    for _ in range(repeats):
        rows = runner.run_checks(data)
        validate_rows(rows)
        if fingerprint(data) != original:
            raise ValueError("checker mutated input L")
        if fingerprint(runner.FLAGS) != legacy:
            raise ValueError("run_checks mutated legacy FLAGS")
        if any(rows is previous for previous in objects):
            raise ValueError("collector list reused across runs")
        frozen = canonical(rows)
        if first is not None and frozen != first:
            raise ValueError("report values/order differ between repeated runs")
        first = frozen
        objects.append(rows)
    return objects[0]


def check_routing(runner, hoso, data):
    """Count real dispatcher calls; both baseline and replacement modes must be exclusive."""
    pairs = [("CONSENT_MODE", {"baseline": "hoso_thieu_phieu_co_ban", "todo1": "todo1_hoso_phieu"}),
             ("IDENTITY_MODE", {"baseline": "hoso_danh_tinh_co_ban", "advanced": "tuychon_danh_tinh_nang_cao"})]
    counts = {}
    from contextlib import ExitStack
    with ExitStack() as stack:
        mocks, expected = {}, set()
        for attr, choices in pairs:
            mode = getattr(hoso, attr)
            if mode not in choices:
                raise ValueError(f"invalid {attr}")
            expected.add(choices[mode])
            for name in choices.values():
                mocks[name] = stack.enter_context(patch.object(hoso, name, wraps=getattr(hoso, name)))
        runner.run_checks(data)
        for name, mocked in mocks.items():
            counts[name] = mocked.call_count
            if mocked.call_count != (1 if name in expected else 0):
                raise ValueError(f"old/replacement checker routing invalid: {name}")
    return counts


def file_hashes(paths):
    return {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in sorted(paths) if p.is_file()}


def run(lot, out, repeats=3):
    import kiem_cabin as runner
    import qc_hoso
    lot = Path(lot).resolve()
    if lot not in {(ROOT / "luyen/CAB-L01").resolve(), (ROOT / "lo/CAB-B01").resolve()}:
        raise ValueError("select the supplied CAB-L01 or CAB-B01 lot")
    out = local_output(ROOT, out)
    targets = [out / "cli_1.csv", out / "cli_2.csv", out / "regression.json"]
    if any(p.exists() for p in targets):
        raise ValueError("choose a fresh output folder; never overwrite prior run/evidence")
    before = file_hashes(lot.rglob("*"))
    data = runner.nap_lo(str(lot))
    rows = repeat_checks(runner, data, repeats)
    state_before_route, flags_before_route = fingerprint(data), fingerprint(runner.FLAGS)
    routing = check_routing(runner, qc_hoso, data)
    if fingerprint(data) != state_before_route or fingerprint(runner.FLAGS) != flags_before_route:
        raise ValueError("routing invocation mutated input/global state")
    for index in (1, 2):
        proc = subprocess.run([sys.executable, "-X", "utf8", "src/kiem_cabin.py", str(lot),
                               "--out", str(out / f"cli_{index}.csv")], cwd=ROOT,
                              capture_output=True, text=True, encoding="utf-8")
        (out / f"cli_{index}.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
        if proc.returncode:
            raise ValueError(f"CLI run {index} failed; see local log")
        if read_report(out / f"cli_{index}.csv") != rows:
            raise ValueError("CLI report differs from same-process run")
    if targets[0].read_bytes() != targets[1].read_bytes():
        raise ValueError("CLI CSV byte output is not reproducible")
    if file_hashes(lot.rglob("*")) != before:
        raise ValueError("lot files modified during regression")
    source = file_hashes((ROOT / "src").glob("*.py"))
    result = {"ok": True, "lot": str(lot.relative_to(ROOT)), "same_process_runs": repeats,
              "cli_runs": 2, "flags": len(rows), "header": list(COT_REPORT),
              "input_unmutated": True, "legacy_flags_unmutated": True,
              "collectors_independent": True, "cli_bytes_reproducible": True,
              "routing_call_counts": routing, "data_files_unchanged": len(before),
              "source_hashes": source, "input_hashes": before,
              "head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "working_tree_status": subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True),
              "cli_report_sha256": digest(targets[0].read_bytes()),
              "report_content_sha256": digest(canonical(rows)), "ground_truth_metrics": "not computed"}
    targets[2].write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {k: v for k, v in result.items() if k not in {"source_hashes", "input_hashes", "working_tree_status"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lot", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()
    try:
        result = run(args.lot, args.out_dir, args.repeats)
    except (ValueError, OSError, csv.Error, subprocess.CalledProcessError) as exc:
        result = {"ok": False, "error": str(exc)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
