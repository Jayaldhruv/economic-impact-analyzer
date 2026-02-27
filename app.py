"""
app.py — Economic Impact Analysis Dashboard
Streamlit app | Deploy: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec

from io_engine import IO_MULTIPLIERS, PRESET_PROJECTS, run_io_model

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Economic Impact Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS — Deloitte-inspired professional palette ───────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@400;600;700&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

  html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #f7f8fa;
  }

  /* Header banner */
  .app-header {
    background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 60%, #14517a 100%);
    color: white;
    padding: 2rem 2.5rem 1.6rem;
    border-radius: 0 0 12px 12px;
    margin: -1rem -1rem 2rem -1rem;
  }
  .app-header h1 {
    font-family: 'Source Serif 4', serif;
    font-size: 1.9rem;
    font-weight: 700;
    margin: 0 0 0.3rem 0;
    letter-spacing: -0.3px;
  }
  .app-header p {
    font-size: 0.88rem;
    color: #9dc3e6;
    margin: 0;
    font-weight: 300;
  }

  /* Metric cards */
  .metric-card {
    background: white;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    border-left: 4px solid #1a3a5c;
    box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    margin-bottom: 0.5rem;
  }
  .metric-card.accent { border-left-color: #86bc25; }
  .metric-card.orange { border-left-color: #c55a11; }
  .metric-label {
    font-size: 0.75rem;
    color: #666;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 0.3rem;
    font-weight: 500;
  }
  .metric-value {
    font-size: 1.75rem;
    font-weight: 600;
    color: #0d2137;
    line-height: 1;
  }
  .metric-sub {
    font-size: 0.78rem;
    color: #888;
    margin-top: 0.25rem;
  }

  /* Section headers */
  .section-header {
    font-family: 'Source Serif 4', serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #0d2137;
    border-bottom: 2px solid #1a3a5c;
    padding-bottom: 0.4rem;
    margin: 1.8rem 0 1rem 0;
  }

  /* Methodology note */
  .method-note {
    background: #eef4fb;
    border-left: 3px solid #2e75b6;
    padding: 0.7rem 1rem;
    border-radius: 0 6px 6px 0;
    font-size: 0.8rem;
    color: #1a3a5c;
    margin: 1rem 0;
  }

  /* Tag pills */
  .tag {
    display: inline-block;
    background: #e8f0fa;
    color: #1a3a5c;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 500;
    margin-right: 4px;
  }

  /* Sidebar */
  section[data-testid="stSidebar"] {
    background: #0d2137 !important;
  }
  section[data-testid="stSidebar"] * {
    color: #e0eaf5 !important;
  }
  section[data-testid="stSidebar"] .stSelectbox label,
  section[data-testid="stSidebar"] .stSlider label,
  section[data-testid="stSidebar"] .stRadio label {
    color: #9dc3e6 !important;
    font-size: 0.8rem !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  /* Hide default streamlit elements */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
  <h1>Economic Impact Analyzer</h1>
  <p>Input-Output Framework &nbsp;·&nbsp; Statistics Canada Table 36-10-0594-01 &nbsp;·&nbsp; Canadian Infrastructure Investment</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    mode = st.radio(
        "Analysis Mode",
        ["Preset Project", "Custom Investment"],
        help="Use a preset project or build your own expenditure profile"
    )

    st.markdown("---")

    if mode == "Preset Project":
        project_name = st.selectbox(
            "Select Project",
            list(PRESET_PROJECTS.keys()),
        )
        preset = PRESET_PROJECTS[project_name]

        investment_m = st.slider(
            "Adjust Investment ($M CAD)",
            min_value=100,
            max_value=5000,
            value=preset["default_investment"],
            step=50,
        )

        expenditure_profile = preset["expenditure_profile"]
        province    = preset["province"]
        client      = preset["client"]
        description = preset["description"]

    else:
        project_name = st.text_input("Project Name", value="Custom Infrastructure Project")
        province     = st.selectbox("Province", ["Ontario","British Columbia","Alberta","Quebec","Manitoba","Saskatchewan","Nova Scotia"])
        client       = st.text_input("Client / Organization", value="Government of Canada")
        description  = st.text_area("Project Description", value="Describe the investment project here.")

        investment_m = st.slider(
            "Total Investment ($M CAD)",
            min_value=100, max_value=5000,
            value=500, step=50,
        )

        st.markdown("**Expenditure Profile** (must total 100%)")
        sectors = list(IO_MULTIPLIERS.keys())
        raw_shares = {}
        for s in sectors[:5]:
            default = {"Construction":40,"Manufacturing":20,"Professional & Technical Services":20,
                       "Transportation & Warehousing":10,"Finance & Insurance":10}.get(s,0)
            raw_shares[s] = st.number_input(f"{s[:28]} (%)", 0, 100, default, 5, key=s)

        total_pct = sum(raw_shares.values())
        if total_pct == 0:
            total_pct = 1
        expenditure_profile = {k: v/total_pct for k, v in raw_shares.items() if v > 0}

        if abs(sum(raw_shares.values()) - 100) > 1:
            st.warning(f"⚠️ Shares sum to {sum(raw_shares.values())}% — will be normalized to 100%")

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.72rem; color:#5a8ab5; line-height:1.6;">
    <b>Data Source</b><br>
    Statistics Canada<br>
    Table 36-10-0594-01<br>
    Type B Multipliers (2019)<br><br>
    <b>Methodology</b><br>
    Industry-level I-O model<br>
    Direct · Indirect · Induced
    </div>
    """, unsafe_allow_html=True)

# ── Run Model ─────────────────────────────────────────────────────────────────
results = run_io_model(investment_m, expenditure_profile)
t  = results["totals"]
df = results["sector_df"]
sg = results["sector_gdp"]
sv = results["sensitivity"]

# ── Project Banner ────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="background:white; border-radius:10px; padding:1rem 1.4rem; 
     box-shadow:0 1px 4px rgba(0,0,0,0.07); margin-bottom:1.5rem;
     border-top: 3px solid #86bc25;">
  <div style="font-size:0.75rem; color:#888; text-transform:uppercase; 
       letter-spacing:0.6px; margin-bottom:0.3rem;">Active Project</div>
  <div style="font-family:'Source Serif 4',serif; font-size:1.2rem; 
       font-weight:600; color:#0d2137;">{project_name}</div>
  <div style="font-size:0.83rem; color:#555; margin-top:0.3rem;">{description}</div>
  <div style="margin-top:0.6rem;">
    <span class="tag">📍 {province}</span>
    <span class="tag">🏢 {client}</span>
    <span class="tag">💰 ${investment_m:,}M Investment</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Headline Metrics ──────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Headline Economic Impact</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class="metric-card accent">
      <div class="metric-label">Total GDP Contribution</div>
      <div class="metric-value">${t['total_gdp_m']:,.0f}M</div>
      <div class="metric-sub">${t['gdp_multiplier']:.2f} per $1 invested</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="metric-card">
      <div class="metric-label">Total Economic Output</div>
      <div class="metric-value">${t['total_output_m']:,.0f}M</div>
      <div class="metric-sub">{t['output_multiplier']:.2f}× output multiplier</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class="metric-card">
      <div class="metric-label">Employment Created</div>
      <div class="metric-value">{t['total_jobs']:,}</div>
      <div class="metric-sub">person-years · ${t['cost_per_job']:,} / job</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class="metric-card orange">
      <div class="metric-label">Labour Income Generated</div>
      <div class="metric-value">${t['total_labour_income_m']:,.0f}M</div>
      <div class="metric-sub">wages across all sectors</div>
    </div>""", unsafe_allow_html=True)

# ── Impact Layer Breakdown ────────────────────────────────────────────────────
st.markdown('<div class="section-header">Impact Layer Breakdown</div>', unsafe_allow_html=True)

col_l, col_r = st.columns([1.1, 1])

with col_l:
    st.markdown("""<div class="method-note">
    <b>How the multiplier works:</b> Every $1 invested creates direct output, 
    then ripples through supplier industries (indirect) and consumer spending from wages (induced).
    </div>""", unsafe_allow_html=True)

    layer_data = pd.DataFrame({
        "Layer":  ["Direct", "Indirect", "Induced"],
        "GDP ($M)": [t["direct_gdp_m"], t["indirect_gdp_m"], t["induced_gdp_m"]],
        "Jobs":     [t["direct_jobs"],  t["indirect_jobs"],  t["induced_jobs"]],
    })
    st.dataframe(
        layer_data.style
            .format({"GDP ($M)": "${:,.1f}", "Jobs": "{:,.0f}"})
            .set_properties(**{"font-size": "13px"}),
        use_container_width=True, hide_index=True
    )

with col_r:
    fig, ax = plt.subplots(figsize=(5, 3.2))
    layers = ["Direct", "Indirect", "Induced"]
    vals   = [t["direct_gdp_m"], t["indirect_gdp_m"], t["induced_gdp_m"]]
    colors = ["#0d2137", "#2e75b6", "#9dc3e6"]
    wedges, texts, autotexts = ax.pie(
        vals, labels=layers, colors=colors,
        autopct="%1.0f%%", startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 9},
    )
    for at in autotexts:
        at.set_color("white"); at.set_fontweight("bold")
    ax.set_title("GDP Split by Impact Layer", fontsize=9, color="#0d2137", pad=8)
    fig.patch.set_facecolor("#f7f8fa")
    st.pyplot(fig, use_container_width=True)
    plt.close()

# ── Charts row ────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Sector Analysis & Sensitivity</div>', unsafe_allow_html=True)

ch1, ch2 = st.columns(2)

with ch1:
    # Stacked bar — GDP by sector
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    sectors_short = [s.replace("& ", "&\n")[:22] for s in df.index]
    x = np.arange(len(df))
    w = 0.55
    ax.bar(x, df["direct_gdp_m"],   w, label="Direct",   color="#0d2137", edgecolor="white")
    ax.bar(x, df["indirect_gdp_m"], w, bottom=df["direct_gdp_m"],
           label="Indirect", color="#2e75b6", edgecolor="white")
    ax.bar(x, df["induced_gdp_m"],  w,
           bottom=df["direct_gdp_m"] + df["indirect_gdp_m"],
           label="Induced",  color="#9dc3e6", edgecolor="white")
    ax.set_xticks(x)
    ax.set_xticklabels(sectors_short, fontsize=7.5, rotation=20, ha="right")
    ax.set_ylabel("GDP ($M)", fontsize=8)
    ax.set_title("GDP Contribution by Sector & Layer", fontsize=9, fontweight="bold", color="#0d2137")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f"${v:.0f}M"))
    ax.legend(fontsize=7.5, loc="upper right")
    ax.spines[["top","right"]].set_visible(False)
    fig.patch.set_facecolor("#f7f8fa")
    ax.set_facecolor("#f7f8fa")
    st.pyplot(fig, use_container_width=True)
    plt.close()

with ch2:
    # Sensitivity tornado
    base_v = sv["Base Case"]["gdp_m"]
    t_items = [(k, v["gdp_m"] - base_v) for k, v in sv.items() if k != "Base Case"]
    t_items_sorted = sorted(t_items, key=lambda x: abs(x[1]))
    t_labels = [x[0] for x in t_items_sorted]
    t_vals   = [x[1] for x in t_items_sorted]
    t_colors = ["#375623" if v >= 0 else "#c55a11" for v in t_vals]

    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.barh(range(len(t_labels)), t_vals, color=t_colors, edgecolor="white", height=0.55)
    ax.set_yticks(range(len(t_labels)))
    ax.set_yticklabels(t_labels, fontsize=7.5)
    ax.axvline(0, color="#0d2137", lw=1.5)
    ax.set_xlabel("GDP Δ vs Base Case ($M)", fontsize=8)
    ax.set_title(f"Sensitivity Analysis\nBase Case GDP: ${base_v:.0f}M", fontsize=9, fontweight="bold", color="#0d2137")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f"${v:+.0f}M"))
    ax.spines[["top","right"]].set_visible(False)
    fig.patch.set_facecolor("#f7f8fa")
    ax.set_facecolor("#f7f8fa")
    st.pyplot(fig, use_container_width=True)
    plt.close()

# ── Industry Ripple ───────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Downstream Industry Benefit</div>', unsafe_allow_html=True)

rip_col, tbl_col = st.columns([1.1, 1])

with rip_col:
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    sg_sorted = sg.sort_values()
    bar_colors = ["#86bc25" if s == sg_sorted.idxmax() else "#2e75b6" for s in sg_sorted.index]
    bars = ax.barh(range(len(sg_sorted)), sg_sorted.values,
                   color=bar_colors, edgecolor="white", height=0.6)
    ax.set_yticks(range(len(sg_sorted)))
    ax.set_yticklabels([s[:30] for s in sg_sorted.index], fontsize=8)
    ax.set_xlabel("Total GDP Benefit ($M)", fontsize=8)
    ax.set_title("GDP Benefit by Receiving Industry\n(Direct + Downstream Ripple)", fontsize=9, fontweight="bold", color="#0d2137")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f"${v:.0f}M"))
    for bar, val in zip(bars, sg_sorted.values):
        ax.text(val + 0.5, bar.get_y() + bar.get_height()/2,
                f"${val:.0f}M", va="center", fontsize=7.5, color="#333")
    ax.spines[["top","right"]].set_visible(False)
    fig.patch.set_facecolor("#f7f8fa"); ax.set_facecolor("#f7f8fa")
    st.pyplot(fig, use_container_width=True)
    plt.close()

with tbl_col:
    st.markdown("**Sector-Level Detail**")
    detail = df[["direct_spend_m","total_gdp_m","total_jobs"]].copy()
    detail.columns = ["Direct Spend ($M)", "GDP ($M)", "Jobs"]
    detail.index.name = "Sector"
    st.dataframe(
        detail.style
            .format({"Direct Spend ($M)": "${:,.1f}", "GDP ($M)": "${:,.1f}", "Jobs": "{:,.0f}"})
            .bar(subset=["GDP ($M)"], color="#9dc3e6")
            .set_properties(**{"font-size": "12px"}),
        use_container_width=True
    )

# ── Executive Summary ─────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Executive Summary</div>', unsafe_allow_html=True)

low_gdp  = sv["Pessimistic"]["gdp_m"]
high_gdp = sv["Optimistic"]["gdp_m"]
top_sec  = sg.idxmax()

st.markdown(f"""
<div style="background:white; border-radius:10px; padding:1.4rem 1.8rem;
     box-shadow:0 1px 6px rgba(0,0,0,0.08); font-size:0.85rem; line-height:1.9;">
  <table style="width:100%; border-collapse:collapse;">
    <tr style="border-bottom:2px solid #0d2137;">
      <th style="text-align:left; color:#0d2137; padding:6px 0; width:55%">Indicator</th>
      <th style="text-align:right; color:#0d2137; padding:6px 0; width:25%">Base Case</th>
      <th style="text-align:right; color:#0d2137; padding:6px 0; width:20%">Range</th>
    </tr>
    <tr style="border-bottom:1px solid #eee; background:#fafcff;">
      <td style="padding:6px 0; color:#333;">Total Investment</td>
      <td style="text-align:right; font-weight:600;">${t['investment_m']:,.0f}M</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr style="border-bottom:1px solid #eee;">
      <td style="padding:6px 0; color:#333;">Total Economic Output</td>
      <td style="text-align:right; font-weight:600;">${t['total_output_m']:,.0f}M</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr style="border-bottom:1px solid #eee; background:#fafcff;">
      <td style="padding:6px 0; color:#333;">Total GDP Contribution</td>
      <td style="text-align:right; font-weight:600; color:#86bc25;">${t['total_gdp_m']:,.0f}M</td>
      <td style="text-align:right; color:#888; font-size:0.78rem;">${low_gdp:.0f}M – ${high_gdp:.0f}M</td>
    </tr>
    <tr style="border-bottom:1px solid #eee;">
      <td style="padding:6px 0; color:#333;">Total Employment (Person-Years)</td>
      <td style="text-align:right; font-weight:600;">{t['total_jobs']:,}</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr style="border-bottom:1px solid #eee; background:#fafcff;">
      <td style="padding:6px 0; color:#333;">Total Labour Income</td>
      <td style="text-align:right; font-weight:600;">${t['total_labour_income_m']:,.0f}M</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr style="border-bottom:1px solid #eee;">
      <td style="padding:6px 0; color:#333;">Economy-Wide GDP Multiplier</td>
      <td style="text-align:right; font-weight:600;">{t['gdp_multiplier']:.2f}×</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr style="border-bottom:1px solid #eee; background:#fafcff;">
      <td style="padding:6px 0; color:#333;">Cost per Job Created</td>
      <td style="text-align:right; font-weight:600;">${t['cost_per_job']:,}</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
    <tr>
      <td style="padding:6px 0; color:#333;">Largest Beneficiary Sector</td>
      <td style="text-align:right; font-weight:600; font-size:0.8rem;">{top_sec[:24]}</td>
      <td style="text-align:right; color:#888;">—</td>
    </tr>
  </table>
  <div style="margin-top:1rem; font-size:0.75rem; color:#888; border-top:1px solid #eee; padding-top:0.6rem;">
    <b>Methodology:</b> Statistics Canada Input-Output Framework, Type B Multipliers, Table 36-10-0594-01 (2019 reference year).
    Range reflects pessimistic (−20% investment, −15% multipliers) to optimistic (+20% investment, +15% multipliers) scenarios.
    All values in {pd.Timestamp.today().year} Canadian dollars.
  </div>
</div>
""", unsafe_allow_html=True)
