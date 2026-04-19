"""
Poll Results Visualizer - Visualization Module
================================================
Generates & saves:
  - Bar chart  (vote distribution)
  - Pie / donut chart  (share breakdown)
  - Stacked bar chart  (region / age / gender)
  - Line chart  (monthly trend)
  - Multi-question bar  (all questions at once)
All charts are saved as high-res PNG in outputs/
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from src.analysis import (
    vote_distribution,
    region_breakdown,
    age_breakdown,
    gender_breakdown,
    monthly_trend,
    QUESTIONS,
)

os.makedirs("outputs", exist_ok=True)

# ─── colour palette ──────────────────────────────────────────────────────────
PALETTE = ["#1d4ed8", "#dc2626", "#059669", "#d97706", "#7c3aed", "#db2777"]
LIGHT_BLUE = "#dbeafe"
FONT_COLOR = "#1e293b"

plt.rcParams.update({
    "font.family":     "DejaVu Sans",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.titlesize":     13,
    "axes.titleweight":   "bold",
    "axes.titlepad":      12,
    "axes.labelsize":     11,
    "axes.labelcolor":    FONT_COLOR,
    "xtick.color":        "#64748b",
    "ytick.color":        "#64748b",
    "figure.facecolor":   "white",
    "axes.facecolor":     "white",
    "grid.color":         "#f1f5f9",
    "grid.linewidth":     0.8,
})


def _save(name: str) -> None:
    path = f"outputs/{name}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✓ Saved → {path}")


# ─── 1: Bar chart ─────────────────────────────────────────────────────────────

def plot_bar(df: pd.DataFrame, question_key: str) -> None:
    label = QUESTIONS[question_key]
    dist  = vote_distribution(df, question_key)
    dist.columns = ["option", "count", "percentage"]
    dist = dist.sort_values("percentage", ascending=False)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(dist["option"], dist["percentage"],
                  color=PALETTE[:len(dist)], width=0.55, zorder=3)

    for bar, pct, cnt in zip(bars, dist["percentage"], dist["count"]):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                f"{pct}%\n({cnt})",
                ha="center", va="bottom", fontsize=9, color=FONT_COLOR)

    ax.set_title(f"{label} — Vote Distribution")
    ax.set_ylabel("Percentage (%)")
    ax.yaxis.grid(True, zorder=0)
    ax.set_ylim(0, dist["percentage"].max() * 1.25)
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    _save(f"bar_{question_key}")


# ─── 2: Pie / donut chart ────────────────────────────────────────────────────

def plot_pie(df: pd.DataFrame, question_key: str) -> None:
    label = QUESTIONS[question_key]
    dist  = vote_distribution(df, question_key)
    dist.columns = ["option", "count", "percentage"]

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        dist["percentage"],
        labels=dist["option"],
        autopct="%1.1f%%",
        colors=PALETTE[:len(dist)],
        startangle=140,
        wedgeprops={"width": 0.55, "edgecolor": "white", "linewidth": 2},
        pctdistance=0.75,
    )
    for t in autotexts:
        t.set_fontsize(9)
        t.set_color("white")
    ax.set_title(f"{label} — Share Breakdown", pad=20)
    plt.tight_layout()
    _save(f"pie_{question_key}")


# ─── 3: Stacked bar (demographics) ──────────────────────────────────────────

def _stacked_bar(df_pivot: pd.DataFrame, title: str, x_label: str, fname: str) -> None:
    idx_col = df_pivot.columns[0]
    n_col   = "n" if "n" in df_pivot.columns else None
    opt_cols = [c for c in df_pivot.columns if c not in [idx_col, "n"]]
    data    = df_pivot.set_index(idx_col)[opt_cols]

    fig, ax = plt.subplots(figsize=(10, 5))
    bottom  = pd.Series([0.0] * len(data), index=data.index)
    for i, col in enumerate(opt_cols):
        vals = data[col]
        ax.bar(data.index, vals, bottom=bottom,
               color=PALETTE[i % len(PALETTE)], label=col, zorder=3)
        for xi, (v, b) in enumerate(zip(vals, bottom)):
            if v >= 8:
                ax.text(xi, b + v / 2, f"{v:.0f}%",
                        ha="center", va="center", fontsize=8, color="white", fontweight="bold")
        bottom += vals

    ax.set_title(title)
    ax.set_ylabel("Percentage (%)")
    ax.set_xlabel(x_label)
    ax.set_ylim(0, 110)
    ax.legend(loc="upper right", fontsize=8, frameon=False)
    ax.yaxis.grid(True, zorder=0)
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    _save(fname)


def plot_region_stacked(df: pd.DataFrame, question_key: str) -> None:
    label = QUESTIONS[question_key]
    pivot = region_breakdown(df, question_key)
    _stacked_bar(pivot, f"{label} by Region", "Region", f"stacked_region_{question_key}")


def plot_age_stacked(df: pd.DataFrame, question_key: str) -> None:
    label = QUESTIONS[question_key]
    pivot = age_breakdown(df, question_key)
    _stacked_bar(pivot, f"{label} by Age Group", "Age Group", f"stacked_age_{question_key}")


def plot_gender_stacked(df: pd.DataFrame, question_key: str) -> None:
    label = QUESTIONS[question_key]
    pivot = gender_breakdown(df, question_key)
    _stacked_bar(pivot, f"{label} by Gender", "Gender", f"stacked_gender_{question_key}")


# ─── 4: Trend line chart ─────────────────────────────────────────────────────

def plot_trend(df: pd.DataFrame, question_key: str) -> None:
    label  = QUESTIONS[question_key]
    trend  = monthly_trend(df, question_key)
    opt_cols = [c for c in trend.columns if c not in ["month", "n"]]

    fig, ax = plt.subplots(figsize=(10, 5))
    for i, opt in enumerate(opt_cols):
        ax.plot(trend["month"].astype(str), trend[opt],
                marker="o", linewidth=2, color=PALETTE[i % len(PALETTE)],
                label=opt, markersize=7)
        for xi, v in enumerate(trend[opt]):
            ax.annotate(f"{v:.0f}%",
                        (trend["month"].astype(str).iloc[xi], v),
                        textcoords="offset points", xytext=(0, 8),
                        ha="center", fontsize=8, color=PALETTE[i % len(PALETTE)])

    ax.set_title(f"{label} — Monthly Trend")
    ax.set_ylabel("Percentage (%)")
    ax.set_xlabel("Month")
    ax.yaxis.grid(True, zorder=0)
    ax.legend(fontsize=8, frameon=False)
    plt.tight_layout()
    _save(f"trend_{question_key}")


# ─── 5: All-questions summary bar ────────────────────────────────────────────

def plot_all_questions_summary(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    axes = axes.flatten()
    for idx, (key, label) in enumerate(QUESTIONS.items()):
        dist = vote_distribution(df, key)
        dist.columns = ["option", "count", "percentage"]
        dist = dist.sort_values("percentage", ascending=False)
        ax = axes[idx]
        ax.barh(dist["option"], dist["percentage"],
                color=PALETTE[:len(dist)], height=0.55)
        for j, (pct, cnt) in enumerate(zip(dist["percentage"], dist["count"])):
            ax.text(pct + 0.3, j, f"{pct}%", va="center", fontsize=8, color=FONT_COLOR)
        ax.set_title(label, fontsize=10, fontweight="bold")
        ax.set_xlim(0, dist["percentage"].max() * 1.3)
        ax.xaxis.grid(True, zorder=0)
        ax.invert_yaxis()
    axes[-1].set_visible(False)
    fig.suptitle("All Questions — Top Choice Comparison", fontsize=14, fontweight="bold", y=1.01)
    plt.tight_layout()
    _save("all_questions_summary")


# ─── entrypoint ──────────────────────────────────────────────────────────────

def generate_all_charts(df: pd.DataFrame) -> None:
    print("\n── Generating all charts ───────────────")
    for key in QUESTIONS:
        plot_bar(df, key)
        plot_pie(df, key)
        plot_region_stacked(df, key)
        plot_age_stacked(df, key)
        plot_trend(df, key)
    plot_all_questions_summary(df)
    print("\n✓ All charts saved to outputs/")


if __name__ == "__main__":
    df = pd.read_csv("data/poll_data_clean.csv")
    generate_all_charts(df)
