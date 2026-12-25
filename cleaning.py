"""Row and field cleaning helpers for SalesClean Report Generator."""


def clean_price_text(raw_price: str) -> str:
    """Remove currency label 'EGP' and surrounding/internal whitespace."""
    return raw_price.replace("EGP", "").replace(" ", "").strip()


def clean_row(raw_row: dict[str, str]) -> dict[str, str]:
    """Return a new dictionary with cleaned string fields without mutating input."""
    return {
        "transaction_id": raw_row.get("transaction_id", "").strip(),
        "date": raw_row.get("date", "").strip(),
        "customer": raw_row.get("customer", "").strip().title(),
        "city": raw_row.get("city", "").strip().title(),
        "product": raw_row.get("product", "").strip().title(),
        "quantity": raw_row.get("quantity", "").strip(),
        "unit_price": clean_price_text(raw_row.get("unit_price", "")),
        "status": raw_row.get("status", "").strip().lower(),
    }