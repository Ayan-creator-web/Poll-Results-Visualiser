"""
Poll Results Visualizer - Data Cleaning Module
================================================
Handles:
  - Missing value detection & removal
  - Duplicate response removal
  - Label standardisation
  - Date validation
  - Data quality report generation
"""

import pandas as pd
import numpy as np
import os


VALID_VALUES = {
    "overall_satisfaction": ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"],
    "product_preference":   ["Product A", "Product B", "Product C", "Product D"],
    "would_recommend":      ["Definitely Yes", "Probably Yes", "Not Sure", "Probably No", "Definitely No"],
    "service_quality":      ["Excellent", "Good", "Average", "Poor"],
    "price_fairness":       ["Very Fair", "Fair", "Neutral", "Unfair", "Very Unfair"],
    "region":               ["North", "South", "East", "West", "Central"],
    "age_group":            ["18-24", "25-34", "35-44", "45-54", "55+"],
    "gender":               ["Male", "Female", "Other"],
}


def load_raw_data(path: str = "data/poll_data_raw.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"✓ Loaded {len(df)} rows from {path}")
    return df


def generate_quality_report(df: pd.DataFrame) -> dict:
    """Return a dict summarising data-quality issues BEFORE cleaning."""
    report = {
        "total_rows":       len(df),
        "total_columns":    len(df.columns),
        "missing_values":   int(df.isnull().sum().sum()),
        "duplicate_rows":   int(df.duplicated().sum()),
        "invalid_entries":  {},
    }
    for col, valid in VALID_VALUES.items():
        if col in df.columns:
            bad = df[~df[col].isin(valid) & df[col].notna()]
            if len(bad):
                report["invalid_entries"][col] = len(bad)
    return report


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    original_len = len(df)

    # 1 — Strip whitespace from all string columns
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda c: c.str.strip())

    # 2 — Validate & parse dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")

    # 3 — Remove rows with missing values
    df = df.dropna()

    # 4 — Remove duplicate respondent IDs
    df = df.drop_duplicates(subset=["respondent_id"])

    # 5 — Remove rows with invalid categorical values
    for col, valid in VALID_VALUES.items():
        if col in df.columns:
            df = df[df[col].isin(valid)]

    df = df.reset_index(drop=True)
    print(f"✓ Cleaned: {original_len} → {len(df)} rows  (removed {original_len - len(df)})")
    return df


def save_clean_data(df: pd.DataFrame, path: str = "data/poll_data_clean.csv") -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"✓ Saved cleaned data → {path}")


def print_quality_report(report: dict) -> None:
    print("\n" + "=" * 45)
    print("  DATA QUALITY REPORT")
    print("=" * 45)
    print(f"  Total rows      : {report['total_rows']}")
    print(f"  Total columns   : {report['total_columns']}")
    print(f"  Missing values  : {report['missing_values']}")
    print(f"  Duplicate rows  : {report['duplicate_rows']}")
    if report["invalid_entries"]:
        print("  Invalid entries :")
        for col, cnt in report["invalid_entries"].items():
            print(f"    {col}: {cnt}")
    else:
        print("  Invalid entries : None")
    print("=" * 45 + "\n")


if __name__ == "__main__":
    df_raw    = load_raw_data("data/poll_data_raw.csv")
    report    = generate_quality_report(df_raw)
    print_quality_report(report)
    df_clean  = clean_data(df_raw)
    save_clean_data(df_clean, "data/poll_data_clean.csv")
