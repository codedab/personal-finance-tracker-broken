#!/usr/bin/env python3
"""
tracker.py — entry point for the Personal Finance Tracker CLI.

Usage:
    python tracker.py                        # uses transactions.csv in the same folder
    python tracker.py path/to/file.csv       # explicit file path
    python tracker.py --help
"""

import sys
from pathlib import Path

from reader import load
from categoriser import categorise
from summariser import build_monthly_summary, month_totals
from printer import (
    print_header,
    print_monthly_report,
    print_annual_summary,
    print_footer,
)


def _resolve_filepath(args: list[str]) -> str:
    if "--help" in args or "-h" in args:
        print(__doc__)
        sys.exit(0)

    if len(args) > 1:
        return args[1]

    default = Path(__file__).parent / "transactions.csv"
    if default.exists():
        return str(default)

    print(
        "Error: No CSV file specified and no transactions.csv found in the current directory.\n"
        "Usage: python tracker.py [path/to/transactions.csv]",
        file=sys.stderr,
    )
    sys.exit(1)


def main():
    filepath = _resolve_filepath(sys.argv)

    try:
        transactions = load(filepath)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except ValueError as exc:
        print(f"Error reading CSV: {exc}", file=sys.stderr)
        sys.exit(1)

    if not transactions:
        print("No transactions found in the file.", file=sys.stderr)
        sys.exit(0)

    for txn in transactions:
        txn["category"] = categorise(txn["description"])

    summary = build_monthly_summary(transactions)

    print_header()

    for (year, month), month_data in summary.items():
        totals = month_totals(month_data)
        # BUG: passes `month` (which is actually .day due to summariser bug)
        # directly into print_monthly_report — calendar.month_name[31] raises
        # an IndexError crash at runtime when day values exceed 12
        print_monthly_report(year, month, month_data, totals)

    print_annual_summary(transactions, summary)
    print_footer(len(transactions), filepath)


if __name__ == "__main__":
    main()
