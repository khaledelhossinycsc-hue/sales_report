# SalesClean Report Generator

Pure-Python (standard library only) CLI tool that cleans a messy sales CSV, rejects invalid rows with reasons, and writes a verified revenue report. Note: all data in `data/sales_transactions.csv` is synthetic.

## Run Commands
- Generate outputs: `python main.py` (or `python sales_report/main.py` from the parent folder)
- Run self-checks: `python checks.py`

## Validation Rules
- `customer` must be non-empty.
- `quantity` must parse as an integer and be greater than 0.
- `unit_price` (after removing `EGP` and spaces) must parse as a float and be greater than 0.
- `status` must be one of `paid`, `pending`, `refunded`, `cancelled`.
- `transaction_id` must be unique among accepted rows.

## Expected Figures & Hand Calculation
- Rows read: 15 | Valid: 9 | Rejected: 6 (rows 5, 6, 7, 10, 14, 15) | Paid count: 6
- Paid revenue: `900.00 + 220.00 + 3200.50 + 6401.00 + 300.00 + 900.00 = 11921.50` EGP
- Average paid order: `11921.50 / 6 = 1986.92` EGP

## AI Usage
Assisted with drafting and reviewing module structure and self-checks on synthetic sample data; all outputs were verified against `checks.py` and hand calculations.