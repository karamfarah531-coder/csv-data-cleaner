# CSV Data Cleaner

![Tests](https://github.com/karamfarah531-coder/csv-data-cleaner/actions/workflows/tests.yml/badge.svg)

A command-line tool that cleans messy CSV files — the kind you get from forms, exports and spreadsheets — and tells you exactly what it changed.

## What it fixes

- Messy column names → `snake_case`
- Extra spaces and blank cells
- Empty rows and duplicate rows
- Mixed date formats (`05/01/2025`, `14 March 2025`, `2025/04/02`) → `2025-01-05`
- Numbers stored as text (`"1,250"`) → `1250`
- Inconsistent capitalization (`ahmad khalil`, `LINA HADDAD`) → `Ahmad Khalil`, `Lina Haddad`

## Example

```bash
pip install -r requirements.txt
python clean_csv.py samples/customers_messy.csv -o customers_clean.csv \
    --dates "Signup Date" --title-case "Full Name" City
```

```
Rows: 7 -> 5
 - Renamed columns: 'Customer ID'->'customer_id', ' Full Name '->'full_name', ...
 - Removed 1 empty row(s)
 - Title-cased 'full_name'
 - Title-cased 'city'
 - Parsed dates in 'signup_date' (1 unreadable -> blank)
 - Converted 'customer_id' to numbers
 - Converted 'total_spent' to numbers
 - Removed 1 duplicate row(s)
Saved: customers_clean.csv
```

## Tests

```bash
pip install pytest
pytest
```

## Tools

Python · pandas · argparse · pytest
