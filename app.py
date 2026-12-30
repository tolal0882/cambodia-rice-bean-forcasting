"""Cambodia Rice & Bean Price Forecasting — iOS Liquid Glass Streamlit Demo App."""

import numpy as np
import pandas as pd
import streamlit as st

from src.charts import (
    make_acf_pacf_chart,
    make_comparison_forecast_chart,
    make_comparison_history_charts,
    make_comparison_seasonal_chart,
    make_final_forecast_chart,
    make_history_trend_chart,
    make_market_map_chart,
    make_residual_diagnostics_chart,
    make_rolling_stability_chart,
    make_split_chart,
    make_test_chart,
    make_validation_chart,
    make_yearly_monthly_charts,
)
from src.data_utils import (
    TARGET_COMMODITIES,
    build_monthly_series,
    compute_descriptive_stats,
    format_executive_summary_markdown,
    get_best_default_market,
    get_commodity_coverage,
    get_data_quality_summary,
    get_dataset_schema,
    get_market_availability_table,
    load_dataset,
    pick_best_market_for_province,
)
from src.modeling import (
    compute_acf_pacf,
    run_adf_tests,
    run_full_modeling,
    run_rice_vs_beans_comparison,
)
from src.icons import svg_icon
from src.styles import (
    inject_glass_theme,
    render_callout,
    render_card_header,
    render_hero_header,
    render_kpi_card,
)

# Page configuration (must be the first Streamlit call)
st.set_page_config(
    page_title="Cambodia Rice & Bean Price Forecasting",
    page_icon="assets/favicon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load cached dataset safely
df = load_dataset("data/rice_beans_dataset.csv")
provinces = sorted(df["admin1"].dropna().unique().tolist())
commodities = [c for c in TARGET_COMMODITIES if c in df["commodity"].unique()]
raw_pricetypes = sorted(df["pricetype"].dropna().unique().tolist())
pricetypes = (["Wholesale"] if "Wholesale" in raw_pricetypes else []) + [p for p in raw_pricetypes if p != "Wholesale"]

# Navigation items: (full sidebar label, concise top-bar label, distinct Material icon)
NAV_ITEMS = [
    ("Overview & Quality", "Overview", ":material/home:"),
    ("Exploratory Analysis", "Explore", ":material/show_chart:"),
    ("Diagnostics (ADF / ACF)", "Diagnostics", ":material/monitoring:"),
    ("Modeling & Forecast", "Forecast", ":material/auto_graph:"),
    ("Rice vs. Beans Compare", "Compare", ":material/balance:"),
    ("Summary & Model Guide", "Guide", ":material/menu_book:"),
]
PAGES = [item[0] for item in NAV_ITEMS]

# Initialize smart complete-coverage defaults in session state
if "active_page" not in st.session_state or st.session_state["active_page"] not in PAGES:
    st.session_state["active_page"] = PAGES[0]
if "theme_mode" not in st.session_state or st.session_state["theme_mode"] not in ("Light Liquid Glass", "Dark Liquid Glass"):
    st.session_state["theme_mode"] = "Light Liquid Glass"
if "arima_mode" not in st.session_state:
    st.session_state["arima_mode"] = "Auto (Best Train AIC)"
if "selected_province" not in st.session_state or "selected_market" not in st.session_state:
    def_prov, def_mkt = get_best_default_market(df)
    st.session_state["selected_province"] = def_prov
    st.session_state["selected_market"] = def_mkt
if "selected_commodity" not in st.session_state:
    st.session_state["selected_commodity"] = commodities[0]
if "selected_pricetype" not in st.session_state:
    st.session_state["selected_pricetype"] = pricetypes[0]


def _set_page(page_name: str) -> None:
    st.session_state["active_page"] = page_name


def _toggle_theme() -> None:
    st.session_state["theme_mode"] = (
        "Dark Liquid Glass"
        if st.session_state["theme_mode"] == "Light Liquid Glass"
        else "Light Liquid Glass"
    )


def _set_arima_mode(mode_name: str) -> None:
    st.session_state["arima_mode"] = mode_name


def _on_province_change() -> None:
    """Auto-select the best-covered market whenever the user picks a new Province."""
    st.session_state["selected_market"] = pick_best_market_for_province(
        df,
        st.session_state["selected_province"],
        st.session_state["selected_commodity"],
        st.session_state["selected_pricetype"],
    )


# ------------------------------------------------------------------
# SIDEBAR: Brand, Glass Theme, Distinct-Icon Navigation, Data & Model Controls
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"""
        <div class="glass-brand">
            <div class="glass-brand-row">
                <div class="glass-brand-icon">{svg_icon("grain", size=19, stroke_width=1.8)}</div>
                <div>
                    <div class="glass-brand-title">Rice &amp; Beans TSA</div>
                    <div class="glass-brand-sub">Cambodia Market Forecasting</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='sidebar-section-label'>Appearance</div>", unsafe_allow_html=True)
    theme_mode = st.selectbox(
        "Glass Theme",
        options=["Light Liquid Glass", "Dark Liquid Glass"],
        label_visibility="collapsed",
        key="theme_mode",
    )

    st.markdown("<div class='sidebar-section-label'>Navigation</div>", unsafe_allow_html=True)
    for i, (full_name, _short, ic) in enumerate(NAV_ITEMS):
        st.button(
            full_name,
            icon=ic,
            key=f"side_nav_{i}",
            type="primary" if st.session_state["active_page"] == full_name else "secondary",
            on_click=_set_page,
            args=(full_name,),
            width="stretch",
        )
    active_page = st.session_state["active_page"]

    st.markdown("---")
    st.markdown("<div class='sidebar-section-label'>Data Selection</div>", unsafe_allow_html=True)

    selected_province = st.selectbox(
        "Province",
        options=provinces,
        key="selected_province",
        on_change=_on_province_change,
    )

    prov_markets = sorted(df.loc[df["admin1"] == selected_province, "market"].dropna().unique().tolist())
    if st.session_state["selected_market"] not in prov_markets:
        st.session_state["selected_market"] = pick_best_market_for_province(
            df,
            selected_province,
            st.session_state["selected_commodity"],
            st.session_state["selected_pricetype"],
        )

    selected_market = st.selectbox(
        "Market",
        options=prov_markets,
        key="selected_market",
    )

    selected_commodity = st.selectbox(
        "Commodity",
        options=commodities,
        key="selected_commodity",
    )

    selected_pricetype = st.selectbox(
        "Price Type",
        options=pricetypes,
        key="selected_pricetype",
    )

    st.markdown("---")
    st.markdown("<div class='sidebar-section-label'>Model Parameters</div>", unsafe_allow_html=True)

    horizon = st.slider(
        "Forecast Horizon (Months)",
        min_value=1,
        max_value=6,
        value=3,
        step=1,
        key="horizon",
    )

    st.markdown("<div class='sidebar-section-label'>ARIMA Selection Mode</div>", unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    arima_mode = st.session_state["arima_mode"]
    m1.button(
        "Auto AIC",
        icon=":material/auto_awesome:",
        key="arima_auto_btn",
        type="primary" if arima_mode == "Auto (Best Train AIC)" else "secondary",
        on_click=_set_arima_mode,
        args=("Auto (Best Train AIC)",),
        width="stretch",
    )
    m2.button(
        "Manual",
        icon=":material/tune:",
        key="arima_manual_btn",
        type="primary" if arima_mode == "Manual (p, d, q)" else "secondary",
        on_click=_set_arima_mode,
        args=("Manual (p, d, q)",),
        width="stretch",
    )

    if arima_mode == "Manual (p, d, q)":
        c_p, c_d, c_q = st.columns(3)
        p_val = c_p.slider("p", 0, 3, 1, key="manual_p")
        d_val = c_d.slider("d", 0, 2, 1, key="manual_d")
        q_val = c_q.slider("q", 0, 3, 1, key="manual_q")
        manual_order = (p_val, d_val, q_val)
    else:
        manual_order = (1, 1, 1)

    p_ci, p_ma = st.columns(2)
    ci_pct = p_ci.selectbox("Confidence", options=[95, 90], index=0, key="ci_pct")
    ma_window = p_ma.selectbox("MA Window", options=[12, 6], index=0, key="ma_window")
    ci_level = ci_pct / 100.0

# Inject calm macOS Liquid Glass theme
inject_glass_theme(theme_mode)

# ------------------------------------------------------------------
# FLOATING TOP NAVIGATION BAR (macOS Liquid Glass Capsule)
# ------------------------------------------------------------------
with st.container(border=True, key="liquid_topbar"):
    tb_cols = st.columns([1.45, 0.98, 0.88, 1.12, 0.95, 0.92, 0.82, 0.42])
    with tb_cols[0]:
        st.markdown(
            f"<div class='topbar-brand'>{svg_icon('grain', size=17, stroke_width=1.9)}<span>Rice &amp; Beans TSA</span></div>",
            unsafe_allow_html=True,
        )
    for i, (full_name, short_name, ic) in enumerate(NAV_ITEMS):
        with tb_cols[i + 1]:
            st.button(
                short_name,
                icon=ic,
                key=f"top_nav_{i}",
                type="primary" if active_page == full_name else "secondary",
                on_click=_set_page,
                args=(full_name,),
                width="stretch",
            )
    with tb_cols[7]:
        theme_icon = ":material/dark_mode:" if theme_mode == "Light Liquid Glass" else ":material/light_mode:"
        st.button(
            "",
            icon=theme_icon,
            key="top_theme_toggle",
            type="secondary",
            help="Toggle Light / Dark Liquid Glass",
            on_click=_toggle_theme,
            width="stretch",
        )

# Prepare active selection and NaN-preserving monthly series
series_label = f"{selected_commodity} · {selected_pricetype} ({selected_market}, {selected_province})"
sub_df = df[
    (df["admin1"] == selected_province)
    & (df["market"] == selected_market)
    & (df["commodity"] == selected_commodity)
    & (df["pricetype"] == selected_pricetype)
].copy()
prep = build_monthly_series(sub_df, series_label)

# Shared Hero Glass Header
status_badge = (
    ("check_circle", f"{len(prep['ts_observed'])} observed mo", True)
    if prep["ready"]
    else ("alert_circle", "No records for this selection", False)
)
render_hero_header(
    title="Comparative Time Series Analysis of Rice & Bean Prices in Cambodia",
    subtitle="Interactive forecasting dashboard using classical Time Series Analysis (Naive Baseline vs. ARIMA) on real monthly market prices.",
    badges=[
        ("pin", f"{selected_market}, {selected_province}", False),
        ("sprout", selected_commodity, False),
        ("tag", f"{selected_pricetype} · KHR/KG", False),
        ("calendar", f"Horizon: {horizon} mo", True),
        status_badge,
    ],
)

# ------------------------------------------------------------------
# PAGE 1: Overview & Data Quality
# ------------------------------------------------------------------
if active_page == PAGES[0]:
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Total Dataset Rows", f"{len(df):,}", "2003–2026 monthly records", "#0ea5e9")
    with k2:
        render_kpi_card("Provinces / Markets", f"{df['admin1'].nunique()} / {df['market'].nunique()}", "Across Cambodia", "#10b981")
    with k3:
        render_kpi_card("Target Commodities", str(len(commodities)), "Rice, Yardlong & Mung Beans", "#f59e0b")
    with k4:
        render_kpi_card("Missing Raw Values", f"{int(df.isna().sum().sum()):,}", "0 duplicates · KG · KHR", "#8b5cf6")

    st.write("")
    left, right = st.columns([1.25, 1.0])
    with left:
        with st.container(border=True):
            render_card_header(
                "Market Coverage Map",
                "Highlights all Cambodia markets carrying the selected commodity & price type.",
            )
            fig_map = make_market_map_chart(df, selected_commodity, selected_pricetype, selected_market, theme_mode)
            st.plotly_chart(fig_map, width="stretch", theme=None)

    with right:
        with st.container(border=True):
            render_card_header("Full Dataset Quality Checks", "Verified directly from rice_beans_dataset.csv")
            st.dataframe(get_data_quality_summary(df), width="stretch", hide_index=True, height=380)

    coverage_df, dist_df, max_possible = get_commodity_coverage(df)
    c1, c2 = st.columns([1.6, 0.8])
    with c1:
        with st.container(border=True):
            render_card_header(
                "Target Commodities Coverage Summary",
                "Wholesale and Retail are kept strictly separate throughout the analysis.",
            )
            st.dataframe(coverage_df, width="stretch", hide_index=True)
    with c2:
        with st.container(border=True):
            render_card_header("Series per Market", f"Out of {max_possible} possible series")
            st.dataframe(dist_df, width="stretch", hide_index=True)

    with st.container(border=True):
        render_card_header("Active Selection — Data Preparation Summary", series_label)
        if not prep["ready"]:
            avail = get_market_availability_table(df, selected_province, selected_market)
            render_callout(
                "No observations for this exact combination",
                "Try another Market, Commodity, or Price Type in the sidebar.",
                tone="warn",
            )
            if not avail.empty:
                st.dataframe(avail, width="stretch", hide_index=True)
        else:
            st.dataframe(prep["prep_summary_df"], width="stretch", hide_index=True)
            if prep["missing_months"]:
                render_callout(
                    f"Missing Survey Months Preserved as NaN ({len(prep['missing_months'])} months)",
                    "We never invent artificial prices. Missing months stay as <code>NaN</code>: "
                    f"<code>{', '.join(prep['missing_months'][:24])}{' ...' if len(prep['missing_months']) > 24 else ''}</code>. "
                    "ARIMA handles <code>NaN</code> natively via its Kalman state-space filter, and MAE/RMSE use only real observed months.",
                    tone="info",
                )
            else:
                render_callout("Complete Monthly Calendar", "No missing months exist in the selected series span.", tone="success")

    with st.container(border=True):
        render_card_header(
            "Dataset Schema & Raw Records Explorer",
            "Inspect column types and raw CSV rows directly inside the app (no notebook required).",
        )
        tab_schema, tab_raw = st.tabs(["Column Schema", "Raw Records Preview (Selected Series)"])
        with tab_schema:
            st.dataframe(get_dataset_schema(df), width="stretch", hide_index=True)
        with tab_raw:
            if sub_df.empty:
                st.info("No raw records match the active selection. Pick another Market, Commodity, or Price Type.")
            else:
                preview_cols = ["date", "admin1", "market", "commodity", "pricetype", "unit", "currency", "price", "usdprice", "priceflag"]
                preview_df = sub_df[preview_cols].sort_values("date", ascending=False).copy()
                preview_df["date"] = preview_df["date"].dt.strftime("%Y-%m-%d")
                st.dataframe(preview_df, width="stretch", hide_index=True, height=280)

    with st.container(border=True):
        render_card_header(
            "Project Scope & Key Terms",
            "Plain-language guide to the Cambodian rice and bean forecasting study.",
        )
        sc1, sc2 = st.columns(2)
        with sc1:
            render_callout(
                "Research Purpose & Scope",
                "• <b>Target Commodities:</b> Storable staples (<code>Rice (mixed, low quality)</code>, <code>Bean (mung, dry)</code>) and fresh produce (<code>Beans (yardlong, green)</code>).<br>"
                "• <b>Unit &amp; Currency:</b> Cambodian Riel (<code>KHR</code>) per kilogram (<code>KG</code>), recorded monthly.<br>"
                "• <b>Strict Separation:</b> <code>Wholesale</code> and <code>Retail</code> prices are always analyzed separately.<br>"
                "• <b>Standalone App:</b> Runs directly on <code>data/rice_beans_dataset.csv</code> via Python modules in <code>src/</code> (the companion notebook is kept untouched for academic reference).",
                tone="info",
            )
        with sc2:
            render_callout(
                "Key Time Series Terms",
                "• <b>Time Series:</b> Sequential monthly market prices observed over time.<br>"
                "• <b>Wholesale vs. Retail:</b> Wholesale reflects bulk trading; retail reflects everyday consumer prices.<br>"
                "• <b>Forecast Horizon (h):</b> How many months ahead we predict (default <code>h = 3</code>, adjustable <code>1–6</code> in the sidebar).<br>"
                "• <b>NaN-Preserving Timeline:</b> Missing survey months stay blank as <code>NaN</code> rather than inventing fake prices.",
                tone="success",
            )

# ------------------------------------------------------------------
# PAGE 2: Exploratory Analysis
# ------------------------------------------------------------------
elif active_page == PAGES[1]:
    if not prep["ready"]:
        render_callout(
            "No data available for Exploratory Analysis",
            "Please select a Market, Commodity, and Price Type with historical records in the sidebar.",
            tone="warn",
        )
        avail = get_market_availability_table(df, selected_province, selected_market)
        if not avail.empty:
            with st.container(border=True):
                render_card_header("Available Series in This Market")
                st.dataframe(avail, width="stretch", hide_index=True)
    else:
        ts_m = prep["ts_monthly"]
        ts_obs = prep["ts_observed"]
        stats = compute_descriptive_stats(ts_obs)

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Mean Price", f"{stats['mean']:,.0f} KHR", f"Median: {stats['median']:,.0f} KHR/KG", "#0ea5e9")
        with k2:
            render_kpi_card("Lowest Observed", f"{stats['min']:,.0f} KHR", f"in {stats['min_date']}", "#10b981")
        with k3:
            render_kpi_card("Highest Observed", f"{stats['max']:,.0f} KHR", f"in {stats['max_date']}", "#f59e0b")
        with k4:
            render_kpi_card("Volatility (CV)", f"{stats['cv_pct']:.1f}%", f"Std Dev: {stats['std']:,.0f} KHR/KG", "#e11d48")

        st.write("")
        with st.container(border=True):
            render_card_header(
                "Historical Monthly Price Trend",
                f"Interactive chart with {ma_window}-month moving average. Missing months appear as honest gaps.",
            )
            fig_hist = make_history_trend_chart(ts_m, ma_window, series_label, theme_mode)
            st.plotly_chart(fig_hist, width="stretch", theme=None)

        num_years = ts_obs.index.year.nunique()
        if len(ts_obs) >= 24 and num_years >= 2:
            fig_y, fig_m = make_yearly_monthly_charts(ts_obs, stats["mean"], theme_mode)
            col_l, col_r = st.columns(2)
            with col_l:
                with st.container(border=True):
                    render_card_header("Yearly Average Trend", "Shows multi-year price level shifts.")
                    st.plotly_chart(fig_y, width="stretch", theme=None)
            with col_r:
                with st.container(border=True):
                    render_card_header("Calendar-Month Seasonality", "Average price per month vs. overall mean.")
                    st.plotly_chart(fig_m, width="stretch", theme=None)

            monthly_avg = ts_obs.groupby(ts_obs.index.month).mean()
            month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            hi_m = month_names[int(monthly_avg.idxmax()) - 1]
            lo_m = month_names[int(monthly_avg.idxmin()) - 1]
            render_callout(
                "Key Exploratory Insights",
                f"• Prices averaged <b>{stats['mean']:,.0f} KHR/KG</b>, ranging from <b>{stats['min']:,.0f}</b> ({stats['min_date']}) "
                f"to <b>{stats['max']:,.0f}</b> ({stats['max_date']}).<br>"
                f"• Relative volatility (CV) is <b>{stats['cv_pct']:.1f}%</b> (std dev: <b>{stats['std']:,.0f} KHR/KG</b>).<br>"
                f"• Historically, prices peak in <b>{hi_m}</b> ({monthly_avg.max():,.0f} KHR/KG) and dip lowest in "
                f"<b>{lo_m}</b> ({monthly_avg.min():,.0f} KHR/KG).",
                tone="success",
            )
        else:
            render_callout(
                "Seasonal charts skipped",
                "At least 24 observed months spanning 2+ years are needed to display yearly and monthly seasonal profiles.",
                tone="info",
            )

        with st.container(border=True):
            render_card_header("Descriptive Statistics Table", "Calculated strictly on observed months.")
            st.dataframe(stats["stats_df"], width="stretch", hide_index=True)

# ------------------------------------------------------------------
# PAGE 3: Time Series Diagnostics (ADF / Rolling / ACF / PACF)
# ------------------------------------------------------------------
elif active_page == PAGES[2]:
    if not prep["ready"] or len(prep["ts_observed"]) < 12:
        render_callout(
            "Insufficient observations for diagnostics",
            "At least 12 observed months are required to run the ADF stationarity test, ACF, and PACF.",
            tone="warn",
        )
    else:
        ts_m = prep["ts_monthly"]
        ts_obs = prep["ts_observed"]
        ts_diff1 = ts_m.diff().dropna()

        adf_df, p_orig, p_d1 = run_adf_tests(ts_m, ts_obs)

        k1, k2, k3 = st.columns(3)
        with k1:
            st_lbl = "Stationary" if (p_orig is not None and p_orig < 0.05) else "Non-Stationary"
            render_kpi_card("Original Series (d = 0)", st_lbl, f"ADF p-value: {p_orig:.4f}" if p_orig is not None else "N/A", "#10b981" if st_lbl == "Stationary" else "#f59e0b")
        with k2:
            d1_lbl = "Stationary" if (p_d1 is not None and p_d1 < 0.05) else ("Non-Stationary" if p_d1 is not None else "N/A")
            render_kpi_card("First Difference (d = 1)", d1_lbl, f"ADF p-value: {p_d1:.4f}" if p_d1 is not None else "Need ≥10 diffs", "#0ea5e9")
        with k3:
            rec_d = "d = 0" if (p_orig is not None and p_orig < 0.05) else "d = 1"
            render_kpi_card("Suggested Differencing", rec_d, "Final d uses Train set only", "#8b5cf6")

        st.write("")
        with st.container(border=True):
            render_card_header("Augmented Dickey-Fuller (ADF) Stationarity Test", "Null hypothesis (H₀): series is non-stationary. Reject H₀ when p < 0.05.")
            st.dataframe(adf_df, width="stretch", hide_index=True)

        if len(ts_obs) >= 18:
            with st.container(border=True):
                render_card_header("Rolling Mean & Volatility Check", "A shifting mean or widening spread signals non-stationarity.")
                fig_roll = make_rolling_stability_chart(ts_m, series_label, theme_mode)
                st.plotly_chart(fig_roll, width="stretch", theme=None)

        acf_orig, pacf_orig = compute_acf_pacf(ts_obs, max_lags=20)
        if acf_orig and pacf_orig:
            with st.container(border=True):
                render_card_header("ACF & PACF — Original Series", "Slow ACF decay suggests trend/persistence; PACF spikes help guide AR order p.")
                st.plotly_chart(make_acf_pacf_chart(acf_orig, pacf_orig, "Original Series", theme_mode), width="stretch", theme=None)

        if len(ts_diff1) >= 10:
            acf_d1, pacf_d1 = compute_acf_pacf(ts_diff1, max_lags=20)
            if acf_d1 and pacf_d1:
                with st.container(border=True):
                    render_card_header("ACF & PACF — First Differenced Series (d = 1)", "Helps identify MA order q and AR order p after removing trend.")
                    st.plotly_chart(make_acf_pacf_chart(acf_d1, pacf_d1, "First Difference (d = 1)", theme_mode), width="stretch", theme=None)

        render_callout(
            "Leak-Free Modeling Note",
            "These plots inspect the full selected series to build intuition. When fitting ARIMA on the <b>Modeling &amp; Forecast</b> page, "
            "differencing order <code>d</code> and candidate <code>(p, d, q)</code> orders are chosen <b>strictly from the Training set</b>.",
            tone="info",
        )

# ------------------------------------------------------------------
# PAGE 4: Modeling & Forecast
# ------------------------------------------------------------------
elif active_page == PAGES[3]:
    if not prep["ready"]:
        render_callout(
            "No data available for modeling",
            "Select a valid Market, Commodity, and Price Type in the sidebar first.",
            tone="warn",
        )
    else:
        with st.spinner("Running leak-free time series modeling..."):
            res = run_full_modeling(
                prep["ts_monthly"],
                horizon=horizon,
                arima_mode=arima_mode,
                manual_order=manual_order,
                ci_level=ci_level,
            )

        if not res["ready"]:
            render_callout("Modeling skipped safely", res["reason"], tone="warn")
        else:
            # Top KPI Summary
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                render_kpi_card("Winning Model", res["selected_model_name"], f"Mode: {'Auto AIC' if 'Auto' in arima_mode else 'Manual'}", "#10b981")
            with k2:
                render_kpi_card("Val RMSE (Win)", f"{min(res['naive_rmse'], res['arima_rmse']) if np.isfinite(res['arima_rmse']) else res['naive_rmse']:,.1f}", f"Naive: {res['naive_rmse']:,.1f} | ARIMA: {res['arima_rmse']:,.1f}", "#0ea5e9")
            with k3:
                render_kpi_card("Test RMSE (1x)", f"{res['test_rmse']:,.1f} KHR", f"MAE: {res['test_mae']:,.1f} ({res['n_test_obs']} obs)", "#f59e0b")
            with k4:
                fc_avg = float(res["fc_mean"].mean())
                chg = ((fc_avg - res["last_obs"]) / res["last_obs"] * 100.0) if res["last_obs"] else 0.0
                render_kpi_card(f"{horizon}-Mo Avg Forecast", f"{fc_avg:,.0f} KHR", f"{chg:+.1f}% vs last ({res['last_obs']:,.0f})", "#e11d48")

            st.write("")
            # Final Forecast Card (front and center for demo)
            with st.container(border=True):
                render_card_header(
                    f"Final {horizon}-Month Estimated Market Price Forecast",
                    f"Refit on all historical data using {res['selected_model_name']} with {res['ci_pct']}% confidence interval (when ARIMA wins).",
                )
                st.plotly_chart(
                    make_final_forecast_chart(
                        res["ts_monthly"], res["fc_mean"], res["fc_lower"], res["fc_upper"],
                        res["selected_model_name"], res["ci_pct"], series_label, theme_mode,
                    ),
                    width="stretch",
                    theme=None,
                )
                fc_col1, fc_col2 = st.columns([1.4, 0.9])
                with fc_col1:
                    st.dataframe(res["forecast_df"], width="stretch", hide_index=True)
                with fc_col2:
                    last6 = res["ts_observed"].tail(6).to_frame(name="Observed (KHR/KG)")
                    last6.index = last6.index.strftime("%Y-%m")
                    last6 = last6.reset_index().rename(columns={"index": "Month"})
                    last6.columns = ["Month", "Last 6 Observed (KHR/KG)"]
                    st.dataframe(last6, width="stretch", hide_index=True)

                csv_bytes = res["forecast_df"].to_csv(index=False).encode("utf-8")
                safe_name = f"forecast_{selected_market}_{selected_commodity}_{selected_pricetype}.csv".replace(" ", "_").replace(",", "").replace("(", "").replace(")", "")
                st.download_button(
                    label="Download Forecast Table (CSV)",
                    icon=":material/download:",
                    data=csv_bytes,
                    file_name=safe_name,
                    mime="text/csv",
                    width="stretch",
                )

            # Train / Validation / Test Split Card
            with st.container(border=True):
                render_card_header("Chronological Train / Validation / Test Split", "Strictly ordered in time — no shuffling, Test set held back until after selection.")
                st.plotly_chart(
                    make_split_chart(res["train_series"], res["val_series"], res["test_series"], horizon, series_label, theme_mode),
                    width="stretch",
                    theme=None,
                )
                st.dataframe(res["split_df"], width="stretch", hide_index=True)

            # ARIMA Candidate Selection & Residual Diagnostics
            col_a, col_b = st.columns([1.0, 1.0])
            with col_a:
                with st.container(border=True):
                    render_card_header(
                        f"ARIMA Candidate Ranking — Train Set Only (d = {res['d_order']})",
                        f"Train ADF p-value (d=0): {res['train_adf_p']:.4f} · Selected: ARIMA{res['best_order']} (AIC {res['best_aic']:.2f})",
                    )
                    st.dataframe(res["candidates_df"], width="stretch", hide_index=True)
            with col_b:
                with st.container(border=True):
                    render_card_header("Validation Model Metrics (Lower is Better)", "RMSE primary criterion, MAE tie-breaker.")
                    st.dataframe(res["val_metrics_df"], width="stretch", hide_index=True)
                    render_callout(f"Winner: {res['selected_model_name']}", res["winner_reason"], tone="success")

            with st.container(border=True):
                lb_note = (
                    "p > 0.05 → Residuals resemble white noise (adequate fit)."
                    if res["lb_pval"] > 0.05
                    else "p ≤ 0.05 → Some autocorrelation remains in residuals (note as a limitation)."
                )
                render_card_header(
                    f"Residual Diagnostics — ARIMA{res['best_order']}",
                    f"Mean: {res['resid_mean']:.2f} · Std: {res['resid_std']:.2f} · Ljung-Box (lag={res['lb_lag']}): Stat={res['lb_stat']:.3f}, p={res['lb_pval']:.4f} ({lb_note})",
                )
                st.plotly_chart(
                    make_residual_diagnostics_chart(res["resid"], res["resid_acf"], res["best_order"], theme_mode),
                    width="stretch",
                    theme=None,
                )

            # Validation & Reserved Test Set Comparisons
            v_col, t_col = st.columns(2)
            with v_col:
                with st.container(border=True):
                    render_card_header("Validation Forecast Comparison", "Blockwise h-month-ahead predictions.")
                    st.plotly_chart(
                        make_validation_chart(
                            res["train_series"], res["val_series"], res["val_naive"], res["val_arima"],
                            res["best_order"], series_label, theme_mode,
                        ),
                        width="stretch",
                        theme=None,
                    )
                    st.dataframe(res["val_comparison_df"], width="stretch", hide_index=True)
            with t_col:
                with st.container(border=True):
                    render_card_header(f"Reserved Test Set Evaluation ({res['selected_model_name']})", "Evaluated strictly once after model selection.")
                    st.plotly_chart(
                        make_test_chart(
                            res["ts_monthly"], res["test_start_idx"], res["test_series"], res["test_pred"],
                            res["selected_model_name"], series_label, theme_mode,
                        ),
                        width="stretch",
                        theme=None,
                    )
                    st.dataframe(res["test_results_df"], width="stretch", hide_index=True)

            # Farmer Insights & Academic Disclaimer
            render_callout(
                "Farmer Guidance & Important Disclaimer",
                "• <b>Practical Value:</b> For storable crops (rice &amp; dry mung beans), short-term forecasts help weigh immediate selling vs. brief storage. "
                "For perishable yardlong green beans, seasonal peaks guide planting timing.<br>"
                "• <b>Disclaimer:</b> These values are statistical estimates of <b>market prices</b> (wholesale/retail) from historical data—not guaranteed future prices "
                "and not direct farm-gate prices. External shocks (weather, fuel, fertilizer, border trade) cannot be captured by univariate ARIMA alone.",
                tone="warn",
            )

# ------------------------------------------------------------------
# PAGE 5: Rice vs. Beans Side-by-Side Comparison
# ------------------------------------------------------------------
elif active_page == PAGES[4]:
    with st.spinner("Comparing all rice and bean commodities..."):
        comp = run_rice_vs_beans_comparison(
            df, selected_province, selected_market, selected_pricetype,
            horizon=horizon, ci_level=ci_level,
        )

    if comp["use_fallback"]:
        suggest_str = ", ".join(comp["suggested_markets"]) if comp["suggested_markets"] else "another market"
        render_callout(
            f"Automatic Fallback Active — {comp['scope_label']}",
            f"<b>{selected_market}, {selected_province} ({selected_pricetype})</b> is missing: "
            f"<code>{', '.join(comp['missing_in_market'])}</code>. Showing Cambodia-wide monthly median prices instead.<br>"
            f"Complete 3-commodity markets to try: <b>{suggest_str}</b>.",
            tone="warn",
        )

    sdf = comp["summary_df"]
    if not sdf.empty:
        hi_price = sdf.loc[sdf["Mean (KHR/KG)"].idxmax()]
        lo_price = sdf.loc[sdf["Mean (KHR/KG)"].idxmin()]
        hi_vol = sdf.loc[sdf["CV (%)"].idxmax()]
        lo_vol = sdf.loc[sdf["CV (%)"].idxmin()]

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Highest Avg Price", f"{hi_price['Mean (KHR/KG)']:,.0f} KHR", hi_price["Commodity"], "#f59e0b")
        with k2:
            render_kpi_card("Lowest Avg Price", f"{lo_price['Mean (KHR/KG)']:,.0f} KHR", lo_price["Commodity"], "#0ea5e9")
        with k3:
            render_kpi_card("Most Volatile (CV)", f"{hi_vol['CV (%)']:.1f}%", hi_vol["Commodity"], "#e11d48")
        with k4:
            render_kpi_card("Most Stable (CV)", f"{lo_vol['CV (%)']:.1f}%", lo_vol["Commodity"], "#10b981")

    st.write("")
    with st.container(border=True):
        render_card_header(
            f"Side-by-Side Comparison Summary — {comp['scope_label']}",
            "Same leak-free Naive vs. ARIMA pipeline applied independently to every commodity.",
        )
        st.dataframe(sdf, width="stretch", hide_index=True)

    fig_raw, fig_idx = make_comparison_history_charts(comp["comp_results"], comp["scope_label"], theme_mode)
    col_l, col_r = st.columns(2)
    with col_l:
        with st.container(border=True):
            render_card_header("Historical Price Levels", "Direct comparison in KHR / KG.")
            st.plotly_chart(fig_raw, width="stretch", theme=None)
    with col_r:
        with st.container(border=True):
            render_card_header("Normalized Price Index", "Rebased so each commodity's historical mean = 100.")
            st.plotly_chart(fig_idx, width="stretch", theme=None)

    with st.container(border=True):
        render_card_header("Seasonal Pattern Comparison (Jan–Dec)", "Highlights why fresh yardlong green beans fluctuate more sharply than storable grains/dry beans.")
        st.plotly_chart(make_comparison_seasonal_chart(comp["comp_results"], comp["scope_label"], theme_mode), width="stretch", theme=None)

    fig_comp_fc = make_comparison_forecast_chart(comp["comp_results"], comp["scope_label"], ci_pct, theme_mode)
    if fig_comp_fc is not None:
        with st.container(border=True):
            render_card_header(f"Side-by-Side {horizon}-Month Forecasts", "Each panel uses the commodity's own winning model.")
            st.plotly_chart(fig_comp_fc, width="stretch", theme=None)
            if not comp["combined_fc_df"].empty:
                st.dataframe(comp["combined_fc_df"], width="stretch", hide_index=True)
                comp_csv = comp["combined_fc_df"].to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download Rice vs. Beans Forecast Comparison (CSV)",
                    icon=":material/download:",
                    data=comp_csv,
                    file_name=f"rice_vs_beans_forecast_{selected_pricetype.lower()}.csv",
                    mime="text/csv",
                    width="stretch",
                )

# ------------------------------------------------------------------
# PAGE 6: Executive Summary & Model Guide (Teacher Q&A Ready)
# ------------------------------------------------------------------
elif active_page == PAGES[5]:
    with st.container(border=True):
        render_card_header(
            "Live 8-Point Executive Summary",
            f"Presentation-ready summary for {series_label}",
        )
        if not prep["ready"]:
            render_callout(
                "Executive Summary Unavailable",
                "Please select a Market, Commodity, and Price Type with historical records in the sidebar.",
                tone="warn",
            )
        else:
            stats = compute_descriptive_stats(prep["ts_observed"])
            with st.spinner("Generating live executive summary..."):
                model_res = run_full_modeling(
                    prep["ts_monthly"],
                    horizon=horizon,
                    arima_mode=arima_mode,
                    manual_order=manual_order,
                    ci_level=ci_level,
                )

            if not model_res["ready"]:
                render_callout("Modeling skipped safely", model_res["reason"], tone="warn")
            else:
                summary_md = format_executive_summary_markdown(series_label, prep, stats, model_res, horizon)
                st.markdown(summary_md)
                safe_md_name = (
                    f"executive_summary_{selected_market}_{selected_commodity}_{selected_pricetype}.md"
                    .replace(" ", "_").replace(",", "").replace("(", "").replace(")", "")
                )
                st.download_button(
                    label="Download Executive Summary (.md)",
                    icon=":material/download:",
                    data=summary_md.encode("utf-8"),
                    file_name=safe_md_name,
                    mime="text/markdown",
                    width="stretch",
                )

    st.write("")
    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            render_card_header(
                "Model Guide: Naive Baseline vs. ARIMA(p, d, q)",
                "Quick reference for explaining the models during your presentation.",
            )
            render_callout(
                "Model 1 — Naive Baseline",
                "Forecasts that future monthly prices equal the <b>most recent observed price</b>. "
                "It provides an honest benchmark: any statistical model should beat (or be compared fairly against) it.",
                tone="info",
            )
            render_callout(
                "Model 2 — ARIMA(p, d, q)",
                "• <b>p (AR — AutoRegressive):</b> Number of past monthly price lags used to predict today's price.<br>"
                "• <b>d (I — Integrated / Differencing):</b> Number of differences applied to achieve stationarity (guided by the Training ADF test).<br>"
                "• <b>q (MA — Moving Average):</b> Number of past forecast errors included.<br>"
                "• <b>AIC Selection:</b> In <i>Auto</i> mode, candidates across <code>p ∈ {0,1,2}</code>, <code>q ∈ {0,1,2}</code> are ranked by <b>Training AIC</b> (lower = better fit vs. simplicity).<br>"
                "• <b>Missing Months:</b> <code>statsmodels</code> fits ARIMA with a <b>state-space Kalman filter</b>, handling <code>NaN</code> months natively.",
                tone="success",
            )
    with g2:
        with st.container(border=True):
            render_card_header(
                "Zero-Leakage Evaluation Protocol",
                "Why our validation and test accuracy numbers are trustworthy.",
            )
            render_callout(
                "Chronological Split & Blockwise Forecasting",
                "• <b>Never Shuffled:</b> Data stays strictly in calendar order: <b>Training → Validation → Reserved Test</b>.<br>"
                "• <b>Strict Horizon Blocks:</b> Both Validation and Test evaluate true <code>h</code>-month-ahead predictions using only past history available before each block.<br>"
                "• <b>One-Time Test Check:</b> Model parameters and winner selection (RMSE primary, MAE tie-breaker) happen strictly before touching the reserved Test set.<br>"
                "• <b>Residual Diagnostics:</b> The <b>Ljung-Box test</b> checks whether residuals resemble white noise (<code>p &gt; 0.05</code> suggests adequate fit).",
                tone="info",
            )
            render_callout(
                "Accuracy Metrics (KHR / KG)",
                "• <b>MAE (Mean Absolute Error):</b> Average error size directly in Cambodian Riel per kilogram.<br>"
                "• <b>RMSE (Root Mean Squared Error):</b> Penalizes larger forecast misses more heavily. Computed strictly on real observed months (never <code>NaN</code>).",
                tone="success",
            )

    with st.container(border=True):
        render_card_header(
            "Academic Interpretation, Limitations & Practical Value for Farmers",
            "Balanced takeaways reflecting real-world Cambodian agricultural markets.",
        )
        i1, i2, i3 = st.columns(3)
        with i1:
            render_callout(
                "1. Key Takeaways",
                "• <b>Rice vs. Beans Behavior:</b> Storable crops (<code>Rice</code>, <code>Dry Mung Beans</code>) typically show smoother price patterns than fresh, perishable <code>Yardlong Green Beans</code>.<br>"
                "• <b>Evidence-Based Selection:</b> Comparing ARIMA against Naive on validation data shows honestly whether past lags improve short-term accuracy.",
                tone="info",
            )
        with i2:
            render_callout(
                "2. Limitations",
                "• <b>Missing Survey Months:</b> Gaps reduce consecutive data points available for evaluation.<br>"
                "• <b>Market vs. Farm-Gate Price:</b> Survey records reflect wholesale/retail market prices, not exact village farm-gate prices.<br>"
                "• <b>Univariate Scope:</b> Sudden weather, fuel, fertilizer, or border-trade shocks are outside historical prices alone.",
                tone="warn",
            )
        with i3:
            render_callout(
                "3. How It Helps Farmers",
                "• <b>Price Cycles:</b> Seasonal charts highlight typical harvest-season dips vs. off-season peaks.<br>"
                "• <b>Storage vs. Planting:</b> Storable rice &amp; dry mung beans inform sell-now vs. hold decisions; fresh beans inform planting schedules.<br>"
                "• <b>Negotiation Power:</b> Transparent market price references strengthen farmers' awareness when negotiating with buyers.",
                tone="success",
            )
