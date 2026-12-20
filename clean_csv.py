"""Clean messy CSV files from the command line.

What it does:
  * trims whitespace and normalizes column names (snake_case)
  * standardizes text case in chosen columns
  * parses date columns into ISO format (YYYY-MM-DD)
  * converts numeric-looking columns ("1,200", " 35 ") to numbers
  * removes fully empty rows and duplicate rows
  * prints a short report of every change

Usage:
    python clean_csv.py samples/customers_messy.csv -o customers_clean.csv \
        --dates signup_date --title-case name city
"""
import argparse
import re
import sys

import pandas as pd


def snake(name: str) -> str:
    name = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip()).strip("_")
    return name.lower()


def parse_date(value):
    """Year-first dates (2025/04/02) stay year-first; others are read day-first (05/01/2025)."""
    if pd.isna(value):
        return pd.NaT
    year_first = bool(re.match(r"\s*\d{4}", str(value)))
    return pd.to_datetime(value, errors="coerce", dayfirst=not year_first)


def clean(df: pd.DataFrame, dates=(), title_case=()) -> tuple[pd.DataFrame, list[str]]:
    report = []
    df = df.copy()

    old = list(df.columns)
    df.columns = [snake(c) for c in df.columns]
    renamed = [f"{o!r}->{n!r}" for o, n in zip(old, df.columns) if o != n]
    if renamed:
        report.append(f"Renamed columns: {', '.join(renamed)}")

    for col in df.select_dtypes(include=["object", "string"]):
        df[col] = df[col].str.strip().replace("", pd.NA)

    before = len(df)
    df = df.dropna(how="all")
    if before - len(df):
        report.append(f"Removed {before - len(df)} empty row(s)")

    for col in title_case:
        col = snake(col)
        if col in df:
            df[col] = df[col].str.title()
            report.append(f"Title-cased '{col}'")

    for col in dates:
        col = snake(col)
        if col in df:
            parsed = df[col].map(parse_date)
            bad = int(parsed.isna().sum() - df[col].isna().sum())
            df[col] = pd.to_datetime(parsed).dt.strftime("%Y-%m-%d")
            report.append(f"Parsed dates in '{col}'" + (f" ({bad} unreadable -> blank)" if bad else ""))

    for col in df.select_dtypes(include=["object", "string"]):
        if col in [snake(d) for d in dates]:
            continue
        stripped = df[col].str.replace(",", "", regex=False)
        nums = pd.to_numeric(stripped, errors="coerce")
        if df[col].notna().sum() and nums.notna().sum() == df[col].notna().sum():
            df[col] = nums
            report.append(f"Converted '{col}' to numbers")

    before = len(df)
    df = df.drop_duplicates()
    if before - len(df):
        report.append(f"Removed {before - len(df)} duplicate row(s)")

    return df.reset_index(drop=True), report


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Clean a messy CSV file.")
    p.add_argument("input")
    p.add_argument("-o", "--output", default=None, help="output path (default: <input>_clean.csv)")
    p.add_argument("--dates", nargs="*", default=[], help="columns to parse as dates")
    p.add_argument("--title-case", nargs="*", default=[], help="columns to Title Case")
    a = p.parse_args(argv)

    df = pd.read_csv(a.input, dtype=str, keep_default_na=False)
    cleaned, report = clean(df, a.dates, a.title_case)
    out = a.output or a.input.rsplit(".", 1)[0] + "_clean.csv"
    cleaned.to_csv(out, index=False)

    print(f"Rows: {len(df)} -> {len(cleaned)}")
    for line in report:
        print(" -", line)
    print(f"Saved: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
