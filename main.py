"""CLI entry point for SalesClean Report Generator."""

import csv
import json
from pathlib import Path

from cleaning import clean_row
from reporting import build_summary
from validation import validate_row

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "sales_transactions.csv"
OUTPUT_DIR = PROJECT_ROOT / "output"


def load_rows(csv_path: Path) -> list[dict[str, str]]:
    """Load raw CSV rows as dictionaries using UTF-8 and newline=''."""
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def process_rows(
    raw_rows: list[dict[str, str]],
) -> tuple[list[dict[str, object]], list[tuple[int, str, str]]]:
    """Clean and validate rows, collecting valid rows and rejected row logs."""
    valid_rows: list[dict[str, object]] = []
    rejected_rows: list[tuple[int, str, str]] = []
    seen_ids: set[str] = set()

    for row_number, raw_row in enumerate(raw_rows, start=1):
        cleaned = clean_row(raw_row)
        tx_id = cleaned["transaction_id"]
        try:
            validated = validate_row(cleaned, seen_ids)
        except ValueError as exc:
            rejected_rows.append((row_number, tx_id, str(exc)))
        else:
            valid_rows.append(validated)

    return valid_rows, rejected_rows


def write_rejected(rejected_rows: list[tuple[int, str, str]], out_path: Path) -> None:
    """Write rejected rows to CSV with header row_number,transaction_id,reason."""
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["row_number", "transaction_id", "reason"])
        for row_number, tx_id, reason in rejected_rows:
            writer.writerow([row_number, tx_id, reason])


def write_clean_json(valid_rows: list[dict[str, object]], out_path: Path) -> None:
    """Write valid rows as formatted JSON."""
    with out_path.open("w", encoding="utf-8") as handle:
        json.dump(valid_rows, handle, indent=2)


def write_report(summary: dict[str, object], out_path: Path) -> None:
    """Write formatted summary report to output/report.txt."""
    lines = [
        "SalesClean Report",
        f"Rows read: {summary['rows_read']}",
        f"Valid rows: {summary['valid_count']}",
        f"Rejected rows: {summary['rejected_count']}",
        f"Paid transactions: {summary['paid_count']}",
        f"Paid revenue (EGP): {summary['paid_revenue']:.2f}",
        f"Average paid order (EGP): {summary['average_paid_order']:.2f}",
        f"Largest paid order: {summary['largest_paid_order_id']} ({summary['largest_paid_order_value']:.2f})",
        f"Top customer: {summary['top_customer']} ({summary['top_customer_revenue']:.2f})",
        f"Distinct customers (valid): {summary['distinct_customers']}",
        "",
        "Valid rows by status:",
    ]

    status_counts = summary["counts_by_status"]
    for status in sorted(status_counts):
        lines.append(f"  {status}: {status_counts[status]}")

    for title, key in (
        ("Paid revenue by city", "revenue_by_city"),
        ("Paid revenue by month", "revenue_by_month"),
        ("Paid revenue by product", "revenue_by_product"),
    ):
        lines.append("")
        lines.append(f"{title}:")
        breakdown = summary[key]
        for label in sorted(breakdown):
            lines.append(f"  {label}: {breakdown[label]:.2f}")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Run the SalesClean pipeline and write report artifacts."""
    if not DEFAULT_CSV_PATH.exists():
        print(f"Error: input CSV not found at {DEFAULT_CSV_PATH}")
        return

    raw_rows = load_rows(DEFAULT_CSV_PATH)
    valid_rows, rejected_rows = process_rows(raw_rows)
    summary = build_summary(len(raw_rows), valid_rows, rejected_rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_rejected(rejected_rows, OUTPUT_DIR / "rejected_rows.csv")
    write_clean_json(valid_rows, OUTPUT_DIR / "clean_transactions.json")
    write_report(summary, OUTPUT_DIR / "report.txt")

    print(
        f"Rows read: {summary['rows_read']} | Valid: {summary['valid_count']} | "
        f"Rejected: {summary['rejected_count']} | Paid revenue: {summary['paid_revenue']:.2f}"
    )


if __name__ == "__main__":
    main()