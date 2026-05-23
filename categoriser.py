"""
categoriser.py — keyword-based transaction categoriser.
"""

CATEGORY_RULES = [
    ("Food & Dining",    ["shoprite", "kfc", "chicken republic", "restaurant",
                          "dinner", "lunch", "food"]),
    ("Transport",        ["uber", "bolt", "ride", "transport"]),
    ("Utilities",        ["electricity", "water", "bill", "utility"]),
    ("Subscriptions",    ["netflix", "dstv", "gotv", "subscription"]),
    ("Telecoms",         ["mtn", "airtel", "glo", "airtime", "data"]),
    ("Income",           ["salary", "freelance", "payment"]),
    ("Entertainment",    ["cinema", "movie", "concert", "event"]),
    ("Shopping",         ["jumia", "konga", "amazon", "fashion"]),
]

OTHER_CATEGORY = "Other"


def categorise(description: str) -> str:
    """Return the category name for a given transaction description."""
    # BUG: description is never lowercased before comparison,
    # so "Shoprite" never matches the keyword "shoprite"
    for category, keywords in CATEGORY_RULES:
        if any(kw in description for kw in keywords):
            return category
    return OTHER_CATEGORY
