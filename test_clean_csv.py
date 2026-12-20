import pandas as pd

from clean_csv import clean


def test_clean_sample():
    df = pd.read_csv("samples/customers_messy.csv", dtype=str, keep_default_na=False)
    out, report = clean(df, dates=["Signup Date"], title_case=["Full Name", "City"])

    assert list(out.columns) == ["customer_id", "full_name", "city", "signup_date", "total_spent"]
    assert len(out) == 5                       # 1 empty + 1 duplicate removed
    assert out.loc[0, "full_name"] == "Ahmad Khalil"
    assert out.loc[0, "signup_date"] == "2025-01-05"
    assert out.loc[0, "total_spent"] == 1250
    assert out.loc[3, "signup_date"] == "2025-04-02"  # year-first kept
    assert pd.isna(out.loc[4, "signup_date"])  # "not a date" becomes blank
    assert any("duplicate" in r for r in report)
