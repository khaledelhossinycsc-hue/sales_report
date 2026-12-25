"""Pure summary calculation functions for validated sales rows."""


def paid_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    """Return only valid rows whose status is 'paid'."""
    return [row for row in rows if row["status"] == "paid"]


def paid_revenue(rows: list[dict[str, object]]) -> float:
    """Return total revenue from paid rows rounded to 2 decimals."""
    total = sum(float(row["line_total"]) for row in paid_rows(rows))
    return round(total, 2)


def average_paid_order(rows: list[dict[str, object]]) -> float:
    """Return average paid order value rounded to 2 decimals."""
    paid = paid_rows(rows)
    if not paid:
        return 0.0
    return round(paid_revenue(rows) / len(paid), 2)


def largest_paid_order(rows: list[dict[str, object]]) -> tuple[str, float]:
    """Return (transaction_id, line_total) for the largest paid order."""
    best_id = ""
    best_value = 0.0
    for row in paid_rows(rows):
        value = float(row["line_total"])
        if value > best_value:
            best_value = value
            best_id = str(row["transaction_id"])
    return best_id, round(best_value, 2)


def top_customer(rows: list[dict[str, object]]) -> tuple[str, float]:
    """Return (customer, paid_revenue) for the top customer by paid revenue."""
    totals = revenue_by_key(rows, "customer")
    best_customer = ""
    best_amount = 0.0
    for customer, amount in totals.items():
        if amount > best_amount:
            best_amount = amount
            best_customer = customer
    return best_customer, round(best_amount, 2)


def distinct_customers_count(rows: list[dict[str, object]]) -> int:
    """Return the count of distinct customers among valid rows."""
    return len({str(row["customer"]) for row in rows})


def counts_by_status(rows: list[dict[str, object]]) -> dict[str, int]:
    """Return counts of valid rows per status."""
    counts: dict[str, int] = {}
    for row in rows:
        status = str(row["status"])
        counts[status] = counts.get(status, 0) + 1
    return counts


def revenue_by_key(rows: list[dict[str, object]], field: str) -> dict[str, float]:
    """Aggregate paid revenue by a row field (e.g., city, product, customer)."""
    totals: dict[str, float] = {}
    for row in paid_rows(rows):
        key = str(row[field])
        totals[key] = totals.get(key, 0.0) + float(row["line_total"])
    return {key: round(val, 2) for key, val in totals.items()}


def revenue_by_month(rows: list[dict[str, object]]) -> dict[str, float]:
    """Aggregate paid revenue by YYYY-MM (first 7 characters of date)."""
    totals: dict[str, float] = {}
    for row in paid_rows(rows):
        month = str(row["date"])[:7]
        totals[month] = totals.get(month, 0.0) + float(row["line_total"])
    return {month: round(val, 2) for month, val in totals.items()}


def build_summary(rows_read: int, valid_rows: list[dict[str, object]], rejected_rows: list[tuple[int, str, str]]) -> dict[str, object]:
    """Build the complete FR8 summary dictionary from processed rows."""
    paid = paid_rows(valid_rows)
    largest_id, largest_val = largest_paid_order(valid_rows)
    top_cust, top_val = top_customer(valid_rows)
    return {
        "rows_read": rows_read,
        "valid_count": len(valid_rows),
        "rejected_count": len(rejected_rows),
        "paid_count": len(paid),
        "paid_revenue": paid_revenue(valid_rows),
        "average_paid_order": average_paid_order(valid_rows),
        "largest_paid_order_id": largest_id,
        "largest_paid_order_value": largest_val,
        "top_customer": top_cust,
        "top_customer_revenue": top_val,
        "distinct_customers": distinct_customers_count(valid_rows),
        "counts_by_status": counts_by_status(valid_rows),
        "revenue_by_city": revenue_by_key(valid_rows, "city"),
        "revenue_by_month": revenue_by_month(valid_rows),
        "revenue_by_product": revenue_by_key(valid_rows, "product"),
    }