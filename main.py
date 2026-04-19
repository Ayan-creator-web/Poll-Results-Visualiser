"""
Poll Results Visualizer — main.py
===================================
Single entrypoint. Run this file to execute the full pipeline:

  python main.py

Pipeline steps
--------------
  1. Generate synthetic poll data  (250 respondents)
  2. Clean & validate data
  3. Run analysis
  4. Generate all charts
  5. Generate HTML report + CSV summary

Outputs
-------
  data/poll_data_raw.csv        — raw generated data
  data/poll_data_clean.csv      — cleaned data
  outputs/*.png                 — all charts
  outputs/summary_table.csv     — analysis summary
  outputs/report.html           — full HTML report

To run the Streamlit dashboard instead, use:
  streamlit run streamlit_app/app.py
"""

import sys
import os

# Ensure project root is on the path so `src.*` imports resolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd

from src.generate_data import generate_poll_data, save_data
from src.clean_data    import load_raw_data, generate_quality_report, print_quality_report, clean_data, save_clean_data
from src.analysis      import winner_summary, generate_text_insights
from src.visualize     import generate_all_charts
from src.insights      import export_summary_csv, export_html_report


def main() -> None:
    print("\n" + "═" * 52)
    print("  POLL RESULTS VISUALIZER — Full Pipeline")
    print("═" * 52)

    # ── Step 1: Generate data ─────────────────────────────
    print("\n[1/5] Generating synthetic poll data …")
    df_raw = generate_poll_data()
    save_data(df_raw, "data/poll_data_raw.csv")

    # ── Step 2: Clean data ────────────────────────────────
    print("\n[2/5] Cleaning data …")
    df_raw  = load_raw_data("data/poll_data_raw.csv")
    report  = generate_quality_report(df_raw)
    print_quality_report(report)
    df      = clean_data(df_raw)
    save_clean_data(df, "data/poll_data_clean.csv")

    # ── Step 3: Analysis snapshot ─────────────────────────
    print("\n[3/5] Running analysis …")
    ws = winner_summary(df)
    print("\n── Winner Summary ──────────────────────────────")
    print(ws.to_string(index=False))

    print("\n── Text Insights ───────────────────────────────")
    for ins in generate_text_insights(df):
        print(" •", ins)

    # ── Step 4: Visualizations ────────────────────────────
    print("\n[4/5] Generating charts …")
    generate_all_charts(df)

    # ── Step 5: Export reports ────────────────────────────
    print("\n[5/5] Exporting reports …")
    export_summary_csv(df)
    export_html_report(df)

    print("\n" + "═" * 52)
    print("  ✓  Pipeline complete!")
    print("  → Charts        : outputs/*.png")
    print("  → Summary CSV   : outputs/summary_table.csv")
    print("  → HTML Report   : outputs/report.html")
    print("  → Streamlit App : streamlit run streamlit_app/app.py")
    print("═" * 52 + "\n")


if __name__ == "__main__":
    main()
