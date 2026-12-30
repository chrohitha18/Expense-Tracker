"""Simple DSA: lists, dictionaries, linear search and built-in sorting."""
from decimal import Decimal, InvalidOperation
from datetime import date

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health",
              "Salary", "Investment", "Other"]

def cents(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or not 0 < amount <= 100000000 or amount * 100 != int(amount * 100):
            raise ValueError
        return int(amount * 100)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Enter a positive amount with at most two decimal places.")

def validate(data):
    title = str(data.get("title", "")).strip()
    kind = data.get("kind")
    category = data.get("category")
    if not title or len(title) > 100 or kind not in ("income", "expense") or category not in CATEGORIES:
        raise ValueError("Enter a description, type and valid category.")
    day = date.fromisoformat(data.get("date", "")).isoformat()
    return title, kind, category, cents(data.get("amount")), day

def summarize(rows):
    income = expense = 0
    categories = {}
    months = {}
    for row in rows:
        amount = row["amount"]
        month = row["date"][:7]
        if month not in months:
            months[month] = {"income": 0, "expense": 0}
        months[month][row["kind"]] += amount
        if row["kind"] == "income":
            income += amount
        else:
            expense += amount
            category = row["category"]
            categories[category] = categories.get(category, 0) + amount
    return {"income": income, "expense": expense, "balance": income - expense,
            "categories": categories, "months": dict(sorted(months.items()))}

def search_sort(rows, query="", category="", sort="newest", kind=""):
    query = query.casefold()
    result = []
    for row in rows:
        if query in row["title"].casefold() and (not category or row["category"] == category) and (not kind or row["kind"] == kind):
            result.append(row)
    if sort == "amount":
        return sorted(result, key=lambda row: row["amount"], reverse=True)
    return sorted(result, key=lambda row: (row["date"], row["id"]), reverse=sort != "oldest")
