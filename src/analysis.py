"""
Poll Results Visualizer - Analysis Module
==========================================
Provides:
  - Overall vote / percentage distribution per question
  - Region-wise breakdown
  - Age-group breakdown
  - Gender breakdown
  - Monthly trend analysis
  - Cross-tabulation (question × demographic)
  - Winner / runner-up identification
  - Auto-generated insight text
"""

import pandas as pd
import numpy as np

QUESTIONS = {
    "overall_satisfaction": "Overall Satisfaction",
    "product_preference":   "Product Preference",
    "would_recommend":      "Would Recommend",
    "service_quality":      "Service Quality",
    "price_fairness":       "Price Fairness",
}


# ─── helpers ─────────────────────────────────────────────────────────────────

def _pct_table(series: pd.Series) -> pd.DataFrame:
    counts = series.value_counts()
    pct    = (counts / counts.sum() * 100).round(1)
    return pd.DataFrame({"count": counts, "percentage": pct}).reset_index().rename(columns={"index": "option"})


def _margin(df: pd.DataFrame) -> str:
    top2 = df.nlargest(2, "count")
    if len(top2) < 2:
        return "N/A"
    gap = top2.iloc[0]["percentage"] - top2.iloc[1]["percentage"]
    return f"{gap:.1f}%"


# ─── question-level ───────────────────────────────────────────────────────────

def vote_distribution(df: pd.DataFrame, question_key: str) -> pd.DataFrame:
    """Returns count + percentage for every option of the given question."""
    label = QUESTIONS.get(question_key, question_key)
    result = _pct_table(df[question_key])
    result.columns = [label, "count", "percentage"]
    return result


def all_question_summary(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Returns vote distributions for ALL questions."""
    return {k: vote_distribution(df, k) for k in QUESTIONS}


def winner_summary(df: pd.DataFrame) -> pd.DataFrame:
    """For each question: leader, %, runner-up, %, margin."""
    rows = []
    for key, label in QUESTIONS.items():
        dist = _pct_table(df[key])
        dist.columns = ["option", "count", "percentage"]
        top  = dist.nlargest(1, "percentage").iloc[0]
        sec  = dist.nlargest(2, "percentage").iloc[-1] if len(dist) > 1 else None
        rows.append({
            "Question":    label,
            "Leader":      top["option"],
            "Lead %":      f"{top['percentage']}%",
            "Runner-Up":   sec["option"]  if sec is not None else "—",
            "Runner-Up %": f"{sec['percentage']}%" if sec is not None else "—",
            "Margin":      _margin(dist),
        })
    return pd.DataFrame(rows)


# ─── demographic breakdowns ───────────────────────────────────────────────────

def _breakdown(df: pd.DataFrame, question_key: str, by: str) -> pd.DataFrame:
    ct = pd.crosstab(df[by], df[question_key], normalize="index") * 100
    ct = ct.round(1)
    ct["n"] = df.groupby(by).size()
    return ct.reset_index()


def region_breakdown(df: pd.DataFrame, question_key: str) -> pd.DataFrame:
    return _breakdown(df, question_key, "region")


def age_breakdown(df: pd.DataFrame, question_key: str) -> pd.DataFrame:
    return _breakdown(df, question_key, "age_group")


def gender_breakdown(df: pd.DataFrame, question_key: str) -> pd.DataFrame:
    return _breakdown(df, question_key, "gender")


# ─── trend analysis ───────────────────────────────────────────────────────────

def monthly_trend(df: pd.DataFrame, question_key: str) -> pd.DataFrame:
    temp = df.copy()
    temp["month"] = pd.to_datetime(temp["date"]).dt.to_period("M")
    ct = pd.crosstab(temp["month"], temp[question_key], normalize="index") * 100
    ct = ct.round(1)
    ct["n"] = temp.groupby("month").size()
    return ct.reset_index()


# ─── insight generation ───────────────────────────────────────────────────────

def generate_text_insights(df: pd.DataFrame) -> list[str]:
    """Returns a list of human-readable insight strings."""
    insights = []
    for key, label in QUESTIONS.items():
        dist = _pct_table(df[key])
        dist.columns = ["option", "count", "percentage"]
        top = dist.nlargest(1, "percentage").iloc[0]
        sec = dist.nlargest(2, "percentage").iloc[-1] if len(dist) > 1 else None
        margin = _margin(dist)

        insight = (
            f"[{label}] '{top['option']}' leads with {top['percentage']}% of votes "
            f"({top['count']} respondents)."
        )
        if sec is not None:
            insight += f" Runner-up: '{sec['option']}' at {sec['percentage']}% — margin of {margin}."

        # demographic signal
        for demo_col, demo_label in [("region","region"),("age_group","age group")]:
            grp = df.groupby(demo_col)[key].apply(
                lambda s: s.value_counts(normalize=True).iloc[0] * 100
            ).idxmax()
            insight += f" Strongest support from {demo_label}: {grp}."
        insights.append(insight)

    return insights


# ─── entrypoint ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df = pd.read_csv("data/poll_data_clean.csv")

    print("\n── WINNER SUMMARY ──────────────────────")
    print(winner_summary(df).to_string(index=False))

    print("\n── SATISFACTION DISTRIBUTION ───────────")
    print(vote_distribution(df, "overall_satisfaction").to_string(index=False))

    print("\n── REGION BREAKDOWN (SATISFACTION) ─────")
    print(region_breakdown(df, "overall_satisfaction").to_string(index=False))

    print("\n── MONTHLY TREND (SATISFACTION) ────────")
    print(monthly_trend(df, "overall_satisfaction").to_string(index=False))

    print("\n── TEXT INSIGHTS ───────────────────────")
    for ins in generate_text_insights(df):
        print(" •", ins)
