"""Self-check script comparing pipeline outputs against the brief's answer key."""

from main import DEFAULT_CSV_PATH, load_rows, process_rows
from reporting import build_summary


def main() -> None:
    """Run checks and print True/False for every expected figure."""
    raw_rows = load_rows(DEFAULT_CSV_PATH)
    valid_rows, rejected_rows = process_rows(raw_rows)
    summary = build_summary(len(raw_rows), valid_rows, rejected_rows)

    rejected_numbers = [item[0] for item in rejected_rows]

    checks = {
        "rows_read": summary["rows_read"] == 15,
        "valid_count": summary["valid_count"] == 9,
        "rejected_count": summary["rejected_count"] == 6,
        "paid_count": summary["paid_count"] == 6,
        "paid_revenue": summary["paid_revenue"] == 11921.50,
        "average_paid_order": summary["average_paid_order"] == 1986.92,
        "largest_paid_order": (
            summary["largest_paid_order_id"] == "T009"
            and summary["largest_paid_order_value"] == 6401.00
        ),
        "top_customer": (
            summary["top_customer"] == "Ahmed"
            and summary["top_customer_revenue"] == 6401.00
        ),
        "distinct_customers": summary["distinct_customers"] == 7,
        "counts_by_status": summary["counts_by_status"]
        == {"paid": 6, "refunded": 1, "pending": 1, "cancelled": 1},
        "revenue_by_city": summary["revenue_by_city"]
        == {"Alexandria": 3200.50, "Cairo": 1200.00, "Giza": 7521.00},
        "revenue_by_month": summary["revenue_by_month"]
        == {"2024-03": 10721.50, "2024-04": 1200.00},
        "revenue_by_product": summary["revenue_by_product"]
        == {
            "Headset": 300.00,
            "Keyboard": 1800.00,
            "Monitor": 9601.50,
            "Mouse": 220.00,
        },
        "rejected_row_numbers": rejected_numbers == [5, 6, 7, 10, 14, 15],
    }

    for name, passed in checks.items():
        print(f"{name}: {passed}")


if __name__ == "__main__":
    main()