"""Interactive Streamlit dashboard for INSIGHTRA."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from finops.data.relational import (
    load_tables,
    validate_relational_data,
    build_finance_model,
    build_transaction_model,
    build_balance_snapshot_model,
)
from finops.finance.kpis import calculate_kpis
from finops.automation.controls import detect_exceptions

st.set_page_config(
    page_title="INSIGHTRA | Insurance & Reinsurance Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Black finance workspace with restrained electric-blue accents.
st.markdown(
    """
    <style>
    :root {
      --bg: #050505; --surface: #111111; --surface-raised: #191919;
      --accent: #16a34a; --accent-soft: rgba(22,163,74,.12);
      --text: #f3f3f3; --muted: #a4a4a4; --border: #303030;
      --green: #16a34a; --red: #f07178;
    }
    html, body, [class*="css"] { font-family: "72", "Arial", sans-serif; color: var(--text); font-size: 16px; }
    .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp [data-testid="stMarkdownContainer"] { font-size: 1rem; }
    .stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stWidgetLabel"] label { font-size: .94rem !important; }
    .stApp [data-testid="stCaptionContainer"], .stApp .stCaption { font-size: .84rem !important; }
    .intel-explainer {
      color: #c4c4c4 !important; font-size: .94rem !important;
      line-height: 1.55 !important; font-weight: 400 !important;
      margin: 0 0 12px 0 !important;
    }
    .intel-explainer * { color: #c4c4c4 !important; font-size: .94rem !important; }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] {
      max-width: 100%; height: auto; white-space: normal;
    }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] span {
      white-space: normal; overflow-wrap: anywhere; line-height: 1.25;
    }
    .stApp { background: var(--bg); color: var(--text); }
    [data-testid="stHeader"] { background: rgba(0,0,0,.98); border-bottom: 1px solid var(--border); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] { background: #050505; border-right: 1px solid var(--border); }
    [data-testid="stSidebar"] > div:first-child { background: #050505; }
    .block-container { padding-top: 2.5rem; padding-bottom: 2.5rem; max-width: 100%; }
    [data-testid="stHorizontalBlock"] { align-items: flex-start; gap: .75rem; }
    [data-testid="stVerticalBlockBorderWrapper"] { min-width: 0; }
    [data-testid="stSelectSlider"] { margin-bottom: .35rem; }
    h1, h2, h3 { color: var(--text) !important; letter-spacing: -.015em; font-weight: 600 !important; }
    p, label, [data-testid="stMarkdownContainer"] { color: var(--text); }
    [data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; }
    [data-testid="stMetric"] { background: transparent; border: 0; padding: 0; min-height: 0; }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: .88rem !important; }
    [data-testid="stMetricValue"] { color: var(--text) !important; font-size: 1.72rem !important; font-weight: 650; }
    [data-testid="stMetricDelta"] { font-size: .88rem !important; }
    [data-testid="stTabs"] [role="tablist"] {
      gap: 3px; background: var(--surface); padding: 0 8px;
      border: 1px solid var(--border); border-radius: 9px 9px 0 0;
    }
    [data-testid="stTabs"] button[role="tab"] {
      color: var(--muted); padding: 11px 15px; border-radius: 0; border-bottom: 2px solid transparent;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
      color: var(--accent); background: var(--surface); border-bottom: 2px solid var(--accent); font-weight: 600;
    }
    [data-testid="stSelectbox"] > div > div, [data-testid="stMultiSelect"] > div > div,
    [data-testid="stDateInput"] > div > div, [data-testid="stTextInput"] > div > div {
      background: var(--surface-raised); border: 1px solid #343434; border-radius: 6px; color: var(--text);
    }
    [data-baseweb="select"] > div { background: var(--surface-raised); border-color: #343434; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
      border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: var(--surface);
    }
    [data-testid="stPlotlyChart"] {
      background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
      padding: 7px 7px 0; box-shadow: 0 2px 10px rgba(0,0,0,.12);
    }
    .panel-heading { display:flex; align-items:center; gap:10px; margin:0 0 8px; }
    .panel-icon { width:25px; height:25px; flex:0 0 25px; display:grid; place-items:center; color:#a0a0a0; background:transparent; border:0; border-radius:0; }
    .panel-icon svg { width:22px; height:22px; }
    .panel-heading h3 { margin:0; font-size:1.34rem !important; letter-spacing:-.025em; }
    .panel-description { color:#b0b0b0; font-size:.91rem; line-height:1.5; margin:0 0 18px 35px; }
    [data-testid="stColumn"] { min-width: 0; }
    .hero {
      position:relative; overflow:hidden; padding:24px 30px 22px; border-radius:12px; margin:0 0 18px;
      background: radial-gradient(ellipse at 86% 12%, rgba(22,163,74,.10), transparent 34%), linear-gradient(115deg,#101010 0%,#0b0b0b 58%,#101010 100%);
      border:1px solid #303030; box-shadow:0 10px 32px rgba(0,0,0,.28);
    }
    .hero:after { content:""; position:absolute; right:28px; top:22px; width:76px; height:76px; border:1px solid rgba(22,163,74,.24); border-radius:50%; box-shadow:0 0 0 12px rgba(22,163,74,.035),0 0 0 25px rgba(22,163,74,.02); }
    .hero-title { font-size:2.65rem; line-height:1.05; font-weight:680; letter-spacing:-.045em; color:var(--text); margin:0 0 7px; }
    .hero-sub { color:#c0c0c0; font-size:1.04rem; font-weight:500; }
    .hero-description { color:#929292; font-size:.91rem; line-height:1.5; max-width:860px; margin-top:10px; }
    .section-note { color: var(--muted); font-size: .84rem; margin-top: -.25rem; }
    .model-card {
      background: var(--surface); border: 1px solid var(--border); border-radius: 9px;
      padding: 15px 17px; min-height: 132px; box-shadow: 0 2px 10px rgba(0,0,0,.12);
    }
    .model-name { color: var(--text); font-weight: 600; font-size: .98rem; }
    .model-meta { color: var(--muted); font-size: .76rem; margin-top: 5px; }
    .model-key { color: var(--accent); font-size: .76rem; margin-top: 10px; }
    [data-testid="stVerticalBlockBorderWrapper"] {
      background: linear-gradient(155deg,#171717 0%,#111111 78%);
      border:1px solid #303030; border-top:1px solid #393939;
      border-radius:12px; padding:18px 18px 15px; min-height:222px;
      box-shadow:0 7px 22px rgba(0,0,0,.28);
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetricLabel"] { font-size:.86rem !important; }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetricValue"] { font-size:1.62rem !important; }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stPlotlyChart"] {
      border: 0; box-shadow: none; background: transparent; padding: 0; margin: -3px 0 -2px;
    }
    .kpi-explanation { color: #a3a3a3; font-size: .72rem; line-height: 1.35; min-height: 34px; margin-top: 1px; }
    .stButton button, .stDownloadButton button {
      border-radius: 6px; border: 1px solid #3c3c3c; background: #141414;
      color: #fff; font-weight: 600;
    }
    .stButton button:hover, .stDownloadButton button:hover {
      border-color: #777777; background: #202020; color: #fff;
    }
    [data-testid="stAlert"] { border-radius: 7px; border: 1px solid var(--border); background: var(--surface); color: var(--text); }
    [data-testid="stSidebar"] [data-testid="stAlert"] { background: #151515; }
    [data-testid="stExpander"] { background:#101010; border:1px solid #303030; border-radius:10px; }
    [data-testid="stExpander"] summary { padding:10px 12px; font-size:.98rem !important; font-weight:600; }
    [data-testid="stExpander"] details[open] > summary { color:#f3f3f3; border-bottom:1px solid #292929; }
    [data-testid="stTabs"] button[role="tab"] { font-size:.94rem !important; }
    [data-testid="stPlotlyChart"] { background:#101010; }
    div[data-testid="stVerticalBlock"] > div:has(> [data-testid="stHorizontalBlock"]) { min-width: 0; }
    hr { border-color: var(--border); }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="hero-title">INSIGHTRA</div>
      <div class="hero-sub">Insurance &amp; Reinsurance Intelligence Platform</div>
      <div class="hero-description">A connected finance workspace for insurance and reinsurance — bringing portfolio performance, technical results and forward-looking risk analysis into one decision environment.</div>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading and validating finance data...")
def load_dashboard_data(data_dir: str):
    source_tables = load_tables(Path(data_dir))
    data_issues = validate_relational_data(source_tables)
    if data_issues:
        return source_tables, data_issues, None, None, None
    finance_model = build_finance_model(source_tables)
    transaction_model = build_transaction_model(source_tables)
    snapshot_model = build_balance_snapshot_model(source_tables)
    return source_tables, [], finance_model, transaction_model, snapshot_model


try:
    tables, issues, base, transaction_base, balance_snapshot_base = load_dashboard_data(
        str(ROOT / "data" / "sample" / "relational")
    )
    if issues:
        st.error(f"Relational data quality gate: {len(issues)} issue(s)")
        st.dataframe(pd.DataFrame(issues), use_container_width=True, hide_index=True)
        st.stop()
except Exception as exc:
    st.error(f"Unable to load relational finance model: {exc}")
    st.stop()

# Three-panel workspace with fixed proportions.
selection_workspace, centre_workspace, intelligence_workspace = st.columns(
    [1.6, 5.0, 3.4], gap="small"
)

with selection_workspace, st.container(border=True):
    st.markdown("""
    <div class="panel-heading"><div class="panel-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="10.5" cy="10.5" r="6.5"/><circle cx="10.5" cy="10.5" r="2"/><path d="M15.5 15.5 21 21M10.5 1v3M1 10.5h3"/></svg></div><h3>01 · Selection</h3></div>
    <div class="panel-description">Define the entities, regions, business lines and reporting period included in every financial view and analytical calculation.</div>
    """, unsafe_allow_html=True)
    # Global filters
    st.markdown("#### Portfolio")
    entities = st.multiselect(
        "Legal entity", sorted(base["entity_name"].unique()),
        default=sorted(base["entity_name"].unique()),
    )
    region_values = sorted(base["region"].unique())
    region_map_data = pd.DataFrame([
        {"region": "Europe", "lat": 50.5, "lon": 10.0, "entities": "Switzerland · United Kingdom · Germany · France"},
        {"region": "North America", "lat": 39.0, "lon": -98.0, "entities": "United States"},
        {"region": "Asia Pacific", "lat": 5.0, "lon": 105.0, "entities": "Singapore"},
    ])
    region_map_data = region_map_data[region_map_data["region"].isin(region_values)]
    region_map = go.Figure(go.Scattergeo(
        lat=region_map_data["lat"], lon=region_map_data["lon"],
        text=region_map_data["region"],
        customdata=region_map_data[["entities"]],
        mode="markers+text", textposition="top center",
        marker=dict(size=17, color="#16a34a", opacity=.92,
                    line=dict(width=1.5, color="#d8f3df")),
        hovertemplate="<b>%{text}</b><br>%{customdata[0]}<br>Click to filter region<extra></extra>",
    ))
    region_map.update_layout(
        height=205, margin=dict(l=0, r=0, t=4, b=0),
        paper_bgcolor="#171717", font=dict(color="#d5d5d5", size=10),
        clickmode="event+select",
        geo=dict(
            bgcolor="#171717", showland=True, landcolor="#292929",
            showocean=True, oceancolor="#111111", showlakes=False,
            showcountries=True, countrycolor="#454545",
            showcoastlines=True, coastlinecolor="#454545",
            projection_type="natural earth",
            lataxis_range=[-48, 78], lonaxis_range=[-165, 180],
        ),
        showlegend=False,
    )
    map_event = st.plotly_chart(
        region_map, use_container_width=True, config={"displayModeBar": False},
        key="region_selection_map", on_select="rerun", selection_mode="points",
    )
    map_points = map_event.selection.points if hasattr(map_event, "selection") else []
    if map_points:
        point_index = map_points[-1].get("point_index")
        if point_index is not None and 0 <= point_index < len(region_map_data):
            if st.session_state.get("last_region_map_point") != point_index:
                chosen_region = region_map_data.iloc[point_index]["region"]
                st.session_state["region_filter"] = [chosen_region]
                st.session_state["last_region_map_point"] = point_index
    else:
        st.session_state["last_region_map_point"] = None
    regions = st.multiselect(
        "Region · select on map or use list", region_values,
        default=region_values, key="region_filter",
        help="Click a regional marker on the map to focus the dashboard. Use this list to select multiple regions.",
    )
    with st.expander("View full selected names", expanded=False):
        for label, values in [
            ("Legal entities", entities if "entities" in locals() else []),
            ("Regions", regions),
        ]:
            st.markdown(f"**{label}**")
            for value in values:
                st.write(f"• {value}")
    lines = st.multiselect(
        "Business line", sorted(base["business_line_name"].unique()),
        default=sorted(base["business_line_name"].unique()), key="business_line_filter",
    )
    with st.expander("View complete portfolio selection", expanded=False):
        st.markdown("**Legal entities**")
        for value in entities:
            st.write(f"• {value}")
        st.markdown("**Business lines**")
        for value in lines:
            st.write(f"• {value}")
    period_dim = tables["periods"].copy()
    period_dim["period_start_date"] = pd.to_datetime(period_dim["period_start_date"], format="%d.%m.%Y")
    period_dim["period_end_date"] = pd.to_datetime(period_dim["period_end_date"], format="%d.%m.%Y")
    period_dim = period_dim.sort_values("period_start_date")
    min_date = min(period_dim["period_start_date"].min(), transaction_base["posting_date"].min()).date()
    max_date = max(period_dim["period_end_date"].max(), transaction_base["posting_date"].max()).date()
    st.markdown("#### Reporting dates")
    date_level = st.selectbox(
        "Date range granularity", ["Day", "Month", "Year"], index=1,
        help="Choose whether the reporting window is defined by exact dates, calendar months or calendar years. Charts use the same granularity automatically.",
        key="global_date_level",
    )
    if date_level == "Day":
        selected_range = st.date_input(
            "Exact date range",
            value=(period_dim["period_start_date"].min().date(), period_dim["period_end_date"].max().date()),
            min_value=min_date, max_value=max_date, format="DD/MM/YYYY", key="global_day_range",
        )
        if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
            start_date, end_date = selected_range
        elif isinstance(selected_range, (tuple, list)) and len(selected_range) == 1:
            start_date = end_date = selected_range[0]
        else:
            start_date = end_date = selected_range
    elif date_level == "Month":
        period_dim["month_key"] = period_dim["period_start_date"].dt.strftime("%Y-%m")
        month_keys = sorted(period_dim["month_key"].unique())
        c_start, c_end = st.columns(2)
        start_month = c_start.selectbox("From month", month_keys, index=0, format_func=lambda x: pd.Timestamp(f"{x}-01").strftime("%b %Y"), key="global_start_month")
        end_month = c_end.selectbox("To month", month_keys, index=len(month_keys)-1, format_func=lambda x: pd.Timestamp(f"{x}-01").strftime("%b %Y"), key="global_end_month")
        if month_keys.index(start_month) > month_keys.index(end_month):
            st.error("The start month must be on or before its end.")
            st.stop()
        start_date = pd.Timestamp(f"{start_month}-01").date()
        end_date = (pd.Timestamp(f"{end_month}-01") + pd.offsets.MonthEnd(1)).date()
    else:
        year_values = sorted(period_dim["period_start_date"].dt.year.unique().tolist())
        c_start, c_end = st.columns(2)
        start_year = c_start.selectbox("From year", year_values, index=0, key="global_start_year")
        end_year = c_end.selectbox("To year", year_values, index=len(year_values)-1, key="global_end_year")
        if start_year > end_year:
            st.error("The start year must be on or before its end.")
            st.stop()
        start_date = pd.Timestamp(year=int(start_year), month=1, day=1).date()
        end_date = pd.Timestamp(year=int(end_year), month=12, day=31).date()
    if start_date > end_date:
        st.error("The start of the reporting window must be on or before its end.")
        st.stop()
    st.caption("Daily actuals use dated postings; budgets remain monthly; reserves use month-end snapshots.")
    st.caption("EUR consolidation uses the synthetic period FX table.")

with centre_workspace, st.container(border=True):
    st.markdown("""
    <div class="panel-heading"><div class="panel-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M3 20V4M3 20h18"/><rect x="6" y="12" width="3" height="5" rx=".5"/><rect x="11" y="8" width="3" height="9" rx=".5"/><rect x="16" y="5" width="3" height="12" rx=".5"/></svg></div><h3>02 · Financial cockpit</h3></div>
    <div class="panel-description">Monitor financial performance, technical profitability, budget variances and transaction-level movements using the selected portfolio scope.</div>
    """, unsafe_allow_html=True)
    # Monthly fact records are selected when their reporting interval overlaps the exact date range.
    selected_periods = period_dim.loc[
        (period_dim["period_start_date"].dt.date <= end_date)
        & (period_dim["period_end_date"].dt.date >= start_date),
        "period_id",
    ].tolist()
    filtered = base[
        base["entity_name"].isin(entities)
        & base["region"].isin(regions)
        & base["business_line_name"].isin(lines)
        & base["period_id"].isin(selected_periods)
    ].copy()
    if filtered.empty:
        st.info("No records match the selected filters. Adjust the sidebar selections.")
        st.stop()
    
    k = calculate_kpis(filtered)
    
    # Daily flow results are derived from posting-level data for the exact date window.
    daily_tx = transaction_base[
        transaction_base["entity_name"].isin(entities)
        & transaction_base["region"].isin(regions)
        & transaction_base["business_line_name"].isin(lines)
        & transaction_base["posting_date"].dt.date.between(start_date, end_date)
    ].copy()
    
    def flow(metric):
        return float(daily_tx.loc[daily_tx["financial_metric"] == metric, "amount_eur"].sum())
    
    revenue = flow("insurance_revenue")
    premiums = flow("premiums")
    claims = flow("claims_incurred")
    paid = flow("claims_paid")
    acquisition = flow("acquisition_costs")
    opex = flow("operating_expenses")
    snapshot_scope = balance_snapshot_base[
        balance_snapshot_base["entity_name"].isin(entities)
        & balance_snapshot_base["region"].isin(regions)
        & balance_snapshot_base["business_line_name"].isin(lines)
        & (balance_snapshot_base["snapshot_date"].dt.date <= end_date)
    ].sort_values("snapshot_date")
    latest_snapshots = snapshot_scope.groupby(["entity_id", "business_line_id"], as_index=False).tail(1)
    reserves = float(latest_snapshots["amount_eur"].sum()) if not latest_snapshots.empty else None
    expenses = acquisition + opex
    underwriting = revenue - claims - expenses
    totals = {
        "insurance_revenue": revenue, "premiums": premiums, "claims_incurred": claims,
        "claims_paid": paid, "claims_ratio": claims / revenue if revenue else None,
        "acquisition_ratio": acquisition / revenue if revenue else None,
        "operating_expense_ratio": opex / revenue if revenue else None,
        "expense_ratio": expenses / revenue if revenue else None,
        "combined_ratio": (claims + expenses) / revenue if revenue else None,
        "underwriting_result": underwriting, "underwriting_margin": underwriting / revenue if revenue else None,
        "paid_to_incurred_ratio": paid / claims if claims else None,
        "reserve_to_incurred_ratio": reserves / claims if reserves is not None and claims else None,
    }
    
    
    def eur(value):
        return f"€{value:,.0f}"
    
    
    def pct(value):
        return f"{value:.1%}" if value is not None and pd.notna(value) else "N/A"
    
    
    def month_name(value):
        months_es = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        stamp = pd.Timestamp(value)
        return f"{months_es[stamp.month - 1]} {stamp.year}"
    
    
    reporting_summary = (
        f"{date_level} reporting window: {start_date.strftime('%d.%m.%Y')} – "
        f"{end_date.strftime('%d.%m.%Y')} · {len(daily_tx):,} postings · "
        f"{daily_tx['entity_name'].nunique()} entities · "
        f"{daily_tx['business_line_name'].nunique()} business lines"
    )
    selection_workspace.markdown("#### Reporting window summary")
    selection_workspace.info(reporting_summary)
    st.caption(
        "KPI values cover the selected reporting window. Change indicators compare the first "
        "and last time bucket inside that same window; ratio KPIs are shown in percentage points. "
        "Sparklines follow the selected date granularity."
    )
    
    # Build one consistent time series from the exact posting-level date selection.
    # Day = daily postings; Month = calendar months; Year = calendar years when
    # multiple years are selected, or monthly detail when only one year is selected.
    flow_metrics = [
        "insurance_revenue", "premiums", "claims_incurred", "claims_paid",
        "acquisition_costs", "operating_expenses",
    ]
    daily_flow = daily_tx.loc[daily_tx["financial_metric"].isin(flow_metrics)].copy()
    if date_level == "Day":
        daily_flow["bucket_date"] = daily_flow["posting_date"].dt.normalize()
        bucket_label = "day"
    elif date_level == "Year" and start_date.year != end_date.year:
        daily_flow["bucket_date"] = daily_flow["posting_date"].dt.to_period("Y").dt.to_timestamp()
        bucket_label = "year"
    else:
        daily_flow["bucket_date"] = daily_flow["posting_date"].dt.to_period("M").dt.to_timestamp()
        bucket_label = "month"
    
    if not daily_flow.empty:
        daily_series = (
            daily_flow.pivot_table(
                index="bucket_date", columns="financial_metric", values="amount_eur",
                aggfunc="sum", fill_value=0,
            )
            .reindex(columns=flow_metrics, fill_value=0)
            .reset_index()
            .sort_values("bucket_date")
            .reset_index(drop=True)
        )
        revenue_base = daily_series["insurance_revenue"].where(daily_series["insurance_revenue"] != 0)
        claims_base = daily_series["claims_incurred"].where(daily_series["claims_incurred"] != 0)
        daily_series["underwriting_result"] = (
            daily_series["insurance_revenue"] - daily_series["claims_incurred"]
            - daily_series["acquisition_costs"] - daily_series["operating_expenses"]
        )
        daily_series["claims_ratio"] = daily_series["claims_incurred"] / revenue_base
        daily_series["combined_ratio"] = (
            daily_series["claims_incurred"] + daily_series["acquisition_costs"]
            + daily_series["operating_expenses"]
        ) / revenue_base
        daily_series["acquisition_ratio"] = daily_series["acquisition_costs"] / revenue_base
        daily_series["operating_expense_ratio"] = daily_series["operating_expenses"] / revenue_base
        daily_series["paid_to_incurred_ratio"] = daily_series["claims_paid"] / claims_base
    else:
        daily_series = pd.DataFrame(columns=["bucket_date"] + flow_metrics + [
            "underwriting_result", "claims_ratio", "combined_ratio",
            "acquisition_ratio", "operating_expense_ratio", "paid_to_incurred_ratio",
        ])
    
    kpi_cards = [
        ("insurance_revenue", "Insurance revenue", eur(totals["insurance_revenue"]), "Sum of posted insurance revenue within the selected dates.", "amount"),
        ("claims_ratio", "Claims ratio", pct(totals["claims_ratio"]), "Claims incurred ÷ insurance revenue. Indicates claims cost intensity.", "ratio"),
        ("combined_ratio", "Combined ratio", pct(totals["combined_ratio"]), "(Claims + acquisition + operating expenses) ÷ insurance revenue. Prototype measure.", "ratio"),
        ("underwriting_result", "Underwriting result", eur(totals["underwriting_result"]), "Insurance revenue less claims incurred and underwriting expenses.", "amount"),
        ("premiums", "Gross premiums", eur(totals["premiums"]), "Sum of posted gross premium movements in the selected window.", "amount"),
        ("paid_to_incurred_ratio", "Claims paid / incurred", pct(totals["paid_to_incurred_ratio"]), "Claims paid ÷ claims incurred. Cash settlement indicator.", "ratio"),
        ("acquisition_ratio", "Acquisition ratio", pct(totals["acquisition_ratio"]), "Acquisition costs ÷ insurance revenue.", "ratio"),
        ("operating_expense_ratio", "Operating expense ratio", pct(totals["operating_expense_ratio"]), "Operating expenses ÷ insurance revenue.", "ratio"),
    ]
    
    for offset in (0, 4):
        cols = st.columns(4, gap="small")
        for col, card in zip(cols, kpi_cards[offset:offset + 4]):
            metric, title, display_value, explanation, metric_type = card
            series = (
                daily_series[metric].dropna()
                if metric in daily_series.columns and not daily_series.empty
                else pd.Series(dtype=float)
            )
    
            # Compare first and last buckets inside the selected window. Ratio movements
            # are expressed as percentage points; monetary metrics as relative percent.
            if len(series) >= 2:
                first_value = float(series.iloc[0])
                last_value = float(series.iloc[-1])
                if metric_type == "ratio":
                    delta_value = (last_value - first_value) * 100
                    delta_text = f"{delta_value:+.1f} pp vs first {bucket_label}"
                elif first_value == 0:
                    delta_text = "New vs first bucket" if last_value != 0 else "0.0%"
                else:
                    delta_value = ((last_value - first_value) / abs(first_value)) * 100
                    delta_text = f"{delta_value:+.1f}% vs first {bucket_label}"
            elif len(series) == 1:
                delta_text = "N/A · one time bucket"
            else:
                delta_text = "N/A · no postings"
    
            delta_direction = (
                "inverse"
                if metric in {"claims_ratio", "combined_ratio", "acquisition_ratio", "operating_expense_ratio"}
                else "normal"
            )
            with col:
                with st.container(border=True):
                    st.metric(
                        title, display_value, delta=delta_text,
                        delta_color=delta_direction,
                    )
                    if len(series) >= 1:
                        x_values = daily_series.loc[series.index, "bucket_date"]
                        y_values = series.astype(float).to_numpy()
                        y_min = float(y_values.min())
                        y_max = float(y_values.max())
                        spread = y_max - y_min
                        padding = max(spread * 0.22, abs(y_max) * 0.025, 0.01)
                        spark = go.Figure()
                        spark.add_trace(go.Scatter(
                            x=x_values, y=y_values, mode="lines+markers",
                            line=dict(color="#62aaff", width=2.4),
                            marker=dict(color="#8bc0ff", size=4),
                            hovertemplate="%{x|%d %b %Y}<br>%{y:,.2f}<extra></extra>",
                        ))
                        spark.update_layout(
                            height=72, margin=dict(l=0, r=0, t=5, b=4),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            showlegend=False, hovermode="x",
                            xaxis=dict(visible=False, fixedrange=True, type="date"),
                            yaxis=dict(
                                visible=False, fixedrange=True, autorange=False,
                                range=[y_min - padding, y_max + padding],
                            ),
                        )
                        st.plotly_chart(
                            spark, use_container_width=True, config={"displayModeBar": False},
                            key=f"kpi_spark_{metric}",
                        )
                    st.markdown(
                        f'<div class="kpi-explanation">{explanation}</div>',
                        unsafe_allow_html=True,
                    )
    
    
    # Permanent right-hand intelligence workspace.
    overview, performance, budget, controls, transactions_tab, data_tab = st.tabs(
        ["Overview", "Performance", "Budget analysis", "Controls & closing", "Transaction explorer", "Data model"]
    )
    with overview:
        left, right = st.columns(2)
        with left:
            st.subheader("Revenue and underwriting result by reporting month")
            st.caption("Monthly actuals for each selected reporting period. Each point is the sum of the month, not a daily run-rate.")
            trend = k.groupby(["period_end_date", "reporting_period"], as_index=False)[
                ["insurance_revenue_eur", "underwriting_result"]
            ].sum().sort_values("period_end_date")
            trend = trend.melt(
                id_vars=["period_end_date", "reporting_period"],
                var_name="metric", value_name="amount_eur",
            )
            trend["period_label"] = trend["period_end_date"].map(month_name)
            fig = px.line(trend, x="period_label", y="amount_eur", color="metric", markers=True)
            fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#eeeeee")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.subheader("Revenue by business line")
            st.caption("Contribution of each selected business line to total insurance revenue in the reporting window.")
            mix = k.groupby("business_line_name", as_index=False)["insurance_revenue_eur"].sum()
            fig = px.pie(mix, names="business_line_name", values="insurance_revenue_eur", hole=0.58)
            fig.update_layout(paper_bgcolor="#101010", font_color="#dce7f5")
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("Performance by entity")
        st.caption("Compares revenue by legal entity; bar colour represents underwriting result after claims and operating expenses.")
        entity_view = k.groupby("entity_name", as_index=False).agg(
            revenue_eur=("insurance_revenue_eur", "sum"),
            claims_eur=("claims_incurred_eur", "sum"),
            expenses_eur=("total_expenses", "sum"),
            underwriting_result_eur=("underwriting_result", "sum"),
        )
        fig = px.bar(
            entity_view, x="entity_name", y="revenue_eur", color="underwriting_result_eur",
            title="Insurance revenue (EUR), coloured by underwriting result",
        )
        fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#dce7f5")
        st.plotly_chart(fig, use_container_width=True)
    
    with performance:
        st.subheader("Insurance performance indicators")
        st.caption("Ratios are calculated from aggregated monthly amounts for the reporting periods overlapping the selected window. Partial-month date selections do not prorate monthly facts.")
        ratio_cols = [
            "claims_ratio", "acquisition_ratio", "operating_expense_ratio", "expense_ratio",
            "combined_ratio", "underwriting_margin", "paid_to_incurred_ratio",
            "reserve_to_incurred_ratio", "premium_to_revenue_ratio",
        ]
        choice = st.selectbox("Select KPI for trend analysis", ratio_cols, index=4)
        trend = k.groupby(["period_end_date", "reporting_period"], as_index=False).agg(
            revenue=("insurance_revenue_eur", "sum"),
            claims=("claims_incurred_eur", "sum"),
            paid=("claims_paid_eur", "sum"),
            acquisition=("acquisition_costs_eur", "sum"),
            opex=("operating_expenses_eur", "sum"),
            reserves=("technical_reserves_eur", "sum"),
            premiums=("premiums_eur", "sum"),
        ).sort_values("period_end_date")
        trend["claims_ratio"] = trend["claims"] / trend["revenue"]
        trend["acquisition_ratio"] = trend["acquisition"] / trend["revenue"]
        trend["operating_expense_ratio"] = trend["opex"] / trend["revenue"]
        trend["expense_ratio"] = (trend["acquisition"] + trend["opex"]) / trend["revenue"]
        trend["combined_ratio"] = (trend["claims"] + trend["acquisition"] + trend["opex"]) / trend["revenue"]
        trend["underwriting_margin"] = (trend["revenue"] - trend["claims"] - trend["acquisition"] - trend["opex"]) / trend["revenue"]
        trend["paid_to_incurred_ratio"] = trend["paid"] / trend["claims"]
        trend["reserve_to_incurred_ratio"] = trend["reserves"] / trend["claims"]
        trend["premium_to_revenue_ratio"] = trend["premiums"] / trend["revenue"]
        trend["period_label"] = trend["period_end_date"].map(month_name)
        fig = px.line(trend, x="period_label", y=choice, markers=True, title=f"{choice.replace('_', ' ').title()} by reporting period")
        fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#dce7f5")
        st.plotly_chart(fig, use_container_width=True)
        line_view = k.groupby("business_line_name", as_index=False).agg(
            revenue_eur=("insurance_revenue_eur", "sum"),
            claims_eur=("claims_incurred_eur", "sum"),
            acquisition_eur=("acquisition_costs_eur", "sum"),
            opex_eur=("operating_expenses_eur", "sum"),
        )
        line_view["combined_ratio"] = (
            line_view["claims_eur"] + line_view["acquisition_eur"] + line_view["opex_eur"]
        ) / line_view["revenue_eur"]
        st.subheader("Combined ratio by business line")
        fig = px.bar(line_view, x="business_line_name", y="combined_ratio", text_auto=".1%")
        fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#dce7f5")
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Detailed KPI records")
        display_cols = [
            "entity_name", "reporting_period_label", "business_line_name",
            "insurance_revenue_eur", "claims_incurred_eur", "claims_ratio",
            "expense_ratio", "combined_ratio", "underwriting_result", "underwriting_margin",
        ]
        st.dataframe(k[display_cols].round(4), use_container_width=True, hide_index=True)
    
        st.subheader("Technical reserve snapshot")
        st.caption("Technical reserves are point-in-time balances. The dashboard shows the latest month-end snapshot on or before the selected end date; snapshots are never summed across dates.")
        if latest_snapshots.empty:
            st.info("No balance snapshot is available on or before the selected end date.")
        else:
            snapshot_view = latest_snapshots[["entity_name", "business_line_name", "snapshot_date", "amount_local", "currency", "amount_eur"]].copy()
            snapshot_view["snapshot_date"] = snapshot_view["snapshot_date"].dt.strftime("%d.%m.%Y")
            st.dataframe(snapshot_view, use_container_width=True, hide_index=True)
    
    with budget:
        st.subheader("Monthly actual vs budget")
        st.info("Budget comparisons always use complete monthly actual and budget records for each overlapping reporting period. If the selected window is a partial month, the monthly comparison is still a full-month comparison; it is not a daily or prorated variance.")
        st.caption("This view compares complete monthly actuals and monthly budgets for reporting months overlapping the selected date range. It does not prorate either side for partial-month selections.")
        budget_view = k.groupby("entity_name", as_index=False).agg(
            actual_revenue=("insurance_revenue_eur", "sum"),
            budget_revenue=("budget_revenue_eur", "sum"),
            actual_claims=("claims_incurred_eur", "sum"),
            budget_claims=("budget_claims_eur", "sum"),
        )
        budget_view["revenue_variance"] = budget_view["actual_revenue"] - budget_view["budget_revenue"]
        budget_view["revenue_variance_pct"] = budget_view["revenue_variance"] / budget_view["budget_revenue"].replace(0, float("nan"))
        fig = px.bar(
            budget_view.melt("entity_name", value_vars=["actual_revenue", "budget_revenue"], var_name="scenario", value_name="amount_eur"),
            x="entity_name", y="amount_eur", color="scenario", barmode="group",
        )
        fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#dce7f5")
        st.caption("The grouped bars compare full-month actual revenue with full-month budget revenue for each selected entity. The variance table below shows actual minus budget.")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(
            budget_view.style.format({
                c: "€{:,.0f}" for c in ["actual_revenue", "budget_revenue", "actual_claims", "budget_claims", "revenue_variance"]
            }).format({"revenue_variance_pct": "{:.1%}"}),
            use_container_width=True, hide_index=True,
        )
        st.subheader("Revenue variance by entity and business line")
        detail = k.groupby(["entity_name", "business_line_name"], as_index=False).agg(
            actual_revenue=("insurance_revenue_eur", "sum"),
            budget_revenue=("budget_revenue_eur", "sum"),
        )
        detail["revenue_variance"] = detail["actual_revenue"] - detail["budget_revenue"]
        detail["revenue_variance_pct"] = detail["revenue_variance"] / detail["budget_revenue"].replace(0, float("nan"))
        st.dataframe(
            detail.style.format({
                "actual_revenue": "€{:,.0f}", "budget_revenue": "€{:,.0f}",
                "revenue_variance": "€{:,.0f}", "revenue_variance_pct": "{:.1%}",
            }),
            use_container_width=True, hide_index=True,
        )
    
    
    with controls:
        st.subheader("Automated finance controls")
        st.caption(
            "Read-only controls flag negative financial values for review. "
            "Actual-versus-budget variances remain available in the Budget analysis tab; "
            "The control set is limited to negative-value checks."
        )
        exceptions = detect_exceptions(filtered)
        c1, c2 = st.columns(2)
        c1.metric("Negative-value exceptions", len(exceptions))
        c2.metric("Affected records", int(exceptions["source_row"].nunique()) if not exceptions.empty else 0)
        if exceptions.empty:
            st.success("No negative financial values were detected in the selected monthly records.")
        else:
            st.dataframe(
                exceptions.style.format({"actual_eur": "€{:,.0f}", "amount_eur": "€{:,.0f}"}),
                use_container_width=True, hide_index=True,
            )
            st.download_button(
                "Download exceptions CSV", exceptions.to_csv(index=False),
                "insightra_exceptions.csv", "text/csv",
            )
        st.caption(
            "Controls run on monthly fact records for reporting periods overlapping the selected window. "
            "A partial-month selection therefore evaluates the complete monthly record. "
            "Controls are read-only and require human review."
        )
    
    with transactions_tab:
        st.subheader("Transaction-level finance ledger")
        st.markdown('<div class="section-note">Exact posting and document date filters. Use the calendar to select any start and end date.</div>', unsafe_allow_html=True)
        tx_filtered = transaction_base[
            transaction_base["entity_name"].isin(entities)
            & transaction_base["region"].isin(regions)
            & transaction_base["business_line_name"].isin(lines)
            & transaction_base["period_id"].isin(selected_periods)
            & transaction_base["posting_date"].dt.date.between(start_date, end_date)
        ].copy()
        if tx_filtered.empty:
            st.info("No transactions match the global filters.")
        else:
            min_post, max_post = transaction_base["posting_date"].min().date(), transaction_base["posting_date"].max().date()
            min_doc, max_doc = transaction_base["document_date"].min().date(), transaction_base["document_date"].max().date()
            date_filters = st.columns(2)
            with date_filters[0]:
                st.markdown("**Posting date**")
                posting_range = st.date_input(
                    "Posting date range", value=(min_post, max_post),
                    min_value=min_post, max_value=max_post, format="DD/MM/YYYY", key="txn_post_range",
                )
            with date_filters[1]:
                st.markdown("**Document date**")
                document_range = st.date_input(
                    "Document date range", value=(min_doc, max_doc),
                    min_value=min_doc, max_value=max_doc, format="DD/MM/YYYY", key="txn_doc_range",
                )
            def unpack_range(value):
                if isinstance(value, (tuple, list)) and len(value) == 2:
                    return value[0], value[1]
                if isinstance(value, (tuple, list)) and len(value) == 1:
                    return value[0], value[0]
                return value, value
            posting_from, posting_to = unpack_range(posting_range)
            document_from, document_to = unpack_range(document_range)
            metric_options = ["All"] + sorted(tx_filtered["financial_metric"].unique().tolist())
            source_options = ["All"] + sorted(tx_filtered["source_system"].unique().tolist())
            filters = st.columns(2)
            with filters[0]:
                selected_metric = st.selectbox("Financial measure", metric_options, key="txn_metric")
            with filters[1]:
                selected_source = st.selectbox("Source system", source_options, key="txn_source")
            if posting_from > posting_to or document_from > document_to:
                st.error("The start date must be on or before the end date.")
                st.stop()
            tx_filtered = tx_filtered[
                tx_filtered["posting_date"].dt.date.between(posting_from, posting_to)
                & tx_filtered["document_date"].dt.date.between(document_from, document_to)
            ]
            if selected_metric != "All":
                tx_filtered = tx_filtered[tx_filtered["financial_metric"] == selected_metric]
            if selected_source != "All":
                tx_filtered = tx_filtered[tx_filtered["source_system"] == selected_source]
            t1, t2, t3 = st.columns(3)
            t1.metric("Transactions", f"{len(tx_filtered):,}")
            t2.metric("Selected line amount (non-additive)", eur(tx_filtered["amount_eur"].sum()))
            t3.metric("Net debit / credit", eur(tx_filtered["signed_amount_eur"].sum()))
            if tx_filtered.empty:
                st.info("No transactions match the selected detail filters.")
            else:
                if date_level == "Day":
                    tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%d.%m.%Y")
                elif date_level == "Month":
                    months_es = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio", 7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
                    tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.month.map(months_es) + " " + tx_filtered["posting_date"].dt.year.astype(str)
                else:
                    tx_filtered["time_bucket"] = tx_filtered["posting_date"].dt.strftime("%Y")
                daily = tx_filtered.groupby("time_bucket", as_index=False)["amount_eur"].sum()
                fig = px.bar(daily, x="time_bucket", y="amount_eur", title=f"Gross postings by {date_level.lower()}")
                fig.update_layout(paper_bgcolor="#101010", plot_bgcolor="#101010", font_color="#dce7f5")
                st.plotly_chart(fig, use_container_width=True)
                metric_summary = tx_filtered.groupby("financial_metric", as_index=False).agg(
                    transaction_count=("transaction_id", "count"), amount_eur=("amount_eur", "sum")
                )
                st.dataframe(metric_summary, use_container_width=True, hide_index=True)
                display_tx = tx_filtered.copy()
                for date_col in ["posting_date", "document_date"]:
                    display_tx[date_col] = display_tx[date_col].dt.strftime("%d.%m.%Y")
                columns = [
                    "transaction_id", "source_document_id", "line_item", "posting_date", "document_date",
                    "entity_name", "business_line_name", "period_id", "financial_metric", "gl_account",
                    "account_description", "dr_cr", "amount_local", "currency", "amount_eur",
                    "source_system", "journal_status",
                ]
                st.dataframe(display_tx[columns], use_container_width=True, hide_index=True)
                st.download_button("Download transaction detail", display_tx[columns].to_csv(index=False), "insightra_transactions.csv", "text/csv")
        st.caption("Amounts are positive gross line values; D/C indicates debit or credit. Signed amount is debit-positive and credit-negative. Illustrative subledger-style records, not a balanced general ledger.")
    
    with data_tab:
        st.subheader("Relational data architecture")
        st.markdown(
            '<div class="section-note">A navigable overview of the dimensions, financial facts and transaction-level lineage that power the dashboard.</div>',
            unsafe_allow_html=True,
        )
        table_descriptions = {
            "entities": ("Legal entities", "Master data", "entity_id · PK", "Currency, region and legal-entity attributes"),
            "business_lines": ("Business lines", "Master data", "business_line_id · PK", "Insurance portfolio segmentation"),
            "periods": ("Reporting periods", "Time dimension", "period_id · PK", "Monthly start and end dates"),
            "fx_rates": ("FX rates", "Reference data", "fx_rate_id · PK", "Period and currency conversion to EUR"),
            "actuals": ("Actuals", "Financial fact", "actual_id · PK", "Monthly actual financial measures"),
            "budgets": ("Budgets", "Financial fact", "budget_id · PK", "Monthly plan and budget measures"),
            "transactions": ("Transactions", "Posting-level fact", "transaction_id · PK", "Dated source movements linked to actuals"),
            "balance_snapshots": ("Balance snapshots", "Point-in-time fact", "snapshot_id · PK", "Month-end technical reserve balances"),
        }
        preferred_order = ["entities", "business_lines", "periods", "fx_rates", "actuals", "budgets", "transactions", "balance_snapshots"]
        for row_start in range(0, len(preferred_order), 4):
            cards = st.columns(4)
            for column_index, name in enumerate(preferred_order[row_start:row_start + 4]):
                frame = tables[name]
                title, layer, key, description = table_descriptions[name]
                with cards[column_index]:
                    st.markdown(
                        f'<div class="model-card"><div class="model-name">{title}</div>'
                        f'<div class="model-meta">{layer} · {len(frame):,} records</div>'
                        f'<div class="model-key">{key}</div><div class="model-meta">{description}</div></div>',
                        unsafe_allow_html=True,
                    )
        st.markdown("### Relationship map")
        node_labels = ["Entities", "Business lines", "Reporting periods", "FX rates", "Actuals", "Budgets", "Transactions", "Balance snapshots"]
        node_colors = [
            "rgba(110,174,245,.95)", "rgba(110,174,245,.95)", "rgba(110,174,245,.95)",
            "rgba(176,157,239,.95)", "rgba(88,199,171,.95)", "rgba(88,199,171,.95)",
            "rgba(244,181,108,.95)", "rgba(88,199,171,.95)",
        ]
        links = {
            "source": [0, 1, 2, 2, 0, 1, 2, 0, 1, 2, 4],
            "target": [4, 4, 4, 3, 5, 5, 5, 6, 6, 6, 7],
            "value": [1] * 11,
        }
        relation_fig = go.Figure(data=[go.Sankey(
            arrangement="snap",
            node=dict(
                pad=28, thickness=18, line=dict(color="rgba(220,235,255,.25)", width=1),
                label=node_labels, color=node_colors,
                hovertemplate="%{label}<extra></extra>",
            ),
            link=dict(
                source=links["source"], target=links["target"], value=links["value"],
                color="rgba(157,200,255,.28)",
                hovertemplate="%{source.label} → %{target.label}<extra></extra>",
            ),
        )])
        relation_fig.update_layout(
            height=390, margin=dict(l=12, r=12, t=16, b=12),
            paper_bgcolor="#101010", plot_bgcolor="#101010", font=dict(color="#dce7f5", size=12),
        )
        st.plotly_chart(relation_fig, use_container_width=True)
        relation_rows = [
            ("entities", "entity_id", "actuals / budgets / transactions / snapshots", "1 : N"),
            ("business_lines", "business_line_id", "actuals / budgets / transactions / snapshots", "1 : N"),
            ("periods", "period_id", "actuals / budgets / fx_rates / transactions / snapshots", "1 : N"),
            ("actuals", "actual_id", "transactions / balance_snapshots", "1 : N"),
            ("periods + currency", "composite key", "fx_rates", "Unique"),
            ("entity + period + business line", "composite grain", "actuals / budgets", "Unique"),
        ]
        st.markdown("### Referential relationships")
        st.dataframe(
            pd.DataFrame(relation_rows, columns=["Parent / key", "Key type", "Child tables", "Cardinality"]),
            use_container_width=True, hide_index=True,
        )
        st.markdown("### Dataset inventory")
        inventory = pd.DataFrame([
            {
                "Table": table_descriptions[name][0],
                "Technical name": name,
                "Layer": table_descriptions[name][1],
                "Records": len(tables[name]),
                "Columns": len(tables[name].columns),
            }
            for name in preferred_order
        ])
        st.dataframe(inventory, use_container_width=True, hide_index=True)
        with st.expander("Inspect monthly finance model", expanded=False):
            display_model = k.copy()
            for date_col in ["period_start_date", "period_end_date"]:
                display_model[date_col] = display_model[date_col].dt.strftime("%d.%m.%Y")
            st.dataframe(display_model, use_container_width=True, hide_index=True)
            st.download_button(
                "Download filtered finance model", display_model.to_csv(index=False),
                "insightra_filtered_finance_model.csv", "text/csv",
            )
        with st.expander("Inspect source tables", expanded=False):
            source_table = st.selectbox("Source table", preferred_order, key="model_source_table")
            st.dataframe(tables[source_table], use_container_width=True, hide_index=True)
            st.download_button(
                "Download selected source table", tables[source_table].to_csv(index=False),
                f"insightra_{source_table}.csv", "text/csv",
            )
    
    st.caption(
        "All figures are synthetic. Combined ratio = (claims incurred + acquisition costs + operating expenses) / "
        "insurance revenue in this prototype. Not a universal statutory or actuarial definition."
    )
        
    

with intelligence_workspace, st.container(border=True):
    st.markdown("""
    <div class="panel-heading"><div class="panel-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><circle cx="5" cy="6" r="2"/><circle cx="19" cy="6" r="2"/><circle cx="12" cy="18" r="2"/><path d="M7 7.5 10.5 16M17 7.5 13.5 16M7 6h10"/></svg></div><h3>03 · Intelligence</h3></div>
    <div class="panel-description">Apply statistical forecasting, scenario adjustments, Monte Carlo simulation and segmentation to assess potential portfolio outcomes and risk patterns.</div>
    """, unsafe_allow_html=True)
    intel_monthly = (
        k.groupby(["period_end_date"], as_index=False)
        .agg(revenue=("insurance_revenue_eur", "sum"),
             claims=("claims_incurred_eur", "sum"),
             acquisition=("acquisition_costs_eur", "sum"),
             opex=("operating_expenses_eur", "sum"),
             underwriting=("underwriting_result", "sum"))
        .sort_values("period_end_date")
    )
    intel_monthly["claims_ratio"] = intel_monthly["claims"] / intel_monthly["revenue"].replace(0, np.nan)
    intel_monthly["combined_ratio"] = (
        intel_monthly["claims"] + intel_monthly["acquisition"] + intel_monthly["opex"]
    ) / intel_monthly["revenue"].replace(0, np.nan)

    with st.expander("01 · Forecast & scenarios", expanded=True):
        st.markdown('<div class="intel-explainer">Uses historical monthly KPI observations and lagged values to estimate future performance. Select a target metric, forecast horizon and scenario adjustment to compare the projected path with reported results.</div>', unsafe_allow_html=True)
        forecast_metric = st.selectbox(
            "Target KPI", ["Revenue", "Claims ratio", "Combined ratio", "Underwriting result"],
            key="intel_forecast_metric",
        )
        forecast_horizon = st.select_slider("Forecast horizon", options=[3, 6, 9, 12], value=6, key="intel_horizon")
        scenario = st.selectbox("Scenario overlay", ["Base", "Upside", "Downside", "Claims shock"], key="intel_scenario")
        target_map = {
            "Revenue": "revenue", "Claims ratio": "claims_ratio",
            "Combined ratio": "combined_ratio", "Underwriting result": "underwriting",
        }
        target_col = target_map[forecast_metric]
        history = intel_monthly[["period_end_date", target_col]].dropna().copy()
        history["t"] = np.arange(len(history))
        history["month"] = history["period_end_date"].dt.month
        history["lag_1"] = history[target_col].shift(1)
        history["lag_2"] = history[target_col].shift(2)
        history["lag_3"] = history[target_col].shift(3)
        history["rolling_3"] = history[target_col].shift(1).rolling(3).mean()
        model_data = history.dropna()
        forecast_values = []
        validation_mae = None
        if len(model_data) >= 18:
            try:
                from sklearn.ensemble import RandomForestRegressor
                feature_cols = ["t", "month", "lag_1", "lag_2", "lag_3", "rolling_3"]
                split = max(12, len(model_data) - 6)
                train = model_data.iloc[:split]
                test = model_data.iloc[split:]
                rf = RandomForestRegressor(
                    n_estimators=180, max_depth=5, min_samples_leaf=2,
                    random_state=42, n_jobs=-1,
                )
                rf.fit(train[feature_cols], train[target_col])
                if not test.empty:
                    validation_mae = float(np.mean(np.abs(rf.predict(test[feature_cols]) - test[target_col])))
                refit = RandomForestRegressor(
                    n_estimators=180, max_depth=5, min_samples_leaf=2,
                    random_state=42, n_jobs=-1,
                )
                refit.fit(model_data[feature_cols], model_data[target_col])
                vals = history[target_col].dropna().tolist()
                last_date = pd.Timestamp(history["period_end_date"].max())
                for step in range(1, forecast_horizon + 1):
                    next_date = last_date + pd.offsets.MonthEnd(step)
                    row = pd.DataFrame([{
                        "t": len(history) + step - 1, "month": next_date.month,
                        "lag_1": vals[-1], "lag_2": vals[-2], "lag_3": vals[-3],
                        "rolling_3": float(np.mean(vals[-3:])),
                    }])
                    pred = float(refit.predict(row[feature_cols])[0])
                    vals.append(pred)
                    forecast_values.append(pred)
                if scenario == "Upside":
                    forecast_values = [v * (1.025 if target_col in ("revenue", "underwriting") else .985) for v in forecast_values]
                elif scenario == "Downside":
                    forecast_values = [v * (.975 if target_col in ("revenue", "underwriting") else 1.025) for v in forecast_values]
                elif scenario == "Claims shock":
                    forecast_values = [v * (1.06 if target_col in ("claims_ratio", "combined_ratio") else .97 if target_col == "underwriting" else 1.0) for v in forecast_values]
                forecast_dates = [pd.Timestamp(history["period_end_date"].max()) + pd.offsets.MonthEnd(i) for i in range(1, forecast_horizon + 1)]
                chart = go.Figure()
                chart.add_trace(go.Scatter(x=history["period_end_date"], y=history[target_col], name="Actual", line=dict(color="#8b8b8b", width=2)))
                chart.add_trace(go.Scatter(x=forecast_dates, y=forecast_values, name=scenario, line=dict(color="#16a34a", width=2, dash="dash")))
                chart.update_layout(
                    height=285, margin=dict(l=54,r=18,t=38,b=48),
                    paper_bgcolor="#101010", plot_bgcolor="#101010",
                    font=dict(color="#d5d5d5",size=12),
                    legend=dict(title="Series",orientation="h",y=1.16,x=0,
                                bgcolor="rgba(0,0,0,0)",font=dict(size=11)),
                    xaxis=dict(title="Reporting month",showgrid=False,showline=True,linecolor="#444",
                               tickformat="%b %y",automargin=True),
                    yaxis=dict(title=forecast_metric,showgrid=True,gridcolor="#292929",
                               zeroline=False,automargin=True),
                    hovermode="x unified",
                )
                chart.update_traces(hovertemplate="%{x|%b %Y}<br>%{fullData.name}: %{y:,.3f}<extra></extra>")
                st.plotly_chart(chart, use_container_width=True, config={"displayModeBar": False}, key="intel_forecast_plot")
                if validation_mae is not None:
                    st.metric("Chronological holdout MAE", f"{validation_mae:,.3f}")
                st.caption("Random Forest with lagged and rolling features. Holdout is chronological; recursive forecast is exploratory, not a calibrated prediction.")
            except ImportError:
                st.warning("Install scikit-learn to enable the Random Forest model.")
        else:
            st.info("At least 18 monthly observations are required for the Random Forest forecast.")
        st.caption("The scenario overlay is a transparent deterministic adjustment to the model output; it is not a separately trained stress model.")

    with st.expander("02 · Monte Carlo simulation", expanded=False):
        st.markdown('<div class="intel-explainer">Resamples historical monthly revenue growth and claims-ratio movements to generate a range of possible outcomes. The percentile values summarize the simulated distribution at the end of the selected horizon.</div>', unsafe_allow_html=True)
        paths = st.select_slider("Simulation paths", options=[250, 500, 1000, 2000], value=500, key="intel_paths")
        mc_horizon = st.select_slider("Simulation horizon (months)", options=[3, 6, 9, 12], value=6, key="intel_mc_horizon")
        shock = st.slider("Claims severity shock", min_value=0.0, max_value=20.0, value=5.0, step=0.5, key="intel_claims_shock")
        base_revenue = float(intel_monthly["revenue"].iloc[-1])
        growth = intel_monthly["revenue"].pct_change().replace([np.inf, -np.inf], np.nan).dropna()
        claim_changes = intel_monthly["claims_ratio"].diff().dropna()
        rng = np.random.default_rng(20261217)
        if len(growth) >= 8 and len(claim_changes) >= 8:
            revenue_paths = np.full((paths, mc_horizon), base_revenue, dtype=float)
            ratio_paths = np.full((paths, mc_horizon), float(intel_monthly["claims_ratio"].iloc[-1]), dtype=float)
            sampled_growth = rng.choice(growth.to_numpy(), size=(paths, mc_horizon), replace=True)
            sampled_claim = rng.choice(claim_changes.to_numpy(), size=(paths, mc_horizon), replace=True)
            for month_i in range(mc_horizon):
                revenue_paths[:, month_i] = (revenue_paths[:, month_i - 1] if month_i else base_revenue) * (1 + sampled_growth[:, month_i])
                prior_ratio = ratio_paths[:, month_i - 1] if month_i else float(intel_monthly["claims_ratio"].iloc[-1])
                ratio_paths[:, month_i] = np.clip(prior_ratio + sampled_claim[:, month_i] + shock / 100 / mc_horizon, .25, 1.5)
            combined_terminal = ratio_paths[:, -1]
            p10, p50, p90 = np.percentile(combined_terminal, [10, 50, 90])
            mc_cols = st.columns(3)
            mc_cols[0].metric("P10 claims ratio", f"{p10:.1%}")
            mc_cols[1].metric("Median", f"{p50:.1%}")
            mc_cols[2].metric("P90", f"{p90:.1%}")
            histogram_data = pd.DataFrame({"terminal_claims_ratio": combined_terminal})
            fig = px.histogram(
                histogram_data, x="terminal_claims_ratio", nbins=28,
                opacity=.88,
                color_discrete_sequence=["#16a34a"],
            )
            for q, label in [(p10,"P10"),(p50,"Median"),(p90,"P90")]:
                fig.add_vline(x=q,line_dash="dash" if label != "Median" else "solid",
                              line_color="#e5e5e5" if label == "Median" else "#8a8a8a",
                              annotation_text=f"{label} {q:.1%}",annotation_position="top")
            fig.update_layout(
                height=255,margin=dict(l=52,r=14,t=46,b=48),
                paper_bgcolor="#101010",plot_bgcolor="#101010",
                font=dict(color="#d5d5d5",size=12),
                showlegend=True,legend=dict(title="Distribution",orientation="h",y=1.18,x=0),
                xaxis=dict(title="Claims ratio at horizon end",tickformat=".0%",showgrid=True,gridcolor="#292929"),
                yaxis=dict(title="Simulation count",showgrid=True,gridcolor="#292929"),
                bargap=.08,
            )
            fig.update_traces(hovertemplate="Claims ratio: %{x:.1%}<br>Simulations: %{y}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="intel_mc_hist")
            st.caption(f"Empirical bootstrap from {len(growth)} historical monthly changes. Shock is distributed evenly over the selected horizon; percentiles are not confidence intervals.")
        else:
            st.info("Insufficient monthly observations for an empirical Monte Carlo simulation.")

    with st.expander("03 · Clustering", expanded=False):
        st.markdown('<div class="intel-explainer">Groups entity and business-line profiles by scale, claims ratio, combined ratio and operating-cost ratio. Features are standardized before K-means assigns comparable portfolio segments. The chart maps claims burden against total underwriting cost; each bubble is an entity / business-line pair, and bubble area represents revenue.</div>', unsafe_allow_html=True)
        clusters = st.select_slider("Number of clusters", options=[2, 3, 4, 5], value=3, key="intel_clusters")
        profile = filtered.groupby(["entity_name", "business_line_name"], as_index=False).agg(
            revenue=("insurance_revenue_eur", "sum"),
            claims=("claims_incurred_eur", "sum"),
            acquisition=("acquisition_costs_eur", "sum"),
            opex=("operating_expenses_eur", "sum"),
        )
        profile["claims_ratio"] = profile["claims"] / profile["revenue"].replace(0, np.nan)
        profile["combined_ratio"] = (profile["claims"] + profile["acquisition"] + profile["opex"]) / profile["revenue"].replace(0, np.nan)
        profile["opex_ratio"] = profile["opex"] / profile["revenue"].replace(0, np.nan)
        feature_cols = ["revenue", "claims_ratio", "combined_ratio", "opex_ratio"]
        profile = profile.replace([np.inf, -np.inf], np.nan).dropna(subset=feature_cols)
        if len(profile) >= clusters:
            try:
                from sklearn.cluster import KMeans
                from sklearn.preprocessing import StandardScaler
                scaled = StandardScaler().fit_transform(np.log1p(profile[["revenue"]]).join(profile[feature_cols[1:]]))
                km = KMeans(n_clusters=clusters, n_init=15, random_state=42)
                profile["cluster"] = km.fit_predict(scaled).astype(str)
                cluster_summary = profile.groupby("cluster", as_index=False).agg(
                    profiles=("entity_name", "size"),
                    avg_revenue=("revenue", "mean"),
                    avg_claims_ratio=("claims_ratio", "mean"),
                    avg_combined_ratio=("combined_ratio", "mean"),
                    avg_opex_ratio=("opex_ratio", "mean"),
                )
                overall_combined = float(profile["combined_ratio"].mean())
                overall_claims = float(profile["claims_ratio"].mean())
                overall_opex = float(profile["opex_ratio"].mean())

                def describe_cluster(row):
                    combined_gap = row["avg_combined_ratio"] - overall_combined
                    claims_gap = row["avg_claims_ratio"] - overall_claims
                    opex_gap = row["avg_opex_ratio"] - overall_opex
                    if combined_gap <= -0.04:
                        label = "Stronger underwriting"
                    elif claims_gap >= 0.04:
                        label = "Claims pressure"
                    elif opex_gap >= 0.015:
                        label = "Expense pressure"
                    elif combined_gap >= 0.04:
                        label = "Profitability pressure"
                    else:
                        label = "Portfolio midpoint"
                    return label

                cluster_summary["segment"] = cluster_summary.apply(describe_cluster, axis=1)
                label_map = dict(zip(cluster_summary["cluster"], cluster_summary["segment"]))
                profile["cluster_label"] = profile["cluster"].map(label_map)
                fig = px.scatter(
                    profile, x="claims_ratio", y="combined_ratio", color="cluster_label",
                    size="revenue", hover_name="entity_name",
                    hover_data={
                        "business_line_name": True, "revenue": ":,.0f",
                        "claims_ratio": ":.1%", "combined_ratio": ":.1%",
                        "opex_ratio": ":.1%", "cluster": False,
                    },
                    color_discrete_sequence=["#16a34a", "#d6a85b", "#6c9bcf", "#bb82b8", "#9a9a9a"],
                    size_max=38, category_orders={"cluster_label": cluster_summary["segment"].tolist()},
                )
                fig.add_hline(
                    y=1.0, line_dash="dot", line_color="#e5e5e5",
                    annotation_text="100% = break-even threshold",
                    annotation_position="top left",
                    annotation_font_color="#e5e5e5",
                )
                fig.add_annotation(
                    x=0.02, y=0.98, xref="paper", yref="paper",
                    text="Lower claims burden", showarrow=False,
                    font=dict(color="#9a9a9a", size=10), xanchor="left",
                )
                fig.add_annotation(
                    x=0.98, y=0.05, xref="paper", yref="paper",
                    text="Higher combined cost", showarrow=False,
                    font=dict(color="#9a9a9a", size=10), xanchor="right",
                )
                fig.update_layout(
                    title=dict(text="Claims burden vs. total underwriting cost", x=0, font=dict(size=14)),
                    height=365, margin=dict(l=62, r=18, t=62, b=62),
                    paper_bgcolor="#101010", plot_bgcolor="#101010",
                    font=dict(color="#d5d5d5", size=12),
                    legend=dict(title="Segment interpretation", orientation="h", y=1.20, x=0,
                                bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
                    xaxis=dict(title="Claims incurred / insurance revenue", tickformat=".0%",
                               showgrid=True, gridcolor="#292929", zeroline=False),
                    yaxis=dict(title="Claims + acquisition + operating costs / revenue",
                               tickformat=".0%", showgrid=True, gridcolor="#292929", zeroline=False),
                    hovermode="closest",
                )
                fig.update_traces(marker=dict(line=dict(width=1, color="#111")))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="intel_cluster_plot")
                cluster_summary["Avg. revenue"] = cluster_summary["avg_revenue"].map(lambda v: f"€{v:,.0f}")
                cluster_summary["Avg. claims ratio"] = cluster_summary["avg_claims_ratio"].map(lambda v: f"{v:.1%}")
                cluster_summary["Avg. combined ratio"] = cluster_summary["avg_combined_ratio"].map(lambda v: f"{v:.1%}")
                cluster_summary["Avg. operating expense ratio"] = cluster_summary["avg_opex_ratio"].map(lambda v: f"{v:.1%}")
                cluster_summary["Interpretation"] = cluster_summary["segment"].map({
                    "Stronger underwriting": "Below-average combined ratio; stronger underwriting margin.",
                    "Claims pressure": "Claims consume a larger share of revenue than the portfolio average.",
                    "Expense pressure": "Operating expenses consume a larger share of revenue than average.",
                    "Profitability pressure": "Above-average combined ratio; weaker underwriting economics.",
                    "Portfolio midpoint": "Close to the portfolio averages across the measured ratios.",
                })
                st.markdown("**Segment profile and interpretation**")
                st.dataframe(
                    cluster_summary[["segment", "profiles", "Avg. revenue", "Avg. claims ratio",
                                     "Avg. combined ratio", "Avg. operating expense ratio", "Interpretation"]],
                    use_container_width=True, hide_index=True,
                )
                st.caption(
                    "Read the vertical position against the 100% break-even line: below 100% indicates an underwriting profit before other items; above 100% indicates an underwriting loss. "
                    "Clusters are relative peer groups, not risk grades. K-means uses log revenue, claims ratio, combined ratio and operating-expense ratio after standardization."
                )
            except ImportError:
                st.warning("Install scikit-learn to enable K-means clustering.")
        else:
            st.info("Not enough distinct entity / business-line profiles for the selected number of clusters.")
