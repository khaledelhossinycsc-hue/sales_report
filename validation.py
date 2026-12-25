"""Validation rules for cleaned sales transaction rows."""

VALID_STATUSES: set[str] = {"paid", "pending", "refunded", "cancelled"}


def validate_row(row: dict[str, str], seen_ids: set[str]) -> dict[str, object]:
    """Validate a cleaned row, convert numeric fields, and return a validated dict."""
    transaction_id = row["transaction_id"]
    customer = row["customer"]
    status = row["status"]
    raw_quantity = row["quantity"]
    raw_price = row["unit_price"]

    if not customer:
        raise ValueError("missing customer")

    try:
        quantity = int(raw_quantity)
    except ValueError as exc:
        raise ValueError(f"quantity is not a whole number: {raw_quantity}") from exc

    if quantity <= 0:
        raise ValueError(f"quantity must be positive, got {quantity}")

    try:
        unit_price = float(raw_price)
    except ValueError as exc:
        raise ValueError(f"unit_price is not a valid number: {raw_price}") from exc

    if unit_price <= 0:
        raise ValueError(f"price must be positive, got {unit_price}")

    if status not in VALID_STATUSES:
        raise ValueError(f"unknown status: {status}")

    if transaction_id in seen_ids:
        raise ValueError(f"duplicate transaction_id: {transaction_id}")

    seen_ids.add(transaction_id)
    line_total = round(quantity * unit_price, 2)

    return {
        "transaction_id": transaction_id,
        "date": row["date"],
        "customer": customer,
        "city": row["city"],
        "product": row["product"],
        "quantity": quantity,
        "unit_price": unit_price,
        "status": status,
        "line_total": line_total,
    }