# 📊 Poll Results Visualizer

> A production-grade, end-to-end survey analytics platform built with Python, Pandas, Matplotlib, Plotly, and Streamlit.  
> Designed for **Data Analyst / Business Analyst / Research Analyst** placement portfolios.

---

## 🚀 Demo

```
python main.py                        # Full pipeline (data → charts → HTML report)
streamlit run streamlit_app/app.py    # Interactive dashboard
```

---

## 🗂 Project Structure

```
Poll-Results-Visualizer/
│
├── data/
│   ├── poll_data_raw.csv          ← auto-generated raw data (250 respondents)
│   └── poll_data_clean.csv        ← cleaned & validated data
│
├── notebooks/
│   └── EDA.ipynb                  ← full exploratory data analysis notebook
│
├── src/
│   ├── __init__.py
│   ├── generate_data.py           ← synthetic dataset generator
│   ├── clean_data.py              ← cleaning, validation, quality report
│   ├── analysis.py                ← distributions, breakdowns, trends, insights
│   ├── visualize.py               ← all matplotlib/seaborn charts → PNG
│   └── insights.py                ← HTML report + CSV summary export
│
├── streamlit_app/
│   └── app.py                     ← full interactive Streamlit dashboard
│
├── outputs/                       ← auto-generated charts & reports (git-ignored)
├── images/                        ← screenshots for README / GitHub
│
├── main.py                        ← single entry-point (runs full pipeline)
├── requirements.txt
└── README.md
```

---

## ✨ Features

| Feature | Description |
|---|---|
| Synthetic Data Generator | 250 respondents, 5 questions, region/age/gender dimensions |
| Automatic Data Cleaning | Missing values, duplicates, invalid labels, date validation |
| Data Quality Report | Row count, null count, duplicate count, invalid entry detection |
| Question-wise Analysis | Vote counts + percentage distributions for all 5 questions |
| Winner Identification | Leader, runner-up, margin for every question |
| Region / Age / Gender Breakdowns | Stacked bar charts per demographic |
| Monthly Trend Analysis | Opinion shift over time (Jan–Mar 2025) |
| Auto-Generated Insights | Human-readable strategic insight strings |
| Matplotlib Charts (static) | Bar, pie/donut, stacked bar, trend line, all-question summary |
| Streamlit Dashboard (interactive) | Filters, Plotly charts, KPI cards, CSV download |
| HTML Report | Full styled report with all tables and insights |
| CSV Export | Summary table and filtered respondent data |
| Jupyter EDA Notebook | Full walkthrough with heatmaps and trend analysis |

---

## 🏃 How to Run

### 1 — Clone & Setup

```bash
git clone https://github.com/YOUR_USERNAME/Poll-Results-Visualizer.git
cd Poll-Results-Visualizer

python -m venv venv
# Windows
venv\Scripts\activate
# Mac / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2 — Run Full Pipeline

```bash
python main.py
```

**Expected outputs:**
```
data/poll_data_raw.csv
data/poll_data_clean.csv
outputs/bar_*.png          (5 charts)
outputs/pie_*.png          (5 charts)
outputs/stacked_region_*.png  (5 charts)
outputs/stacked_age_*.png     (5 charts)
outputs/trend_*.png        (5 charts)
outputs/all_questions_summary.png
outputs/summary_table.csv
outputs/report.html
```

### 3 — Launch Streamlit Dashboard

```bash
streamlit run streamlit_app/app.py
```

Opens at `http://localhost:8501`

### 4 — Run Jupyter Notebook

```bash
jupyter lab notebooks/EDA.ipynb
```

---

## 📊 Survey Questions Covered

| Column Key | Question |
|---|---|
| `overall_satisfaction` | Overall Satisfaction |
| `product_preference` | Product Preference |
| `would_recommend` | Would Recommend |
| `service_quality` | Service Quality |
| `price_fairness` | Price Fairness |

---

## 🧰 Tech Stack

| Layer | Tool |
|---|---|
| Data Generation | Python, NumPy |
| Data Processing | Pandas |
| Static Visualization | Matplotlib, Seaborn |
| Interactive Charts | Plotly |
| Dashboard | Streamlit |
| EDA | JupyterLab |
| Export | HTML, CSV |

---

## 💡 Sample Insight Output

```
[Overall Satisfaction] 'Satisfied' leads with 36.4% of votes (91 respondents).
Runner-up: 'Very Satisfied' at 25.6% — margin of 10.8%.
Strongest support from region: West. Strongest support from age group: 35-44.

[Product Preference] 'Product A' leads with 39.2% of votes (98 respondents).
Runner-up: 'Product B' at 27.6% — margin of 11.6%.
```

---

## 🗓 Build Timeline (5 Days)

| Day | Task | Output |
|---|---|---|
| 1 | Setup, venv, folder structure | Working environment |
| 2 | `generate_data.py` + `clean_data.py` | `data/` CSVs |
| 3 | `analysis.py` + `visualize.py` | `outputs/*.png` |
| 4 | `streamlit_app/app.py` + `insights.py` | Dashboard live |
| 5 | Notebook + README + GitHub push | Full proof on GitHub |

---

## 🔮 Future Improvements

- [ ] Live Google Forms API integration
- [ ] Sentiment analysis on open-ended responses
- [ ] Word cloud for comment fields
- [ ] PDF report download button in Streamlit
- [ ] Power BI / Tableau connector
- [ ] Real-time WebSocket result updates
- [ ] Role-based access (HR vs Manager view)

---

## 🎤 Interview Questions Answered By This Project

1. How did you handle missing data? → `src/clean_data.py` — dropna + validation
2. How did you compute percentage distributions? → `analysis.py:vote_distribution()`
3. What is a cross-tabulation? → `pd.crosstab()` in `_breakdown()`
4. How did you identify the leading option? → `winner_summary()` using `nlargest()`
5. How did you build an interactive dashboard? → Streamlit with Plotly charts
6. What are stacked bar charts used for? → Comparing demographic sub-groups
7. How do you export results programmatically? → `df.to_csv()` + HTML template
8. What is EDA and how did you approach it? → `notebooks/EDA.ipynb`
9. How did you simulate realistic data? → `np.random.choice()` with custom weights
10. What business value does this project provide? → Converts raw feedback → decisions

---

## 📄 License

MIT — free to use for portfolio, internships, and placements.

---

*Built with ❤ for Data Analyst placement portfolios.*
