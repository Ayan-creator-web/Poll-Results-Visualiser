"""
Poll Results Visualizer — Premium Streamlit Dashboard v2
=========================================================
Run:  streamlit run streamlit_app/app.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from src.generate_data import generate_poll_data
from src.clean_data    import clean_data, generate_quality_report
from src.analysis      import (
    vote_distribution, winner_summary,
    region_breakdown, age_breakdown, gender_breakdown,
    monthly_trend, generate_text_insights, QUESTIONS,
)

# ─── page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Poll Results Visualizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── premium CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

:root {
    --brand:        #4f46e5;
    --brand-light:  #818cf8;
    --accent:       #06b6d4;
    --success:      #10b981;
    --warning:      #f59e0b;
    --danger:       #ef4444;
    --bg-page:      #0f0f1a;
    --bg-card:      #1a1a2e;
    --bg-card2:     #16213e;
    --border:       rgba(79,70,229,0.25);
    --text-primary: #f1f5f9;
    --text-muted:   #94a3b8;
    --gradient:     linear-gradient(135deg, #4f46e5 0%, #06b6d4 100%);
}

.stApp {
    background: var(--bg-page) !important;
    font-family: 'Inter', sans-serif !important;
}
.main .block-container {
    padding: 1.5rem 2.5rem 3rem !important;
    max-width: 1400px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #0f0f1a 100%) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }
[data-testid="stSidebar"] label {
    color: var(--text-muted) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.8px !important;
}

.stSelectbox > div > div {
    background: #0f0f1a !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: 14px !important;
    padding: 6px !important;
    gap: 4px !important;
    border: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 10px !important;
    color: var(--text-muted) !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    padding: 8px 18px !important;
}
.stTabs [aria-selected="true"] {
    background: var(--gradient) !important;
    color: white !important;
}
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.5rem !important; }

[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 18px 20px !important;
}
[data-testid="metric-container"] label {
    color: var(--text-muted) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 26px !important;
    font-weight: 800 !important;
}

[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid var(--border) !important;
}

.stDownloadButton > button, .stButton > button {
    background: var(--gradient) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 10px 24px !important;
}

hr { border-color: var(--border) !important; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-page); }
::-webkit-scrollbar-thumb { background: var(--brand); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#94a3b8", size=12),
    xaxis=dict(gridcolor="rgba(79,70,229,0.1)", zerolinecolor="rgba(79,70,229,0.15)", color="#64748b"),
    yaxis=dict(gridcolor="rgba(79,70,229,0.1)", zerolinecolor="rgba(79,70,229,0.15)", color="#64748b"),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8", size=11)),
    title_font=dict(family="Syne, sans-serif", color="#f1f5f9", size=15),
)
PALETTE = ["#4f46e5","#06b6d4","#10b981","#f59e0b","#ef4444","#8b5cf6","#ec4899","#14b8a6"]


@st.cache_data
def get_synthetic_data():
    return clean_data(generate_poll_data())


def apply_filters(df, region, age, gender, date_range):
    mask = pd.Series([True] * len(df), index=df.index)
    if region  != "All": mask &= df["region"]    == region
    if age     != "All": mask &= df["age_group"] == age
    if gender  != "All": mask &= df["gender"]    == gender
    df["date"] = pd.to_datetime(df["date"])
    mask &= (df["date"] >= pd.Timestamp(date_range[0])) & (df["date"] <= pd.Timestamp(date_range[1]))
    return df[mask].copy()


def apply_layout(fig, title="", height=350):
    fig.update_layout(**PLOTLY_LAYOUT, title=title, height=height)
    return fig


def kpi_card(icon, label, value, sub, color):
    return f"""
    <div style="background:linear-gradient(135deg,#1a1a2e,#16213e);
         border:1px solid rgba(79,70,229,.3);border-radius:16px;
         padding:20px 22px;position:relative;overflow:hidden">
      <div style="position:absolute;top:-18px;right:-18px;width:80px;height:80px;
           border-radius:50%;background:{color};opacity:.12"></div>
      <div style="font-size:22px;margin-bottom:6px">{icon}</div>
      <div style="font-size:10px;color:#64748b;text-transform:uppercase;
           letter-spacing:1px;font-weight:600;margin-bottom:4px">{label}</div>
      <div style="font-size:24px;font-weight:800;color:#f1f5f9;
           font-family:Syne,sans-serif;line-height:1.1;margin-bottom:4px">{value}</div>
      <div style="font-size:12px;color:{color};font-weight:500">{sub}</div>
    </div>"""


def section_header(title, sub=""):
    sub_html = f"<p style='margin:0 0 0 14px;font-size:12px;color:#64748b'>{sub}</p>" if sub else ""
    return f"""
    <div style="margin:0 0 16px">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:3px">
        <div style="width:4px;height:22px;background:linear-gradient(180deg,#4f46e5,#06b6d4);
             border-radius:2px"></div>
        <h3 style="margin:0;font-family:Syne,sans-serif;font-size:16px;
             font-weight:700;color:#f1f5f9">{title}</h3>
      </div>
      {sub_html}
    </div>"""


def insight_card(text, idx):
    colors = ["#4f46e5","#06b6d4","#10b981","#f59e0b","#8b5cf6"]
    c = colors[idx % len(colors)]
    return f"""
    <div style="background:linear-gradient(135deg,#1a1a2e,#16213e);
         border:1px solid {c}40;border-left:3px solid {c};
         border-radius:14px;padding:16px 18px;margin:10px 0">
      <div style="display:flex;align-items:flex-start;gap:10px">
        <div style="background:{c}20;border-radius:8px;padding:6px;
             flex-shrink:0;font-size:13px">📌</div>
        <p style="margin:0;font-size:13px;color:#cbd5e1;line-height:1.7">{text}</p>
      </div>
    </div>"""


# ─── sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:8px 0 20px">
      <div style="background:linear-gradient(135deg,#4f46e5,#06b6d4);
           border-radius:14px;padding:18px;text-align:center">
        <div style="font-size:30px;margin-bottom:6px">📊</div>
        <div style="font-family:Syne,sans-serif;font-size:16px;font-weight:800;
             color:white;line-height:1.2">Poll Results<br>Visualizer</div>
        <div style="font-size:11px;color:rgba(255,255,255,.7);margin-top:4px">
             Analytics Platform</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**DATA SOURCE**")
    data_source = st.radio("", ["Synthetic Data","Upload CSV"], label_visibility="collapsed")
    if data_source == "Upload CSV":
        uploaded = st.file_uploader("Upload poll CSV", type=["csv"])
        df_full = clean_data(pd.read_csv(uploaded)) if uploaded else get_synthetic_data()
        if uploaded:
            st.success(f"✅ Loaded {len(df_full)} rows")
    else:
        df_full = get_synthetic_data()

    st.markdown("---")
    st.markdown("**FILTERS**")
    region = st.selectbox("🌍 Region",    ["All"] + sorted(df_full["region"].unique().tolist()))
    age    = st.selectbox("🎂 Age Group", ["All"] + sorted(df_full["age_group"].unique().tolist()))
    gender = st.selectbox("👤 Gender",    ["All"] + sorted(df_full["gender"].unique().tolist()))

    df_full["date"] = pd.to_datetime(df_full["date"])
    min_d, max_d = df_full["date"].min().date(), df_full["date"].max().date()
    date_range   = st.date_input("📅 Date Range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    d0, d1 = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (min_d, max_d)

    st.markdown("---")
    st.markdown("**ACTIVE QUESTION**")
    q_label = st.selectbox("", list(QUESTIONS.values()), label_visibility="collapsed")
    q_key   = [k for k,v in QUESTIONS.items() if v == q_label][0]

    st.markdown("---")
    df_export = apply_filters(df_full, region, age, gender, (d0, d1))
    st.download_button(
        "⬇ Download Filtered Data",
        df_export.to_csv(index=False).encode(),
        file_name=f"poll_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
        use_container_width=True,
    )
    n_filt = len(df_export)
    st.markdown(f"""
    <div style="margin-top:16px;padding:12px;background:rgba(79,70,229,.1);
         border-radius:10px;border:1px solid rgba(79,70,229,.2);text-align:center">
      <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:1px">
           Active Responses</div>
      <div style="font-size:22px;font-weight:800;color:#4f46e5;font-family:Syne,sans-serif">
           {n_filt}</div>
      <div style="font-size:11px;color:#64748b">of {len(df_full)} total</div>
    </div>""", unsafe_allow_html=True)


df = apply_filters(df_full, region, age, gender, (d0, d1))

# ─── hero header ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="background:linear-gradient(135deg,#1a1a2e 0%,#16213e 50%,#1a1a2e 100%);
     border:1px solid rgba(79,70,229,.3);border-radius:20px;padding:26px 32px;
     margin-bottom:22px;position:relative;overflow:hidden">
  <div style="position:absolute;top:-40px;right:-40px;width:200px;height:200px;
       background:radial-gradient(circle,rgba(79,70,229,.15) 0%,transparent 70%);border-radius:50%"></div>
  <div style="position:absolute;bottom:-60px;left:30%;width:250px;height:250px;
       background:radial-gradient(circle,rgba(6,182,212,.08) 0%,transparent 70%);border-radius:50%"></div>
  <div style="position:relative;display:flex;align-items:center;gap:14px">
    <div style="background:linear-gradient(135deg,#4f46e5,#06b6d4);border-radius:14px;
         padding:10px 14px;font-size:22px">📊</div>
    <div>
      <h1 style="margin:0;font-family:Syne,sans-serif;font-size:24px;font-weight:800;
           background:linear-gradient(90deg,#f1f5f9,#818cf8);
           -webkit-background-clip:text;-webkit-text-fill-color:transparent">
        Poll Results Visualizer</h1>
      <p style="margin:0;font-size:13px;color:#64748b">
        Analytics Platform &nbsp;·&nbsp; {len(df)} of {len(df_full)} responses
        &nbsp;·&nbsp; {len(QUESTIONS)} questions
        &nbsp;·&nbsp; Active: <strong style="color:#818cf8">{q_label}</strong></p>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ─── KPIs ────────────────────────────────────────────────────────────────────
ws = winner_summary(df)
leader_row  = ws[ws["Question"] == q_label].iloc[0] if not ws.empty else None
dist_kpi    = vote_distribution(df, q_key)
dist_kpi.columns = ["Option","Count","Percentage"]
positive    = int(dist_kpi.nlargest(2,"Percentage")["Percentage"].sum())
top_region  = df["region"].value_counts().index[0] if len(df) else "—"

kpis = [
    ("📋","Total Responses",  str(len(df)),                                         f"from {len(df_full)} total",  "#4f46e5"),
    ("🏆","Leading Choice",   leader_row["Leader"] if leader_row is not None else "—",
                               leader_row["Lead %"] if leader_row is not None else "",  "#06b6d4"),
    ("📈","Positive Rate",    f"{positive}%",                                       "top-2 combined",              "#10b981"),
    ("🌍","Top Region",       top_region,                                           "highest participation",        "#f59e0b"),
    ("📐","Winning Margin",   leader_row["Margin"] if leader_row is not None else "—",
                               "vs runner-up",                                          "#8b5cf6"),
]
cols = st.columns(5)
for col, (icon, label, value, sub, color) in zip(cols, kpis):
    col.markdown(kpi_card(icon, label, value, sub, color), unsafe_allow_html=True)

st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈  Overview", "🗺  Demographics", "📅  Trends", "🏆  All Questions", "💡  Insights"
])

# ── TAB 1 ─────────────────────────────────────────────────────────────────────
with tab1:
    dist = vote_distribution(df, q_key)
    dist.columns = ["Option","Count","Percentage"]
    ds = dist.sort_values("Percentage", ascending=False).reset_index(drop=True)

    st.markdown(section_header(f"{q_label} — Full Breakdown",
        f"{len(df)} filtered responses"), unsafe_allow_html=True)

    ca, cb = st.columns([3,2], gap="medium")
    with ca:
        fig = go.Figure(go.Bar(
            x=ds["Option"], y=ds["Percentage"],
            marker=dict(
                color=ds["Percentage"],
                colorscale=[[0,"#1a1a2e"],[0.4,"#4f46e5"],[1,"#06b6d4"]],
                line=dict(color="rgba(79,70,229,.4)", width=1),
            ),
            text=ds.apply(lambda r: f"{r['Percentage']}%  ({r['Count']})", axis=1),
            textposition="outside", textfont=dict(color="#94a3b8", size=11),
        ))
        apply_layout(fig, f"{q_label} — Distribution", 320)
        fig.update_layout(yaxis_title="Vote Share (%)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with cb:
        fig2 = go.Figure(go.Pie(
            labels=dist["Option"], values=dist["Percentage"],
            hole=0.52,
            marker=dict(colors=PALETTE[:len(dist)], line=dict(color="#0f0f1a", width=2)),
            textinfo="percent", textfont=dict(color="white", size=11),
            hovertemplate="<b>%{label}</b><br>%{value}% · %{customdata} votes<extra></extra>",
            customdata=dist["Count"],
        ))
        apply_layout(fig2, "Share Breakdown", 320)
        fig2.update_layout(
            annotations=[dict(text=f"<b>{len(df)}</b><br>votes",
                              x=0.5, y=0.5, font_size=13, showarrow=False,
                              font_color="#94a3b8")],
            legend=dict(orientation="v", x=1, y=0.5),
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown(section_header("Ranked Summary"), unsafe_allow_html=True)
    st.markdown("""
    <style>
    .rt{width:100%;border-collapse:collapse;font-size:13px;font-family:Inter,sans-serif}
    .rt th{background:rgba(79,70,229,.2);color:#818cf8;padding:10px 14px;
        text-align:left;font-weight:600;font-size:11px;text-transform:uppercase;
        letter-spacing:.8px;border:none}
    .rt td{padding:10px 14px;border-bottom:1px solid rgba(79,70,229,.1);color:#cbd5e1}
    .rt tr:hover td{background:rgba(79,70,229,.06)}
    </style>""", unsafe_allow_html=True)
    st.markdown(ds.to_html(index=False, border=0, classes="rt"), unsafe_allow_html=True)


# ── TAB 2 ─────────────────────────────────────────────────────────────────────
with tab2:
    def styled_stacked(pivot_df, x_col, title, height=320):
        opts = [c for c in pivot_df.columns if c not in [x_col,"n"]]
        fig  = go.Figure()
        for i, opt in enumerate(opts):
            fig.add_trace(go.Bar(
                name=opt, x=pivot_df[x_col].astype(str), y=pivot_df[opt],
                marker=dict(color=PALETTE[i%len(PALETTE)], opacity=0.85,
                            line=dict(color="#0f0f1a", width=0.5)),
            ))
        fig.update_layout(barmode="stack")
        apply_layout(fig, title, height)
        fig.update_layout(yaxis_title="Percentage (%)", yaxis_range=[0,105])
        return fig

    s1, s2, s3 = st.tabs(["  🌍 By Region  ","  🎂 By Age Group  ","  👤 By Gender  "])

    with s1:
        st.markdown(section_header(f"{q_label} by Region"), unsafe_allow_html=True)
        p = region_breakdown(df, q_key)
        st.plotly_chart(styled_stacked(p, "region", ""), use_container_width=True)
        st.dataframe(p, use_container_width=True, hide_index=True)

    with s2:
        st.markdown(section_header(f"{q_label} by Age Group"), unsafe_allow_html=True)
        p = age_breakdown(df, q_key)
        st.plotly_chart(styled_stacked(p, "age_group", ""), use_container_width=True)
        st.dataframe(p, use_container_width=True, hide_index=True)

    with s3:
        st.markdown(section_header(f"{q_label} by Gender"), unsafe_allow_html=True)
        p = gender_breakdown(df, q_key)
        cg1, cg2 = st.columns([2,1], gap="medium")
        with cg1:
            st.plotly_chart(styled_stacked(p, "gender", "", 280), use_container_width=True)
        with cg2:
            opts = [c for c in p.columns if c not in ["gender","n"]]
            for row in p.itertuples():
                st.markdown(f"""
                <div style="background:rgba(79,70,229,.08);border:1px solid rgba(79,70,229,.2);
                     border-radius:12px;padding:12px 16px;margin-bottom:10px">
                  <div style="font-size:13px;font-weight:600;color:#f1f5f9;margin-bottom:6px">
                    {row.gender} <span style="color:#64748b;font-weight:400;font-size:11px">(n={row.n})</span>
                  </div>
                  {"".join(f'<div style="display:flex;justify-content:space-between;font-size:11px;margin:3px 0"><span style="color:#94a3b8">{o}</span><span style="color:{PALETTE[i]};font-weight:600">{getattr(row, o.replace(" ","_").replace("-","_"), 0):.1f}%</span></div>' for i,o in enumerate(opts))}
                </div>""", unsafe_allow_html=True)


# ── TAB 3 ─────────────────────────────────────────────────────────────────────
with tab3:
    trend = monthly_trend(df, q_key)
    opt_cols = [c for c in trend.columns if c not in ["month","n"]]

    st.markdown(section_header(f"{q_label} — Monthly Opinion Shift",
        "Track how sentiment evolves over time"), unsafe_allow_html=True)

    fig_line = go.Figure()
    for i, opt in enumerate(opt_cols):
        fig_line.add_trace(go.Scatter(
            x=trend["month"].astype(str), y=trend[opt],
            mode="lines+markers+text", name=opt,
            line=dict(color=PALETTE[i%len(PALETTE)], width=2.5,
                      dash="dot" if i > 2 else "solid"),
            marker=dict(size=9, line=dict(color="#0f0f1a", width=2)),
            fill="tozeroy" if i == 0 else "none",
         fillcolor=f"rgba({int(PALETTE[i][1:3],16)},{int(PALETTE[i][3:5],16)},{int(PALETTE[i][5:7],16)},0.08)",
            text=trend[opt].apply(lambda v: f"{v:.0f}%"),
            textposition="top center",
            textfont=dict(color=PALETTE[i%len(PALETTE)], size=10),
        ))
    apply_layout(fig_line, "", 350)
    fig_line.update_layout(yaxis_title="Percentage (%)", hovermode="x unified")
    st.plotly_chart(fig_line, use_container_width=True)

    cv1, cv2 = st.columns([1,2], gap="medium")
    with cv1:
        st.markdown(section_header("Monthly Volume"), unsafe_allow_html=True)
        fig_vol = go.Figure(go.Bar(
            x=trend["month"].astype(str), y=trend["n"],
            marker=dict(color=PALETTE[1], opacity=0.8,
                        line=dict(color="#0f0f1a", width=0.5)),
            text=trend["n"], textposition="outside",
            textfont=dict(color="#94a3b8"),
        ))
        apply_layout(fig_vol, "", 230)
        fig_vol.update_layout(yaxis_title="Responses")
        st.plotly_chart(fig_vol, use_container_width=True)

    with cv2:
        st.markdown(section_header("Monthly Snapshot"), unsafe_allow_html=True)
        for _, row in trend.iterrows():
            leader_opt = max(opt_cols, key=lambda o: row[o])
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:12px;
                 background:rgba(79,70,229,.07);border:1px solid rgba(79,70,229,.15);
                 border-radius:12px;padding:12px 16px;margin-bottom:8px">
              <div style="background:linear-gradient(135deg,#4f46e5,#06b6d4);
                   border-radius:8px;padding:8px 14px;font-weight:800;color:white;
                   font-family:Syne,sans-serif;font-size:13px;white-space:nowrap">
                {str(row['month'])}</div>
              <div style="flex:1">
                <div style="font-size:11px;color:#64748b">{int(row['n'])} responses · leader</div>
                <div style="font-size:14px;font-weight:600;color:#f1f5f9">{leader_opt}</div>
              </div>
              <div style="font-size:20px;font-weight:800;color:#4f46e5;
                   font-family:Syne,sans-serif">{row[leader_opt]:.0f}%</div>
            </div>""", unsafe_allow_html=True)


# ── TAB 4 ─────────────────────────────────────────────────────────────────────
with tab4:
    st.markdown(section_header("Winner Summary — All Questions"), unsafe_allow_html=True)
    st.markdown("""
    <style>
    .wt{width:100%;border-collapse:collapse;font-size:13px;font-family:Inter,sans-serif}
    .wt th{background:rgba(79,70,229,.2);color:#818cf8;padding:11px 14px;
        text-align:left;font-weight:600;font-size:11px;text-transform:uppercase;
        letter-spacing:.8px;border:none}
    .wt td{padding:11px 14px;border-bottom:1px solid rgba(79,70,229,.1);color:#cbd5e1}
    .wt tr:hover td{background:rgba(79,70,229,.06)}
    </style>""", unsafe_allow_html=True)
    st.markdown(winner_summary(df).to_html(index=False, border=0, classes="wt"), unsafe_allow_html=True)

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
    st.markdown(section_header("Compare Questions — Toggle View"), unsafe_allow_html=True)

    fig_all = go.Figure()
    for idx, (key, label) in enumerate(QUESTIONS.items()):
        d = vote_distribution(df, key)
        d.columns = ["Option","Count","Percentage"]
        d = d.sort_values("Percentage", ascending=False)
        fig_all.add_trace(go.Bar(
            name=label, x=d["Option"], y=d["Percentage"],
            marker=dict(color=PALETTE[idx%len(PALETTE)], opacity=0.85),
            visible=(idx == 0),
        ))
    buttons = [dict(
        label=label, method="update",
        args=[{"visible": [i==idx for i in range(len(QUESTIONS))]},
              {"title": f"{label} — Distribution"}]
    ) for idx, (_, label) in enumerate(QUESTIONS.items())]

    apply_layout(fig_all, list(QUESTIONS.values())[0] + " — Distribution", 360)
    fig_all.update_layout(
        updatemenus=[dict(
            type="buttons", direction="right", buttons=buttons,
            x=0, y=1.15, xanchor="left",
            bgcolor="#1a1a2e", bordercolor="rgba(79,70,229,.4)",
            font=dict(color="#94a3b8", size=11), active=0,
        )],
        showlegend=False, yaxis_title="Vote Share (%)",
    )
    st.plotly_chart(fig_all, use_container_width=True)


# ── TAB 5 ─────────────────────────────────────────────────────────────────────
with tab5:
    ci, cq = st.columns([3,2], gap="medium")

    with ci:
        st.markdown(section_header("Strategic Insights",
            f"Based on {len(df)} filtered responses"), unsafe_allow_html=True)
        if len(df) < 5:
            st.warning("Too few responses. Adjust filters.")
        else:
            for i, ins in enumerate(generate_text_insights(df)):
                st.markdown(insight_card(ins, i), unsafe_allow_html=True)

    with cq:
        st.markdown(section_header("Data Quality Report"), unsafe_allow_html=True)
        report = generate_quality_report(df_full)
        for label, val, color in [
            ("Total Rows",     report["total_rows"],     "#4f46e5"),
            ("Columns",        report["total_columns"],  "#06b6d4"),
            ("Missing Values", report["missing_values"], "#10b981" if report["missing_values"]==0 else "#ef4444"),
            ("Duplicates",     report["duplicate_rows"], "#10b981" if report["duplicate_rows"]==0  else "#f59e0b"),
        ]:
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;align-items:center;
                 background:rgba(79,70,229,.07);border:1px solid rgba(79,70,229,.15);
                 border-radius:10px;padding:12px 16px;margin-bottom:8px">
              <span style="font-size:13px;color:#94a3b8;font-weight:500">{label}</span>
              <span style="font-size:20px;font-weight:800;color:{color};
                   font-family:Syne,sans-serif">{val}</span>
            </div>""", unsafe_allow_html=True)

        if report["missing_values"] == 0 and report["duplicate_rows"] == 0:
            st.markdown("""
            <div style="background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.3);
                 border-radius:10px;padding:12px 16px;text-align:center">
              <span style="font-size:13px;color:#10b981;font-weight:600">
                ✅  Dataset clean — no issues detected
              </span>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        st.markdown(section_header("Quick Stats by Question"), unsafe_allow_html=True)
        for key, label in QUESTIONS.items():
            d = vote_distribution(df, key)
            d.columns = ["Option","Count","Percentage"]
            top = d.nlargest(1,"Percentage").iloc[0]
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;align-items:center;
                 padding:8px 0;border-bottom:1px solid rgba(79,70,229,.1)">
              <span style="font-size:12px;color:#64748b">{label}</span>
              <div style="text-align:right">
                <div style="font-size:12px;color:#f1f5f9;font-weight:500">{top['Option']}</div>
                <div style="font-size:11px;color:#4f46e5;font-weight:600">{top['Percentage']}%</div>
              </div>
            </div>""", unsafe_allow_html=True)


# ─── footer ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:40px;padding:18px 24px;
     background:rgba(79,70,229,.06);border:1px solid rgba(79,70,229,.15);
     border-radius:14px;display:flex;justify-content:space-between;
     align-items:center;flex-wrap:wrap;gap:8px">
  <div>
    <span style="font-family:Syne,sans-serif;font-weight:700;
         color:#818cf8;font-size:14px">Poll Results Visualizer</span>
    <span style="color:#475569;font-size:12px;margin-left:10px">
         Data Analytics Platform · Built for Analyst Portfolios</span>
  </div>
  <div style="font-size:12px;color:#475569">Pandas · Plotly · Streamlit · Python</div>
</div>
""", unsafe_allow_html=True)
