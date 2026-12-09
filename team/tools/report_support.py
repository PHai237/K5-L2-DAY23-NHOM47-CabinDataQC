"""Lead-only validation/provenance helpers; uses official rule mapping without changing it."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import cham_report as grade
from qc_common import COT_REPORT


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(rows):
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def validate_rows(rows):
    for index, row in enumerate(rows, 2):
        if set(row) != set(COT_REPORT) or not all(isinstance(v, str) for v in row.values()):
            raise ValueError(f"row {index}: need exactly seven string fields")
        part = row["phan"]
        if part not in grade.QUY_TAC or row["quy_tac"] not in grade.QUY_TAC[part]:
            raise ValueError(f"row {index}: invalid domain/QC code")
        if row["muc"] not in {"cao", "tb", "thap"}:
            raise ValueError(f"row {index}: invalid severity")
        if any(not row[k].strip() for k in COT_REPORT if k != "vi_tri"):
            raise ValueError(f"row {index}: empty required field")
        pos = row["vi_tri"]
        if part == "dms" and pos:
            if not grade.KHOANG.fullmatch(pos):
                raise ValueError(f"row {index}: invalid DMS position")
            a, _, b = pos.partition("-")
            if b and int(a) > int(b):
                raise ValueError(f"row {index}: reversed report interval")
        if part == "oms" and (not row["doi_tuong"].isdigit() or not grade.ANN.fullmatch(pos)):
            raise ValueError(f"row {index}: OMS needs numeric image_id and ann position")
        if part == "hoso" and not pos.strip():
            raise ValueError(f"row {index}: missing dossier column/matrix cell")


def read_report(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(COT_REPORT):
            raise ValueError("report header/order must equal the seven official columns")
        rows = list(reader)
    validate_rows(rows)
    return rows


def identified(rows):
    counts, result = {}, []
    for row in rows:
        key = digest(canonical([row]))
        counts[key] = counts.get(key, 0) + 1
        result.append({"flag_id": f"{key}:{counts[key]}", **row})
    return result


def rule_scope(row):
    return grade.DIEM_CONG if row["quy_tac"] in grade.QUY_TAC_DIEM_CONG else grade.BAT_BUOC


def write_csv(path, columns, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def local_output(root, path):
    root, path = Path(root).resolve(), Path(path).resolve()
    if not path.is_relative_to(root / "local"):
        raise ValueError("generated outputs must stay under repository local/; official files are read-only")
    path.mkdir(parents=True, exist_ok=True)
    return path
