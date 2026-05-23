"""
printer.py — terminal output layer.

All formatting lives here so the rest of the app stays logic-only.
"""

import calendar
from datetime import datetime


# ANSI colour codes — disabled automatically on non-TTY outputs
RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
DIM    = "\033[2m"


def _fmt_amount(amount: float, width: int = 12) -> str:
    """Format a naira amount with sign colouring."""
    symbol = "₦"
    formatted = f"{symbol}{abs(amount):>10,.0f}"
    if amount >= 0:
        return f"{GREEN}{formatted:>{width}}{RESET}"
    return f"{RED}-{symbol}{abs(amount):>9,.0f}{RESET}"


def _month_label(year: int, month: int) -> str:
    return f"{calendar.month_name[month]} {year}"


def print_header():
    width = 60
    print()
    print(f"{BOLD}{CYAN}{'─' * width}{RESET}")
    print(f"{BOLD}{CYAN}{'Personal Finance Tracker':^{width}}{RESET}")
    print(f"{BOLD}{CYAN}{'─' * width}{RESET}")
    print()


def print_monthly_report(year: int, month: int, month_data: dict, totals: dict):
    """Print the full breakdown for one calendar month."""
    label = _month_label(year, month)
    width = 60

    print(f"{BOLD}{'━' * width}{RESET}")
    print(f"{BOLD}  {label}{RESET}")
    print(f"{'━' * width}")

    # Sort: Income first, then expenses largest-to-smallest (most negative first)
    income_cats  = {k: v for k, v in month_data.items() if v["total"] >= 0}
    expense_cats = {k: v for k, v in month_data.items() if v["total"] <  0}

    for cat, data in sorted(income_cats.items()):
        _print_category_row(cat, data)

    if income_cats and expense_cats:
        print(f"  {DIM}{'·' * (width - 4)}{RESET}")

    for cat, data in sorted(expense_cats.items(), key=lambda x: x[1]["total"]):
        _print_category_row(cat, data)

    print(f"{'─' * width}")
    _print_totals_row(totals)
    print()


def _print_category_row(category: str, data: dict):
    count = data["count"]
    total = data["total"]
    txn_word = "transaction" if count == 1 else "transactions"
    count_str = f"{DIM}({count} {txn_word}){RESET}"
    amount_str = _fmt_amount(total)
    print(f"  {category:<22} {count_str:<30} {amount_str}")


def _print_totals_row(totals: dict):
    income   = totals["income"]
    expenses = totals["expenses"]
    net      = totals["net"]

    print(f"  {'Total Income':<22} {'':30} {_fmt_amount(income)}")
    print(f"  {'Total Expenses':<22} {'':30} {_fmt_amount(expenses)}")
    net_label = f"{BOLD}Net{RESET}"
    net_colour = GREEN if net >= 0 else RED
    print(f"  {BOLD}{'Net':<22}{RESET} {'':30} {net_colour}{BOLD}{'₦':>2}{net:>9,.0f}{RESET}")


def print_annual_summary(transactions: list[dict], summary: dict):
    """Print a one-line-per-month overview table."""
    if not summary:
        return

    years = sorted({k[0] for k in summary})
    width = 60

    for year in years:
        print(f"{BOLD}{CYAN}  Annual Overview — {year}{RESET}")
        print(f"  {'Month':<12} {'Income':>14} {'Expenses':>14} {'Net':>14}")
        print(f"  {'─'*12} {'─'*14} {'─'*14} {'─'*14}")

        year_income = year_expenses = 0.0
        for (y, m), month_data in summary.items():
            if y != year:
                continue
            from summariser import month_totals
            t = month_totals(month_data)
            year_income   += t["income"]
            year_expenses += t["expenses"]
            net = t["net"]
            net_col = GREEN if net >= 0 else RED
            month_name = calendar.month_abbr[m]
            print(
                f"  {month_name:<12}"
                f" {GREEN}₦{t['income']:>12,.0f}{RESET}"
                f" {RED}-₦{abs(t['expenses']):>11,.0f}{RESET}"
                f" {net_col}{'₦' if net >= 0 else '-₦'}{abs(net):>12,.0f}{RESET}"
            )

        year_net = year_income + year_expenses
        net_col  = GREEN if year_net >= 0 else RED
        print(f"  {'─'*12} {'─'*14} {'─'*14} {'─'*14}")
        print(
            f"  {'TOTAL':<12}"
            f" {GREEN}₦{year_income:>12,.0f}{RESET}"
            f" {RED}-₦{abs(year_expenses):>11,.0f}{RESET}"
            f" {net_col}{'₦' if year_net >= 0 else '-₦'}{abs(year_net):>12,.0f}{RESET}"
        )
        print()


def print_footer(transaction_count: int, filepath: str):
    print(f"  {DIM}Source: {filepath}  ·  {transaction_count} transactions processed{RESET}")
    print()
