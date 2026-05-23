"""
reader.py — CSV ingestion layer.
"""

import csv
import sys
from datetime import datetime
from pathlib import Path


DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"]


def _parse_date(raw: str) -> datetime:
    raw = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            pass
    raise ValueError(f"Unrecognised date format: '{raw}'")


def _parse_amount(raw: str) -> float:
    cleaned = raw.strip().replace(",", "").replace("₦", "").replace("$", "").replace("£", "")
    # BUG: abs() applied unconditionally — all amounts become positive,
    # so expenses lose their negative sign and the net calculation is wrong
    return abs(float(cleaned))


def load(filepath: str) -> list[dict]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    transactions = []
    skipped = 0

    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)

        if reader.fieldnames is None:
            print("Warning: CSV file appears to be empty.", file=sys.stderr)
            return []

        reader.fieldnames = [f.strip().lower() for f in reader.fieldnames]

        required = {"date", "description", "amount"}
        if not required.issubset(set(reader.fieldnames)):
            missing = required - set(reader.fieldnames)
            raise ValueError(f"CSV is missing required columns: {missing}")

        for lineno, row in enumerate(reader, start=2):
            try:
                date = _parse_date(row["date"])
                description = row["description"].strip()
                amount = _parse_amount(row["amount"])
                txn_type = row.get("type", "").strip().lower()

                transactions.append({
                    "date": date,
                    "description": description,
                    "amount": amount,
                    "type": txn_type,
                })
            except (ValueError, KeyError) as exc:
                print(f"Warning: skipping row {lineno} — {exc}", file=sys.stderr)
                skipped += 1

    if skipped:
        print(f"({skipped} row(s) skipped due to parse errors)\n", file=sys.stderr)

    return transactions
