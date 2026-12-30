"""Cambodia Rice & Bean Price Forecasting — Clean 4-Page macOS Liquid Glass Dashboard."""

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
from src.icons import svg_icon
from src.modeling import (
    compute_acf_pacf,
    run_adf_tests,
    run_full_modeling,
    run_rice_vs_beans_comparison,
)
from src.styles import (
    inject_glass_theme,
    render_callout,
    render_card_header,
    render_footer,
    render_kpi_card,
    render_page_header,
)

# Must be the first Streamlit command
st.set_page_config(
    page_title="Cambodia Rice & Bean Forecasting",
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

# 4 focused, intuitive pages
NAV_ITEMS = [
    ("Dashboard", ":material/home:"),
    ("Explore & Diagnostics", ":material/show_chart:"),
    ("Models & Evaluation", ":material/auto_graph:"),
    ("Rice vs. Beans", ":material/balance:"),
]
PAGES = [item[0] for item in NAV_ITEMS]

# Session state defaults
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


def _on_province_change() -> None:
    """Pick the best-covered market automatically when switching Province."""
    st.session_state["selected_market"] = pick_best_market_for_province(
        df,
        st.session_state["selected_province"],
        st.session_state["selected_commodity"],
        st.session_state["selected_pricetype"],
    )


# ------------------------------------------------------------------
# SIDEBAR — Calm, Minimal, Intuitive Controls
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"""
        <div class="sb-brand">
            <div class="sb-brand-icon">{svg_icon("grain", size=19, stroke_width=1.85)}</div>
            <div>
                <div class="sb-brand-title">Rice &amp; Beans</div>
                <div class="sb-brand-sub">Cambodia Price Forecasting</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='sb-label'>Views</div>", unsafe_allow_html=True)
    for i, (page_name, ic) in enumerate(NAV_ITEMS):
        st.button(
            page_name,
            icon=ic,
            key=f"side_nav_{i}",
            type="primary" if st.session_state["active_page"] == page_name else "secondary",
            on_click=_set_page,
            args=(page_name,),
            width="stretch",
        )
    active_page = st.session_state["active_page"]

    st.markdown("---")
    st.markdown("<div class='sb-label'>Market Selection</div>", unsafe_allow_html=True)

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

    selected_market = st.selectbox("Market", options=prov_markets, key="selected_market")
    selected_commodity = st.selectbox("Commodity", options=commodities, key="selected_commodity")
    selected_pricetype = st.selectbox("Price Type", options=pricetypes, key="selected_pricetype")

    st.markdown("---")
    horizon = st.slider("Forecast Horizon (Months)", min_value=1, max_value=6, value=3, step=1, key="horizon")

    with st.expander("Advanced Parameters", expanded=False):
        arima_choice = st.radio(
            "ARIMA Mode",
            options=["Auto (Best Train AIC)", "Manual (p, d, q)"],
            key="arima_mode",
        )
        if arima_choice == "Manual (p, d, q)":
            c_p, c_d, c_q = st.columns(3)
            manual_order = (
                c_p.slider("p", 0, 3, 1, key="manual_p"),
                c_d.slider("d", 0, 2, 1, key="manual_d"),
                c_q.slider("q", 0, 3, 1, key="manual_q"),
            )
        else:
            manual_order = (1, 1, 1)

        ci_pct = st.selectbox("Confidence Interval", options=[95, 90], index=0, key="ci_pct")
        ma_window = st.selectbox("Moving Average Window", options=[12, 6], index=0, key="ma_window")
        theme_mode = st.selectbox(
            "Appearance",
            options=["Light Liquid Glass", "Dark Liquid Glass"],
            key="theme_mode",
        )

    arima_mode = st.session_state["arima_mode"]
    ci_level = ci_pct / 100.0

# Track active view/filter changes for subtle alternating 3D swap transition
_anim_sig = (
    active_page,
    selected_province,
    selected_market,
    selected_commodity,
    selected_pricetype,
    arima_mode,
    horizon,
    theme_mode,
)
if "_anim_tick" not in st.session_state:
    st.session_state["_anim_tick"] = 0
    st.session_state["_last_anim_sig"] = _anim_sig
elif st.session_state.get("_last_anim_sig") != _anim_sig:
    st.session_state["_anim_tick"] += 1
    st.session_state["_last_anim_sig"] = _anim_sig

inject_glass_theme(theme_mode, anim_tick=st.session_state["_anim_tick"])

# Prepare selected monthly series (preserving missing months as NaN)
series_label = f"{selected_commodity} · {selected_pricetype} ({selected_market}, {selected_province})"
sub_df = df[
    (df["admin1"] == selected_province)
    & (df["market"] == selected_market)
    & (df["commodity"] == selected_commodity)
    & (df["pricetype"] == selected_pricetype)
].copy()
prep = build_monthly_series(sub_df, series_label)

# Compute modeling result once when needed (cached for instant tab/page swaps)
model_res = None
if prep["ready"] and active_page in ("Dashboard", "Models & Evaluation"):
    model_res = run_full_modeling(
        prep["ts_monthly"],
        horizon=horizon,
        arima_mode=arima_mode,
        manual_order=manual_order,
        ci_level=ci_level,
    )


# ------------------------------------------------------------------
# VIEW 1: Dashboard (Overview + Forecast + Map + Collapsible Data Check)
# ------------------------------------------------------------------
if active_page == "Dashboard":
    render_page_header(
        title=f"{selected_market}, {selected_province}",
        subtitle=f"{selected_commodity} · {selected_pricetype} · KHR/KG",
    )

    if not prep["ready"]:
        render_callout(
            "No records for this selection",
            "Choose another Market, Commodity, or Price Type in the sidebar.",
            tone="warn",
        )
        avail = get_market_availability_table(df, selected_province, selected_market)
        if not avail.empty:
            with st.container(border=True):
                render_card_header("Available Series in This Market")
                st.dataframe(avail, width="stretch", hide_index=True)
    else:
        stats = compute_descriptive_stats(prep["ts_observed"])
        last_obs = float(prep["ts_observed"].iloc[-1])
        last_dt = prep["ts_observed"].index[-1].strftime("%Y-%m")
        fc_ready = model_res is not None and model_res.get("ready")

        # 4 clean KPI cards
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Latest Observed", f"{last_obs:,.0f} KHR", f"Recorded {last_dt}")
        with k2:
            render_kpi_card("Historical Mean", f"{stats['mean']:,.0f} KHR", f"Range {stats['min']:,.0f}–{stats['max']:,.0f}")
        with k3:
            render_kpi_card("Volatility (CV)", f"{stats['cv_pct']:.1f}%", f"Std dev {stats['std']:,.0f} KHR/KG")
        with k4:
            if fc_ready:
                fc_avg = float(model_res["fc_mean"].mean())
                chg = ((fc_avg - last_obs) / last_obs * 100.0) if last_obs else 0.0
                render_kpi_card(f"{horizon}-Mo Forecast Avg", f"{fc_avg:,.0f} KHR", f"{model_res['selected_model_name']} ({chg:+.1f}%)")
            else:
                render_kpi_card(f"{horizon}-Mo Forecast Avg", "—", f"Need ≥18 obs ({len(prep['ts_observed'])} now)")

        st.write("")
        # Focal forecast / history chart card
        with st.container(border=True):
            if fc_ready:
                render_card_header(
                    f"{horizon}-Month Price Forecast",
                    f"Model: {model_res['selected_model_name']} · {model_res['ci_pct']}% confidence band when ARIMA wins",
                )
                st.plotly_chart(
                    make_final_forecast_chart(
                        model_res["ts_monthly"], model_res["fc_mean"], model_res["fc_lower"], model_res["fc_upper"],
                        model_res["selected_model_name"], model_res["ci_pct"], series_label, theme_mode,
                    ),
                    width="stretch",
                    theme=None,
                )
                c_fc, c_dl = st.columns([3.0, 1.0])
                with c_fc:
                    st.dataframe(model_res["forecast_df"], width="stretch", hide_index=True)
                with c_dl:
                    csv_bytes = model_res["forecast_df"].to_csv(index=False).encode("utf-8")
                    safe_name = f"forecast_{selected_market}_{selected_commodity}_{selected_pricetype}.csv".replace(" ", "_").replace(",", "").replace("(", "").replace(")", "")
                    st.download_button(
                        label="Download Forecast CSV",
                        icon=":material/download:",
                        data=csv_bytes,
                        file_name=safe_name,
                        mime="text/csv",
                        width="stretch",
                    )
                    summary_md = format_executive_summary_markdown(series_label, prep, stats, model_res, horizon)
                    safe_md = f"summary_{selected_market}_{selected_commodity}_{selected_pricetype}.md".replace(" ", "_").replace(",", "").replace("(", "").replace(")", "")
                    st.download_button(
                        label="Download Summary (.md)",
                        icon=":material/download:",
                        data=summary_md.encode("utf-8"),
                        file_name=safe_md,
                        mime="text/markdown",
                        width="stretch",
                    )
            else:
                render_card_header("Historical Monthly Price", f"Showing observed prices (modeling requires ≥18 months)")
                st.plotly_chart(
                    make_history_trend_chart(prep["ts_monthly"], ma_window, series_label, theme_mode),
                    width="stretch",
                    theme=None,
                )

        # Map + Compact Series Snapshot
        row_l, row_r = st.columns([1.3, 1.0])
        with row_l:
            with st.container(border=True):
                render_card_header("Cambodia Market Coverage", f"{selected_commodity} · {selected_pricetype}")
                st.plotly_chart(
                    make_market_map_chart(df, selected_commodity, selected_pricetype, selected_market, theme_mode),
                    width="stretch",
                    theme=None,
                )
        with row_r:
            with st.container(border=True):
                render_card_header("Series Snapshot", "Key data & accuracy metrics at a glance")
                snap_rows = [
                    ("Date Span", f"{prep['ts_observed'].index[0].strftime('%Y-%m')} to {last_dt}"),
                    ("Observed / Missing", f"{len(prep['ts_observed'])} observed · {len(prep['missing_months'])} NaN"),
                    ("Unit / Currency", "KG · KHR"),
                ]
                if fc_ready:
                    snap_rows.extend([
                        ("Train ADF p-value (d=0)", f"{model_res['train_adf_p']:.4f} → d = {model_res['d_order']}"),
                        ("Val RMSE (Naive / ARIMA)", f"{model_res['naive_rmse']:,.1f} / {model_res['arima_rmse']:,.1f}"),
                        ("Winning Model", model_res["selected_model_name"]),
                        ("Test RMSE / MAE", f"{model_res['test_rmse']:,.1f} / {model_res['test_mae']:,.1f} KHR"),
                        ("Ljung-Box p-value", f"{model_res['lb_pval']:.4f}"),
                    ])
                st.dataframe(pd.DataFrame(snap_rows, columns=["Metric", "Value"]), width="stretch", hide_index=True, height=318)

    # Clean collapsible reference data drawer (hidden by default, 1 click for teacher inspection)
    st.write("")
    with st.expander("Dataset Quality, Coverage & Raw Records", expanded=False):
        t_q, t_c, t_s, t_r = st.tabs(["Quality Checks", "Commodity Coverage", "Column Schema", "Raw Records"])
        with t_q:
            st.dataframe(get_data_quality_summary(df), width="stretch", hide_index=True)
        with t_c:
            coverage_df, dist_df, _max_p = get_commodity_coverage(df)
            st.dataframe(coverage_df, width="stretch", hide_index=True)
            st.dataframe(dist_df, width="stretch", hide_index=True)
        with t_s:
            st.dataframe(get_dataset_schema(df), width="stretch", hide_index=True)
        with t_r:
            if sub_df.empty:
                st.caption("No raw records match this selection.")
            else:
                cols = ["date", "admin1", "market", "commodity", "pricetype", "unit", "currency", "price", "usdprice", "priceflag"]
                prev = sub_df[cols].sort_values("date", ascending=False).copy()
                prev["date"] = prev["date"].dt.strftime("%Y-%m-%d")
                st.dataframe(prev, width="stretch", hide_index=True, height=280)


# ------------------------------------------------------------------
# VIEW 2: Explore & Diagnostics (Trend / Seasonality / ADF / ACF-PACF)
# ------------------------------------------------------------------
elif active_page == "Explore & Diagnostics":
    render_page_header(
        title="Explore & Diagnostics",
        subtitle=series_label,
    )

    if not prep["ready"]:
        render_callout("No records for this selection", "Choose another Market, Commodity, or Price Type in the sidebar.", tone="warn")
    else:
        ts_m = prep["ts_monthly"]
        ts_obs = prep["ts_observed"]
        stats = compute_descriptive_stats(ts_obs)

        tab_trend, tab_adf, tab_acf = st.tabs(["Trend & Seasonality", "Stationarity (ADF)", "ACF & PACF"])

        with tab_trend:
            with st.container(border=True):
                render_card_header("Historical Monthly Price", f"Includes {ma_window}-month moving average. Missing months stay as honest gaps.")
                st.plotly_chart(make_history_trend_chart(ts_m, ma_window, series_label, theme_mode), width="stretch", theme=None)

            if len(ts_obs) >= 24 and ts_obs.index.year.nunique() >= 2:
                fig_y, fig_m = make_yearly_monthly_charts(ts_obs, stats["mean"], theme_mode)
                cl, cr = st.columns(2)
                with cl:
                    with st.container(border=True):
                        render_card_header("Average Price by Year")
                        st.plotly_chart(fig_y, width="stretch", theme=None)
                with cr:
                    with st.container(border=True):
                        render_card_header("Calendar-Month Seasonality")
                        st.plotly_chart(fig_m, width="stretch", theme=None)
            else:
                render_callout("Seasonal profile skipped", "At least 24 observed months spanning 2+ years are needed.", tone="info")

            with st.container(border=True):
                render_card_header("Descriptive Statistics")
                st.dataframe(stats["stats_df"], width="stretch", hide_index=True)

        with tab_adf:
            if len(ts_obs) < 12:
                render_callout("Insufficient data", "At least 12 observed months are required for ADF testing.", tone="warn")
            else:
                adf_df, p_orig, p_d1 = run_adf_tests(ts_m, ts_obs)
                k1, k2, k3 = st.columns(3)
                with k1:
                    st_lbl = "Stationary" if (p_orig is not None and p_orig < 0.05) else "Non-Stationary"
                    render_kpi_card("Original Series (d = 0)", st_lbl, f"p = {p_orig:.4f}" if p_orig is not None else "N/A")
                with k2:
                    d1_lbl = "Stationary" if (p_d1 is not None and p_d1 < 0.05) else ("Non-Stationary" if p_d1 is not None else "N/A")
                    render_kpi_card("First Difference (d = 1)", d1_lbl, f"p = {p_d1:.4f}" if p_d1 is not None else "Need ≥10 diffs")
                with k3:
                    rec_d = "d = 0" if (p_orig is not None and p_orig < 0.05) else "d = 1"
                    render_kpi_card("Suggested Differencing", rec_d, "Final d uses Train set only")

                st.write("")
                with st.container(border=True):
                    render_card_header("Augmented Dickey-Fuller (ADF) Test", "Reject non-stationarity (H₀) when p < 0.05.")
                    st.dataframe(adf_df, width="stretch", hide_index=True)

                if len(ts_obs) >= 18:
                    with st.container(border=True):
                        render_card_header("Rolling Mean & Volatility (12-Month Window)")
                        st.plotly_chart(make_rolling_stability_chart(ts_m, series_label, theme_mode), width="stretch", theme=None)

        with tab_acf:
            if len(ts_obs) < 12:
                render_callout("Insufficient data", "At least 12 observed months are required for ACF / PACF.", tone="warn")
            else:
                acf_orig, pacf_orig = compute_acf_pacf(ts_obs, max_lags=20)
                if acf_orig and pacf_orig:
                    with st.container(border=True):
                        render_card_header("Original Series (d = 0)", "Slow ACF decay indicates trend or persistence.")
                        st.plotly_chart(make_acf_pacf_chart(acf_orig, pacf_orig, "Original Series", theme_mode), width="stretch", theme=None)

                ts_diff1 = ts_m.diff().dropna()
                if len(ts_diff1) >= 10:
                    acf_d1, pacf_d1 = compute_acf_pacf(ts_diff1, max_lags=20)
                    if acf_d1 and pacf_d1:
                        with st.container(border=True):
                            render_card_header("First Differenced Series (d = 1)", "Helps identify candidate AR (p) and MA (q) lags.")
                            st.plotly_chart(make_acf_pacf_chart(acf_d1, pacf_d1, "First Difference (d = 1)", theme_mode), width="stretch", theme=None)


# ------------------------------------------------------------------
# VIEW 3: Models & Evaluation (Naive vs. ARIMA, Split, Residuals, Test)
# ------------------------------------------------------------------
elif active_page == "Models & Evaluation":
    render_page_header(
        title="Models & Evaluation",
        subtitle=f"{series_label} · Horizon {horizon} mo · {arima_mode}",
    )

    if not prep["ready"]:
        render_callout("No records for this selection", "Choose another Market, Commodity, or Price Type in the sidebar.", tone="warn")
    elif not model_res or not model_res.get("ready"):
        render_callout("Modeling skipped safely", model_res["reason"] if model_res else "Insufficient data.", tone="warn")
    else:
        win_val_rmse = min(model_res["naive_rmse"], model_res["arima_rmse"]) if np.isfinite(model_res["arima_rmse"]) else model_res["naive_rmse"]
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Winning Model", model_res["selected_model_name"], "Chosen on Validation RMSE")
        with k2:
            render_kpi_card("Validation RMSE", f"{win_val_rmse:,.1f} KHR", f"Naive {model_res['naive_rmse']:,.1f} · ARIMA {model_res['arima_rmse']:,.1f}")
        with k3:
            render_kpi_card("Reserved Test RMSE", f"{model_res['test_rmse']:,.1f} KHR", f"MAE {model_res['test_mae']:,.1f} ({model_res['n_test_obs']} obs)")
        with k4:
            lb_status = "White noise" if model_res["lb_pval"] > 0.05 else "Check autocorr."
            render_kpi_card("Ljung-Box p-value", f"{model_res['lb_pval']:.4f}", f"{lb_status} (lag {model_res['lb_lag']})")

        st.write("")
        tab_eval, tab_split, tab_arima = st.tabs(["Validation & Test", "Train / Val / Test Split", "ARIMA & Residuals"])

        with tab_eval:
            vl, vr = st.columns(2)
            with vl:
                with st.container(border=True):
                    render_card_header("Validation Comparison", f"Winner: {model_res['selected_model_name']} (RMSE primary, MAE tie-breaker)")
                    st.plotly_chart(
                        make_validation_chart(
                            model_res["train_series"], model_res["val_series"],
                            model_res["val_naive"], model_res["val_arima"],
                            model_res["best_order"], series_label, theme_mode,
                        ),
                        width="stretch",
                        theme=None,
                    )
                    st.dataframe(model_res["val_metrics_df"], width="stretch", hide_index=True)
                    st.dataframe(model_res["val_comparison_df"], width="stretch", hide_index=True)
            with vr:
                with st.container(border=True):
                    render_card_header(f"Reserved Test Evaluation — {model_res['selected_model_name']}", "Evaluated strictly once after model selection.")
                    st.plotly_chart(
                        make_test_chart(
                            model_res["ts_monthly"], model_res["test_start_idx"],
                            model_res["test_series"], model_res["test_pred"],
                            model_res["selected_model_name"], series_label, theme_mode,
                        ),
                        width="stretch",
                        theme=None,
                    )
                    st.dataframe(model_res["test_results_df"], width="stretch", hide_index=True)

            render_callout(f"Selection Rationale: {model_res['selected_model_name']}", model_res["winner_reason"], tone="success")

        with tab_split:
            with st.container(border=True):
                render_card_header("Chronological Data Split", "Strictly ordered in time — zero shuffling, missing months preserved as NaN.")
                st.plotly_chart(
                    make_split_chart(
                        model_res["train_series"], model_res["val_series"], model_res["test_series"],
                        horizon, series_label, theme_mode,
                    ),
                    width="stretch",
                    theme=None,
                )
                st.dataframe(model_res["split_df"], width="stretch", hide_index=True)

        with tab_arima:
            with st.container(border=True):
                render_card_header(
                    f"ARIMA Candidate Ranking — Train Set Only (d = {model_res['d_order']})",
                    f"Train ADF p-value (d=0): {model_res['train_adf_p']:.4f} · Selected: ARIMA{model_res['best_order']} (AIC {model_res['best_aic']:.2f})",
                )
                st.dataframe(model_res["candidates_df"], width="stretch", hide_index=True)

            with st.container(border=True):
                render_card_header(
                    f"Training Residual Diagnostics — ARIMA{model_res['best_order']}",
                    f"Residual mean {model_res['resid_mean']:.2f} · Std {model_res['resid_std']:.2f} · Ljung-Box Stat {model_res['lb_stat']:.3f} (p = {model_res['lb_pval']:.4f})",
                )
                st.plotly_chart(
                    make_residual_diagnostics_chart(model_res["resid"], model_res["resid_acf"], model_res["best_order"], theme_mode),
                    width="stretch",
                    theme=None,
                )


# ------------------------------------------------------------------
# VIEW 4: Rice vs. Beans Side-by-Side Comparison
# ------------------------------------------------------------------
elif active_page == "Rice vs. Beans":
    with st.spinner("Comparing rice and bean series..."):
        comp = run_rice_vs_beans_comparison(
            df, selected_province, selected_market, selected_pricetype,
            horizon=horizon, ci_level=ci_level,
        )

    render_page_header(
        title="Rice vs. Beans Comparison",
        subtitle=comp["scope_label"],
    )

    if comp["use_fallback"]:
        suggest_str = ", ".join(comp["suggested_markets"]) if comp["suggested_markets"] else "another market"
        render_callout(
            "Using Cambodia-Wide Monthly Medians",
            f"{selected_market} ({selected_pricetype}) is missing <code>{', '.join(comp['missing_in_market'])}</code>. "
            f"Complete 3-commodity markets: <b>{suggest_str}</b>.",
            tone="warn",
        )

    sdf = comp["summary_df"]
    if not sdf.empty:
        hi_p = sdf.loc[sdf["Mean (KHR/KG)"].idxmax()]
        lo_p = sdf.loc[sdf["Mean (KHR/KG)"].idxmin()]
        hi_v = sdf.loc[sdf["CV (%)"].idxmax()]
        lo_v = sdf.loc[sdf["CV (%)"].idxmin()]

        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Highest Avg Price", f"{hi_p['Mean (KHR/KG)']:,.0f} KHR", hi_p["Commodity"])
        with k2:
            render_kpi_card("Lowest Avg Price", f"{lo_p['Mean (KHR/KG)']:,.0f} KHR", lo_p["Commodity"])
        with k3:
            render_kpi_card("Most Volatile (CV)", f"{hi_v['CV (%)']:.1f}%", hi_v["Commodity"])
        with k4:
            render_kpi_card("Most Stable (CV)", f"{lo_v['CV (%)']:.1f}%", lo_v["Commodity"])

    st.write("")
    with st.container(border=True):
        render_card_header("Model & Forecast Summary Table", "Independent leak-free Naive vs. ARIMA comparison per commodity.")
        st.dataframe(sdf, width="stretch", hide_index=True)

    tab_prices, tab_season, tab_fc = st.tabs(["Prices & Index", "Seasonality", "Forecasts"])

    with tab_prices:
        fig_raw, fig_idx = make_comparison_history_charts(comp["comp_results"], comp["scope_label"], theme_mode)
        cl, cr = st.columns(2)
        with cl:
            with st.container(border=True):
                render_card_header("Historical Prices (KHR / KG)")
                st.plotly_chart(fig_raw, width="stretch", theme=None)
        with cr:
            with st.container(border=True):
                render_card_header("Normalized Index (Mean = 100)")
                st.plotly_chart(fig_idx, width="stretch", theme=None)

    with tab_season:
        with st.container(border=True):
            render_card_header("Seasonal Index (Jan–Dec)", "Fresh yardlong green beans swing more sharply than storable rice and dry mung beans.")
            st.plotly_chart(make_comparison_seasonal_chart(comp["comp_results"], comp["scope_label"], theme_mode), width="stretch", theme=None)

    with tab_fc:
        fig_comp_fc = make_comparison_forecast_chart(comp["comp_results"], comp["scope_label"], ci_pct, theme_mode)
        if fig_comp_fc is not None:
            with st.container(border=True):
                render_card_header(f"Side-by-Side {horizon}-Month Forecasts")
                st.plotly_chart(fig_comp_fc, width="stretch", theme=None)
                if not comp["combined_fc_df"].empty:
                    st.dataframe(comp["combined_fc_df"], width="stretch", hide_index=True)
                    comp_csv = comp["combined_fc_df"].to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="Download Comparison CSV",
                        icon=":material/download:",
                        data=comp_csv,
                        file_name=f"rice_vs_beans_forecast_{selected_pricetype.lower()}.csv",
                        mime="text/csv",
                    )
        else:
            render_callout("Insufficient data for comparison forecasts", "None of the commodities in this scope have ≥18 observed months.", tone="info")

# Quiet single-line academic footer
render_footer()
