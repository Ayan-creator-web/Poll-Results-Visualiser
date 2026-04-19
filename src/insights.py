"""
Poll Results Visualizer - Insights Module
==========================================
Produces:
  - Auto-generated text insights per question
  - HTML summary report  (outputs/report.html)
  - CSV export of all distributions (outputs/summary_table.csv)
"""

import pandas as pd
import os
from datetime import datetime
from src.analysis import (
    vote_distribution,
    winner_summary,
    region_breakdown,
    monthly_trend,
    generate_text_insights,
    QUESTIONS,
)

os.makedirs("outputs", exist_ok=True)


# ─── CSV export ──────────────────────────────────────────────────────────────

def export_summary_csv(df: pd.DataFrame) -> None:
    all_rows = []
    for key in QUESTIONS:
        dist = vote_distribution(df, key)
        dist.columns = ["Option", "Count", "Percentage"]
        dist.insert(0, "Question", QUESTIONS[key])
        all_rows.append(dist)
    combined = pd.concat(all_rows, ignore_index=True)
    path = "outputs/summary_table.csv"
    combined.to_csv(path, index=False)
    print(f"✓ Summary CSV → {path}")


# ─── HTML report ─────────────────────────────────────────────────────────────

def _table_html(df: pd.DataFrame, classes: str = "") -> str:
    return df.to_html(index=False, border=0, classes=f"table {classes}")


def export_html_report(df: pd.DataFrame) -> None:
    ws = winner_summary(df)
    insights = generate_text_insights(df)
    now = datetime.now().strftime("%d %B %Y, %H:%M")

    dists_html = ""
    for key in QUESTIONS:
        dist = vote_distribution(df, key)
        dist.columns = ["Option", "Count", "Percentage (%)"]
        dists_html += f"""
        <h3>{QUESTIONS[key]}</h3>
        {_table_html(dist)}
        """

    insights_html = "".join(f"<li>{i}</li>" for i in insights)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Poll Results Report</title>
<style>
  body{{font-family:Segoe UI,Arial,sans-serif;max-width:900px;margin:40px auto;color:#1e293b;padding:0 20px}}
  h1{{color:#1d4ed8;border-bottom:3px solid #1d4ed8;padding-bottom:8px}}
  h2{{color:#1d4ed8;margin-top:36px}}
  h3{{color:#475569;margin-top:24px}}
  .table{{border-collapse:collapse;width:100%;margin:12px 0}}
  .table th{{background:#1d4ed8;color:#fff;padding:9px 14px;text-align:left;font-weight:500}}
  .table td{{padding:8px 14px;border-bottom:1px solid #e2e8f0}}
  .table tr:nth-child(even) td{{background:#f8fafc}}
  .insight-list li{{margin:8px 0;line-height:1.6;background:#f0f9ff;padding:10px 14px;border-left:4px solid #1d4ed8;border-radius:4px}}
  .meta{{color:#64748b;font-size:13px;margin-bottom:24px}}
  .badge{{display:inline-block;background:#dbeafe;color:#1d4ed8;padding:2px 10px;border-radius:20px;font-size:12px;font-weight:600}}
</style>
</head>
<body>
<h1>Poll Results Visualizer — Summary Report</h1>
<p class="meta">Generated: {now} &nbsp;|&nbsp; Total responses: <strong>{len(df)}</strong></p>

<h2>Winner Summary</h2>
{_table_html(ws)}

<h2>Auto-Generated Insights</h2>
<ul class="insight-list">{insights_html}</ul>

<h2>Question-wise Distributions</h2>
{dists_html}

<hr style="margin-top:48px;border:0;border-top:1px solid #e2e8f0">
<p style="font-size:12px;color:#94a3b8;text-align:center">Poll Results Visualizer — built for Data Analyst placement projects</p>
</body>
</html>"""

    path = "outputs/report.html"
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✓ HTML report → {path}")


# ─── entrypoint ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df = pd.read_csv("data/poll_data_clean.csv")
    export_summary_csv(df)
    export_html_report(df)
    print("\nInsights:")
    for ins in generate_text_insights(df):
        print(" •", ins)
