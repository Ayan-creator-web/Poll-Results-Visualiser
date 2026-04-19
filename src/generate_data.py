"""
Poll Results Visualizer - Synthetic Dataset Generator
======================================================
Generates realistic poll/survey data with 250 respondents
across 5 questions, multiple regions, age groups, and genders.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

np.random.seed(42)

QUESTIONS = {
    "overall_satisfaction": {
        "label": "Overall Satisfaction",
        "options": ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"],
        "weights": [0.25, 0.35, 0.20, 0.12, 0.08],
    },
    "product_preference": {
        "label": "Product Preference",
        "options": ["Product A", "Product B", "Product C", "Product D"],
        "weights": [0.38, 0.28, 0.22, 0.12],
    },
    "would_recommend": {
        "label": "Would Recommend",
        "options": ["Definitely Yes", "Probably Yes", "Not Sure", "Probably No", "Definitely No"],
        "weights": [0.30, 0.32, 0.18, 0.12, 0.08],
    },
    "service_quality": {
        "label": "Service Quality",
        "options": ["Excellent", "Good", "Average", "Poor"],
        "weights": [0.28, 0.40, 0.22, 0.10],
    },
    "price_fairness": {
        "label": "Price Fairness",
        "options": ["Very Fair", "Fair", "Neutral", "Unfair", "Very Unfair"],
        "weights": [0.20, 0.35, 0.25, 0.13, 0.07],
    },
}

REGIONS   = ["North", "South", "East", "West", "Central"]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]
GENDERS   = ["Male", "Female", "Other"]

N_RESPONDENTS = 250
START_DATE    = datetime(2025, 1, 1)
END_DATE      = datetime(2025, 3, 31)


def generate_poll_data() -> pd.DataFrame:
    """Generate synthetic poll responses."""
    date_range = (END_DATE - START_DATE).days
    dates = [START_DATE + timedelta(days=np.random.randint(0, date_range)) for _ in range(N_RESPONDENTS)]

    records = []
    for i in range(N_RESPONDENTS):
        row = {
            "respondent_id": f"R{str(i + 1).zfill(4)}",
            "date": dates[i].strftime("%Y-%m-%d"),
            "region": np.random.choice(REGIONS),
            "age_group": np.random.choice(AGE_GROUPS),
            "gender": np.random.choice(GENDERS),
        }
        for q_key, q_meta in QUESTIONS.items():
            row[q_key] = np.random.choice(q_meta["options"], p=q_meta["weights"])
        records.append(row)

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
    return df


def save_data(df: pd.DataFrame, path: str = "data/poll_data_raw.csv") -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"✓ Saved {len(df)} records → {path}")


if __name__ == "__main__":
    df = generate_poll_data()
    save_data(df, "data/poll_data_raw.csv")
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"Date range: {df['date'].min()} → {df['date'].max()}")
