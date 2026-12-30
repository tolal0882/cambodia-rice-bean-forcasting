"""Interactive transparent Plotly charts styled to float inside iOS Liquid Glass cards."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.data_utils import COMMODITY_COLORS


def _palette(theme_mode: str) -> dict:
    if theme_mode == "Dark Liquid Glass":
        return {
            "text": "#f1f5f9",
            "muted": "#94a3b8",
            "grid": "rgba(255, 255, 255, 0.10)",
            "axis": "rgba(255, 255, 255, 0.22)",
            "land": "rgba(30, 41, 59, 0.65)",
            "coast": "rgba(148, 163, 184, 0.45)",
            "actual": "#38bdf8",
            "actual_dark": "#f8fafc",
            "trend": "#fb7185",
            "naive": "#fbbf24",
            "arima": "#34d399",
            "forecast": "#fb7185",
            "ci_fill": "rgba(251, 113, 133, 0.20)",
            "hover_bg": "rgba(15, 23, 42, 0.92)",
        }
    return {
        "text": "#0f172a",
        "muted": "#475569",
        "grid": "rgba(15, 23, 42, 0.08)",
        "axis": "rgba(15, 23, 42, 0.18)",
        "land": "rgba(255, 255, 255, 0.72)",
        "coast": "rgba(100, 116, 139, 0.45)",
        "actual": "#0284c7",
        "actual_dark": "#0f172a",
        "trend": "#e11d48",
        "naive": "#d97706",
        "arima": "#059669",
        "forecast": "#e11d48",
        "ci_fill": "rgba(225, 29, 72, 0.14)",
        "hover_bg": "rgba(255, 255, 255, 0.95)",
    }


def apply_glass_layout(
    fig: go.Figure,
    theme_mode: str,
    title: str = "",
    x_title: str = "",
    y_title: str = "",
    height: int = 380,
    hovermode: str = "x unified",
    legend_position: str = "top",
    margin_t: int | None = None,
    margin_b: int | None = None,
) -> go.Figure:
    """Apply transparent glass-ready styling without internal titles that collide with card headers."""
    del title  # Card headers render titles outside the Plotly SVG to avoid duplicate/overlapping text.
    p = _palette(theme_mode)

    if legend_position == "bottom":
        showlegend = True
        legend_cfg = dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5, color=p["muted"]),
        )
        default_t, default_b = 36, 72
    elif legend_position == "none":
        showlegend = False
        legend_cfg = dict(bgcolor="rgba(0,0,0,0)")
        default_t, default_b = 22, 46
    else:
        showlegend = True
        legend_cfg = dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5, color=p["muted"]),
        )
        default_t, default_b = 50, 46

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family='-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", sans-serif',
            color=p["text"],
            size=12,
        ),
        title=None,
        height=height,
        margin=dict(
            l=48,
            r=24,
            t=default_t if margin_t is None else margin_t,
            b=default_b if margin_b is None else margin_b,
        ),
        hovermode=hovermode,
        hoverlabel=dict(bgcolor=p["hover_bg"], font=dict(color=p["text"]), bordercolor=p["axis"]),
        showlegend=showlegend,
        legend=legend_cfg,
    )
    for ann in fig.layout.annotations:
        if getattr(ann, "xref", None) == "paper" and getattr(ann, "yref", None) == "paper":
            ann.font.update(size=12.5, color=p["text"])
    fig.update_xaxes(
        title_text=x_title,
        showgrid=True,
        gridcolor=p["grid"],
        linecolor=p["axis"],
        zeroline=False,
        automargin=True,
        tickfont=dict(color=p["muted"]),
    )
    fig.update_yaxes(
        title_text=y_title,
        showgrid=True,
        gridcolor=p["grid"],
        linecolor=p["axis"],
        zeroline=False,
        automargin=True,
        tickfont=dict(color=p["muted"]),
    )
    return fig


def make_market_map_chart(
    df: pd.DataFrame,
    commodity: str,
    pricetype: str,
    selected_market: str,
    theme_mode: str,
) -> go.Figure:
    """Interactive Cambodia market map highlighting the currently selected market."""
    p = _palette(theme_mode)
    sub = df[(df["commodity"] == commodity) & (df["pricetype"] == pricetype)].copy()
    if sub.empty:
        fig = go.Figure()
        return apply_glass_layout(fig, theme_mode, height=360, legend_position="none", margin_t=22)

    mkts = (
        sub.groupby(["admin1", "market", "latitude", "longitude"])
        .agg(Records=("price", "size"), Avg_Price=("price", "mean"))
        .reset_index()
    )
    other = mkts[mkts["market"] != selected_market]
    sel = mkts[mkts["market"] == selected_market]

    fig = go.Figure()
    if not other.empty:
        fig.add_trace(go.Scattergeo(
            lat=other["latitude"],
            lon=other["longitude"],
            text=other.apply(
                lambda r: f"<b>{r['market']}</b> ({r['admin1']})<br>Records: {r['Records']}<br>Avg: {r['Avg_Price']:,.0f} KHR/KG",
                axis=1,
            ),
            hoverinfo="text",
            mode="markers",
            name="Other Markets",
            marker=dict(
                size=np.clip(other["Records"] / 12 + 7, 7, 18),
                color=other["Avg_Price"],
                colorscale="Teal",
                opacity=0.80,
                line=dict(width=1, color="rgba(255,255,255,0.6)"),
                colorbar=dict(title="Avg KHR", thickness=12, len=0.65, tickfont=dict(color=p["muted"])),
            ),
        ))
    if not sel.empty:
        fig.add_trace(go.Scattergeo(
            lat=sel["latitude"],
            lon=sel["longitude"],
            text=sel.apply(
                lambda r: f"<b>SELECTED: {r['market']}</b> ({r['admin1']})<br>Records: {r['Records']}<br>Avg: {r['Avg_Price']:,.0f} KHR/KG",
                axis=1,
            ),
            hoverinfo="text",
            mode="markers",
            name="Selected Market",
            marker=dict(size=18, color="#e11d48", symbol="circle", line=dict(width=2.5, color="#ffffff")),
        ))

    fig.update_geos(
        scope="asia",
        lonaxis_range=[102.0, 108.0],
        lataxis_range=[9.8, 15.0],
        showland=True,
        landcolor=p["land"],
        showcountries=True,
        countrycolor=p["coast"],
        showcoastlines=True,
        coastlinecolor=p["coast"],
        bgcolor="rgba(0,0,0,0)",
    )
    apply_glass_layout(fig, theme_mode, height=380, hovermode="closest", legend_position="top")
    fig.update_layout(title=None, margin=dict(l=8, r=8, t=40, b=8))
    return fig


def make_history_trend_chart(ts_monthly: pd.Series, ma_window: int, series_label: str, theme_mode: str) -> go.Figure:
    """Historical monthly price chart with moving-average trend line (gaps preserved for missing months)."""
    del series_label
    p = _palette(theme_mode)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ts_monthly.index,
        y=ts_monthly.values,
        mode="lines+markers",
        name="Observed Monthly Price",
        connectgaps=False,
        line=dict(color=p["actual"], width=2.2),
        marker=dict(size=4.5, color=p["actual"]),
        hovertemplate="%{x|%Y-%m}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
    ))
    if ts_monthly.notna().sum() >= ma_window:
        ma = ts_monthly.rolling(window=ma_window, min_periods=max(3, ma_window // 2)).mean()
        fig.add_trace(go.Scatter(
            x=ma.index,
            y=ma.values,
            mode="lines",
            name=f"{ma_window}-Month Moving Avg",
            line=dict(color=p["trend"], width=2.4, dash="dash"),
            hovertemplate="%{x|%Y-%m}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
        ))
    return apply_glass_layout(
        fig,
        theme_mode,
        x_title="Date",
        y_title="Price (KHR / KG)",
        height=400,
        legend_position="top",
        margin_t=48,
    )


def make_yearly_monthly_charts(ts_observed: pd.Series, mean_price: float, theme_mode: str) -> tuple[go.Figure, go.Figure]:
    """Return (yearly trend figure, calendar-month seasonality figure)."""
    p = _palette(theme_mode)
    yearly = ts_observed.groupby(ts_observed.index.year).mean()
    fig_y = go.Figure()
    fig_y.add_trace(go.Scatter(
        x=yearly.index.astype(str),
        y=yearly.values,
        mode="lines+markers",
        name="Yearly Mean",
        line=dict(color=p["arima"], width=2.6),
        marker=dict(size=7, color=p["arima"]),
        hovertemplate="Year %{x}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
    ))
    apply_glass_layout(fig_y, theme_mode, x_title="Year", y_title="KHR / KG", height=330, legend_position="none", margin_t=22)

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly = ts_observed.groupby(ts_observed.index.month).mean().reindex(range(1, 13))
    fig_m = go.Figure()
    fig_m.add_trace(go.Bar(
        x=month_names,
        y=monthly.values,
        name="Monthly Mean",
        marker=dict(color=p["naive"], opacity=0.84, line=dict(width=0)),
        hovertemplate="%{x}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
    ))
    fig_m.add_hline(
        y=mean_price,
        line_dash="dash",
        line_color=p["actual"],
        line_width=1.8,
        annotation_text=f"Mean: {mean_price:,.0f}",
        annotation_position="top right",
        annotation_font=dict(color=p["actual"], size=11),
    )
    apply_glass_layout(fig_m, theme_mode, x_title="Month", y_title="KHR / KG", height=330, legend_position="none", margin_t=22)
    return fig_y, fig_m


def make_rolling_stability_chart(ts_monthly: pd.Series, series_label: str, theme_mode: str) -> go.Figure:
    """Two-row rolling mean and rolling standard deviation stability plot."""
    del series_label
    p = _palette(theme_mode)
    roll_mean = ts_monthly.rolling(window=12, min_periods=6).mean()
    roll_std = ts_monthly.rolling(window=12, min_periods=6).std()

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.14,
        subplot_titles=("Price & 12-Month Rolling Mean", "12-Month Rolling Volatility (Std Dev)"),
    )
    fig.add_trace(go.Scatter(x=ts_monthly.index, y=ts_monthly.values, mode="lines", name="Observed Price", line=dict(color=p["actual"], width=1.6), opacity=0.72), row=1, col=1)
    fig.add_trace(go.Scatter(x=roll_mean.index, y=roll_mean.values, mode="lines", name="Rolling Mean", line=dict(color=p["trend"], width=2.3)), row=1, col=1)
    fig.add_trace(go.Scatter(x=roll_std.index, y=roll_std.values, mode="lines", name="Rolling Std Dev", line=dict(color="#8b5cf6", width=2.2), fill="tozeroy", fillcolor="rgba(139,92,246,0.14)"), row=2, col=1)
    apply_glass_layout(fig, theme_mode, height=460, legend_position="bottom", margin_t=36, margin_b=72)
    fig.update_yaxes(title_text="KHR / KG", row=1, col=1)
    fig.update_yaxes(title_text="Std Dev", row=2, col=1)
    fig.update_xaxes(title_text="Date", row=2, col=1)
    return fig


def _add_stem_corr(fig: go.Figure, data: dict, color: str, col: int, p: dict):
    """Add interactive ACF/PACF vertical stem bars with 95% confidence band to a subplot column."""
    lags = data["lags"]
    vals = data["values"]
    upper = data["upper"]
    lower = data["lower"]

    fig.add_trace(go.Scatter(x=lags, y=upper, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"), row=1, col=col)
    fig.add_trace(go.Scatter(x=lags, y=lower, mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(14,165,233,0.14)", name="95% CI", showlegend=(col == 1), hoverinfo="skip"), row=1, col=col)
    fig.add_trace(go.Bar(x=lags, y=vals, width=0.22, marker_color=color, name="Correlation", showlegend=False, hovertemplate="Lag %{x}: <b>%{y:.3f}</b><extra></extra>"), row=1, col=col)
    fig.add_hline(y=0, line_color=p["axis"], line_width=1, row=1, col=col)


def make_acf_pacf_chart(acf_data: dict, pacf_data: dict, title_prefix: str, theme_mode: str) -> go.Figure:
    """Side-by-side interactive ACF and PACF stem plots."""
    p = _palette(theme_mode)
    fig = make_subplots(rows=1, cols=2, subplot_titles=(f"ACF — {title_prefix}", f"PACF — {title_prefix}"), horizontal_spacing=0.08)
    _add_stem_corr(fig, acf_data, p["actual"], 1, p)
    _add_stem_corr(fig, pacf_data, p["arima"], 2, p)
    apply_glass_layout(fig, theme_mode, height=310, hovermode="closest", legend_position="bottom", margin_t=36, margin_b=68)
    fig.update_xaxes(title_text="Lag", row=1, col=1)
    fig.update_xaxes(title_text="Lag", row=1, col=2)
    fig.update_yaxes(title_text="Correlation", range=[-1.05, 1.05], row=1, col=1)
    fig.update_yaxes(range=[-1.05, 1.05], row=1, col=2)
    return fig


def make_split_chart(train_s: pd.Series, val_s: pd.Series, test_s: pd.Series, horizon: int, series_label: str, theme_mode: str) -> go.Figure:
    """Chronological Train / Validation / Test split chart."""
    del horizon, series_label
    p = _palette(theme_mode)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=train_s.index, y=train_s.values, mode="lines+markers", name="Training Set", line=dict(color=p["actual"], width=2), marker=dict(size=3.5)))
    fig.add_trace(go.Scatter(x=val_s.index, y=val_s.values, mode="lines+markers", name="Validation Set", line=dict(color=p["naive"], width=2.5), marker=dict(size=6.5, symbol="square")))
    fig.add_trace(go.Scatter(x=test_s.index, y=test_s.values, mode="lines+markers", name="Test Set (Reserved)", line=dict(color=p["arima"], width=2.5), marker=dict(size=7, symbol="triangle-up")))
    fig.add_vline(x=val_s.index[0], line_dash="dash", line_color=p["naive"], opacity=0.7)
    fig.add_vline(x=test_s.index[0], line_dash="dash", line_color=p["arima"], opacity=0.7)
    return apply_glass_layout(fig, theme_mode, x_title="Date", y_title="KHR / KG", height=370, legend_position="top", margin_t=50)


def make_residual_diagnostics_chart(resid: pd.Series, resid_acf: dict | None, order: tuple, theme_mode: str) -> go.Figure:
    """3-panel residual diagnostics chart (over time, histogram, residual ACF)."""
    del order
    p = _palette(theme_mode)
    fig = make_subplots(rows=1, cols=3, subplot_titles=("Residuals Over Time", "Error Distribution", "Residual ACF"), horizontal_spacing=0.07)

    fig.add_trace(go.Scatter(x=resid.index, y=resid.values, mode="lines+markers", line=dict(color=p["actual"], width=1.4), marker=dict(size=4), name="Residuals", showlegend=False), row=1, col=1)
    fig.add_hline(y=0, line_dash="dash", line_color=p["trend"], row=1, col=1)

    fig.add_trace(go.Histogram(x=resid.values, nbinsx=16, marker=dict(color=p["arima"], opacity=0.78), name="Count", showlegend=False), row=1, col=2)
    fig.add_vline(x=0, line_dash="dash", line_color=p["trend"], row=1, col=2)

    if resid_acf is not None:
        _add_stem_corr(fig, resid_acf, p["actual"], 3, p)

    apply_glass_layout(
        fig,
        theme_mode,
        height=320,
        hovermode="closest",
        legend_position="bottom" if resid_acf is not None else "none",
        margin_t=36,
        margin_b=68 if resid_acf is not None else 48,
    )
    fig.update_yaxes(title_text="Error (KHR/KG)", row=1, col=1)
    fig.update_xaxes(title_text="Error (KHR/KG)", row=1, col=2)
    fig.update_xaxes(title_text="Lag", row=1, col=3)
    return fig


def make_validation_chart(train_s, val_s, val_naive, val_arima, best_order, series_label, theme_mode) -> go.Figure:
    """Validation forecast comparison: recent train + actual vs. Naive vs. ARIMA."""
    del series_label
    p = _palette(theme_mode)
    recent_train = train_s.iloc[-18:]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=recent_train.index, y=recent_train.values, mode="lines+markers", name="Recent Train", line=dict(color=p["actual"], width=1.8), marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=val_s.index, y=val_s.values, mode="lines+markers", name="Actual Validation", line=dict(color=p["actual_dark"], width=2.8), marker=dict(size=7.5)))
    fig.add_trace(go.Scatter(x=val_naive.index, y=val_naive.values, mode="lines+markers", name="Naive Forecast", line=dict(color=p["naive"], width=2.3, dash="dash"), marker=dict(size=6.5, symbol="square")))
    fig.add_trace(go.Scatter(x=val_arima.index, y=val_arima.values, mode="lines+markers", name=f"ARIMA{best_order}", line=dict(color=p["arima"], width=2.3, dash="dashdot"), marker=dict(size=7, symbol="triangle-up")))
    fig.add_vline(x=val_s.index[0], line_dash="dot", line_color=p["muted"], opacity=0.8)
    return apply_glass_layout(fig, theme_mode, x_title="Date", y_title="KHR / KG", height=370, legend_position="top", margin_t=62)


def make_test_chart(ts_monthly, test_start_idx, test_s, test_pred, model_name, series_label, theme_mode) -> go.Figure:
    """One-time reserved Test set evaluation plot."""
    del series_label
    p = _palette(theme_mode)
    hist = ts_monthly.iloc[max(0, test_start_idx - 18) : test_start_idx]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=hist.values, mode="lines+markers", name="Train + Val History", line=dict(color=p["actual"], width=1.8), marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=test_s.index, y=test_s.values, mode="lines+markers", name="Actual Test", line=dict(color=p["actual_dark"], width=2.8), marker=dict(size=7.5)))
    fig.add_trace(go.Scatter(x=test_pred.index, y=test_pred.values, mode="lines+markers", name=f"{model_name} Forecast", line=dict(color=p["forecast"], width=2.5, dash="dash"), marker=dict(size=7, symbol="triangle-up")))
    fig.add_vline(x=test_s.index[0], line_dash="dot", line_color=p["muted"], opacity=0.8)
    return apply_glass_layout(fig, theme_mode, x_title="Date", y_title="KHR / KG", height=360, legend_position="top", margin_t=52)


def make_final_forecast_chart(ts_monthly, fc_mean, fc_lower, fc_upper, model_name, ci_pct, series_label, theme_mode) -> go.Figure:
    """Final multi-month price forecast plot with optional confidence interval ribbon."""
    del series_label
    p = _palette(theme_mode)
    recent = ts_monthly.iloc[-24:]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=recent.index,
        y=recent.values,
        mode="lines+markers",
        name="Recent Actual (24 Mo)",
        line=dict(color=p["actual"], width=2.2),
        marker=dict(size=4.5),
        hovertemplate="%{x|%Y-%m}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
    ))

    if fc_lower is not None and fc_upper is not None:
        fig.add_trace(go.Scatter(x=fc_mean.index, y=fc_upper.values, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=fc_mean.index,
            y=fc_lower.values,
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor=p["ci_fill"],
            name=f"{ci_pct}% Confidence Band",
            hoverinfo="skip",
        ))

    fig.add_trace(go.Scatter(
        x=fc_mean.index,
        y=fc_mean.values,
        mode="lines+markers+text",
        text=[f"{v:,.0f}" for v in fc_mean.values],
        textposition="top center",
        textfont=dict(size=11.5, color=p["forecast"]),
        cliponaxis=False,
        name=f"Forecast ({model_name})",
        line=dict(color=p["forecast"], width=2.8, dash="dash"),
        marker=dict(size=8, symbol="diamond", color=p["forecast"]),
        hovertemplate="%{x|%Y-%m}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
    ))
    fig.add_vline(x=ts_monthly.index[-1], line_dash="dot", line_color=p["muted"], opacity=0.8)
    return apply_glass_layout(fig, theme_mode, x_title="Date", y_title="Estimated Price (KHR / KG)", height=410, legend_position="top", margin_t=52)


def make_comparison_history_charts(comp_results: dict, scope_label: str, theme_mode: str) -> tuple[go.Figure, go.Figure]:
    """Return (raw KHR/KG overlaid chart, normalized index 100=mean volatility chart)."""
    del scope_label
    fig_raw = go.Figure()
    fig_idx = go.Figure()

    for comm, r in comp_results.items():
        color = COMMODITY_COLORS.get(comm, "#0ea5e9")
        ts_m = r["ts_monthly"]
        fig_raw.add_trace(go.Scatter(
            x=ts_m.index, y=ts_m.values, mode="lines+markers", name=comm,
            connectgaps=False, line=dict(color=color, width=2.1), marker=dict(size=3.2),
            hovertemplate="%{x|%Y-%m}: <b>%{y:,.0f} KHR/KG</b><extra></extra>",
        ))
        norm = (ts_m / r["mean"]) * 100.0 if r["mean"] != 0 else ts_m
        fig_idx.add_trace(go.Scatter(
            x=norm.index, y=norm.values, mode="lines+markers", name=comm,
            connectgaps=False, line=dict(color=color, width=2.1), marker=dict(size=3.2),
            hovertemplate="%{x|%Y-%m}: <b>%{y:.1f}</b> (Mean=100)<extra></extra>",
        ))

    p = _palette(theme_mode)
    fig_idx.add_hline(y=100, line_dash="dash", line_color=p["muted"], opacity=0.75)

    apply_glass_layout(fig_raw, theme_mode, x_title="Date", y_title="KHR / KG", height=370, legend_position="top", margin_t=56)
    apply_glass_layout(fig_idx, theme_mode, x_title="Date", y_title="Index (Mean = 100)", height=370, legend_position="top", margin_t=56)
    return fig_raw, fig_idx


def make_comparison_seasonal_chart(comp_results: dict, scope_label: str, theme_mode: str) -> go.Figure:
    """Multi-commodity Jan–Dec seasonal index chart (% of each commodity's historical mean)."""
    del scope_label
    p = _palette(theme_mode)
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig = go.Figure()
    for comm, r in comp_results.items():
        if r["observed"] < 12 or r["mean"] == 0:
            continue
        m_avg = r["ts_observed"].groupby(r["ts_observed"].index.month).mean()
        m_idx = (m_avg / r["mean"] * 100.0).reindex(range(1, 13))
        fig.add_trace(go.Scatter(
            x=month_names, y=m_idx.values, mode="lines+markers", name=comm,
            line=dict(color=COMMODITY_COLORS.get(comm, "#0ea5e9"), width=2.4),
            marker=dict(size=6.5),
            hovertemplate="%{x}: <b>%{y:.1f}%</b> of mean<extra></extra>",
        ))
    fig.add_hline(y=100, line_dash="dash", line_color=p["muted"], opacity=0.75)
    return apply_glass_layout(fig, theme_mode, x_title="Month", y_title="% of Commodity Mean", height=360, legend_position="top", margin_t=50)


def make_comparison_forecast_chart(comp_results: dict, scope_label: str, ci_pct: int, theme_mode: str) -> go.Figure | None:
    """Side-by-side subplot panels comparing each modeled commodity's recent prices & forecast."""
    del scope_label
    modeled = {c: r for c, r in comp_results.items() if r["model"].get("ready")}
    if not modeled:
        return None
    p = _palette(theme_mode)
    names = list(modeled.keys())
    fig = make_subplots(
        rows=1,
        cols=len(names),
        subplot_titles=[f"{c}<br><sup>{modeled[c]['model']['selected_model_name']}</sup>" for c in names],
        horizontal_spacing=0.07,
    )

    for col_idx, comm in enumerate(names, start=1):
        r = modeled[comm]
        m = r["model"]
        color = COMMODITY_COLORS.get(comm, "#0ea5e9")
        recent = r["ts_monthly"].iloc[-18:]
        fc = m["fc_mean"]

        fig.add_trace(go.Scatter(
            x=recent.index, y=recent.values, mode="lines+markers",
            name="Actual", line=dict(color=color, width=2), marker=dict(size=3.5),
            showlegend=(col_idx == 1),
        ), row=1, col=col_idx)

        if m["fc_lower"] is not None and m["fc_upper"] is not None:
            fig.add_trace(go.Scatter(x=fc.index, y=m["fc_upper"].values, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"), row=1, col=col_idx)
            fig.add_trace(go.Scatter(
                x=fc.index, y=m["fc_lower"].values, mode="lines", line=dict(width=0),
                fill="tonexty", fillcolor="rgba(16,185,129,0.16)",
                name=f"{ci_pct}% CI", showlegend=(col_idx == 1), hoverinfo="skip",
            ), row=1, col=col_idx)

        fig.add_trace(go.Scatter(
            x=fc.index, y=fc.values, mode="lines+markers+text",
            text=[f"{v:,.0f}" for v in fc.values],
            textposition="top center",
            textfont=dict(size=10, color=p["text"]),
            cliponaxis=False,
            name="Forecast", line=dict(color=p["actual_dark"], width=2.2, dash="dash"),
            marker=dict(size=6.5, symbol="diamond", color=p["actual_dark"]),
            showlegend=(col_idx == 1),
        ), row=1, col=col_idx)

        fig.add_vline(x=r["ts_monthly"].index[-1], line_dash="dot", line_color=p["muted"], opacity=0.75, row=1, col=col_idx)
        fig.update_yaxes(title_text="KHR / KG" if col_idx == 1 else "", row=1, col=col_idx)

    return apply_glass_layout(fig, theme_mode, height=380, hovermode="closest", legend_position="bottom", margin_t=56, margin_b=74)
