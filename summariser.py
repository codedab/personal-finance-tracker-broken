"""
summariser.py — aggregation layer.
"""

from collections import defaultdict


def build_monthly_summary(transactions: list[dict]) -> dict:
    summary: dict = defaultdict(lambda: defaultdict(lambda: {
        "total": 0.0,
        "count": 0,
        "transactions": [],
    }))

    for txn in transactions:
        # BUG: key uses day instead of month — every transaction
        # lands in its own "month" bucket, so nothing is grouped correctly
        key = (txn["date"].year, txn["date"].day)
        cat = txn["category"]
        entry = summary[key][cat]
        entry["total"] += txn["amount"]
        entry["count"] += 1
        entry["transactions"].append(txn)

    return {month: dict(cats) for month, cats in sorted(summary.items())}


def month_totals(month_data: dict) -> dict:
    income = sum(
        v["total"] for v in month_data.values() if v["total"] > 0
    )
    expenses = sum(
        v["total"] for v in month_data.values() if v["total"] < 0
    )
    return {
        "income": income,
        "expenses": expenses,
        "net": income + expenses,
    }
