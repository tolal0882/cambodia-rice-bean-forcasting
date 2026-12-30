"""Leak-free classical time series diagnostics, Naive vs. ARIMA modeling, and Rice vs. Beans comparison."""

import warnings
import numpy as np
import pandas as pd
import streamlit as st
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import acf, adfuller, pacf

from src.data_utils import TARGET_COMMODITIES, build_monthly_series

warnings.filterwarnings("ignore")

MIN_OBSERVED_FOR_MODELING = 18


def _safe_adfuller(series: pd.Series):
    """Run ADF test safely on sufficiently long non-constant series."""
    clean = series.dropna()
    if len(clean) < 8 or clean.nunique() <= 1:
        return None
    try:
        return adfuller(clean)
    except Exception:
        return None


def run_adf_tests(ts_monthly: pd.Series, ts_observed: pd.Series) -> tuple[pd.DataFrame, float | None, float | None]:
    """Run ADF stationarity test on original (d=0) and consecutive first-differenced (d=1) series."""
    rows = []
    p_orig = None
    p_d1 = None

    res_orig = _safe_adfuller(ts_observed)
    if res_orig is not None:
        p_orig = float(res_orig[1])
        rows.append({
            "Series": "Original Price (d = 0)",
            "Observations Used": len(ts_observed),
            "ADF Statistic": round(float(res_orig[0]), 4),
            "p-value": round(p_orig, 4),
            "5% Critical Value": round(float(res_orig[4]["5%"]), 4),
            "Stationary (p < 0.05)?": "Yes" if p_orig < 0.05 else "No (Differencing needed)",
        })

    ts_diff1 = ts_monthly.diff().dropna()
    if len(ts_diff1) >= 10:
        res_d1 = _safe_adfuller(ts_diff1)
        if res_d1 is not None:
            p_d1 = float(res_d1[1])
            rows.append({
                "Series": "First Difference (d = 1)",
                "Observations Used": len(ts_diff1),
                "ADF Statistic": round(float(res_d1[0]), 4),
                "p-value": round(p_d1, 4),
                "5% Critical Value": round(float(res_d1[4]["5%"]), 4),
                "Stationary (p < 0.05)?": "Yes" if p_d1 < 0.05 else "No",
            })

    return pd.DataFrame(rows), p_orig, p_d1


def compute_acf_pacf(series: pd.Series, max_lags: int = 20) -> tuple[dict | None, dict | None]:
    """Compute ACF and PACF values with 95% confidence bounds for Plotly stem charts."""
    clean = series.dropna()
    if len(clean) < 6 or clean.nunique() <= 1:
        return None, None
    nlags = min(max_lags, max(2, len(clean) // 2 - 1))
    acf_vals, acf_ci = acf(clean, nlags=nlags, alpha=0.05, fft=False)
    pacf_vals, pacf_ci = pacf(clean, nlags=nlags, alpha=0.05, method="ywm")

    acf_data = {
        "lags": list(range(len(acf_vals))),
        "values": acf_vals.tolist(),
        "upper": (acf_ci[:, 1] - acf_vals).tolist(),
        "lower": (acf_ci[:, 0] - acf_vals).tolist(),
    }
    pacf_data = {
        "lags": list(range(len(pacf_vals))),
        "values": pacf_vals.tolist(),
        "upper": (pacf_ci[:, 1] - pacf_vals).tolist(),
        "lower": (pacf_ci[:, 0] - pacf_vals).tolist(),
    }
    return acf_data, pacf_data


def choose_calendar_block(series: pd.Series, end_pos: int, horizon: int = 3, min_obs: int = 2) -> int:
    """Choose an h-month block (or 2h/3h if missing months make it sparse) ending at end_pos."""
    block_len = horizon
    while block_len <= horizon * 3 and (end_pos - block_len) >= 12:
        segment = series.iloc[end_pos - block_len : end_pos]
        if segment.notna().sum() >= min_obs:
            return block_len
        block_len += horizon
    return horizon


def calc_mae_rmse(actual_s: pd.Series, pred_s: pd.Series) -> tuple[float, float, int]:
    """Compute MAE and RMSE strictly on months where actual prices were observed."""
    mask = actual_s.notna() & pred_s.notna()
    n_obs = int(mask.sum())
    if n_obs == 0:
        return np.nan, np.nan, 0
    errors = actual_s[mask] - pred_s[mask]
    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))
    return mae, rmse, n_obs


def forecast_blockwise(
    full_series: pd.Series,
    eval_start_idx: int,
    eval_end_idx: int,
    model_type: str,
    order: tuple[int, int, int] | None = None,
    horizon: int = 3,
) -> pd.Series:
    """Generate strictly h-month-ahead forecasts using only past history (zero data leakage)."""
    preds = pd.Series(index=full_series.index[eval_start_idx:eval_end_idx], dtype=float)

    for block_start in range(eval_start_idx, eval_end_idx, horizon):
        block_end = min(block_start + horizon, eval_end_idx)
        steps = block_end - block_start
        history = full_series.iloc[:block_start]

        if model_type == "Naive":
            last_val = float(history.dropna().iloc[-1])
            block_fc = np.full(steps, last_val)
        elif model_type == "ARIMA":
            try:
                fit = ARIMA(history, order=order).fit()
                block_fc = fit.forecast(steps=steps).to_numpy(dtype=float)
            except Exception:
                block_fc = np.full(steps, np.nan)
        else:
            raise ValueError(f"Unsupported model_type: {model_type}")

        preds.iloc[block_start - eval_start_idx : block_end - eval_start_idx] = block_fc

    return preds


@st.cache_data(show_spinner=False)
def _run_modeling_cached(
    dates_iso: tuple[str, ...],
    values: tuple[float | None, ...],
    horizon: int,
    arima_mode: str,
    manual_order: tuple[int, int, int],
    ci_level: float,
) -> dict:
    """Cached end-to-end leak-free modeling pipeline."""
    idx = pd.to_datetime(list(dates_iso))
    ts_monthly = pd.Series(values, index=idx, dtype=float, name="price_khr")
    ts_monthly.index.freq = "MS"
    ts_observed = ts_monthly.dropna()

    if len(ts_observed) < MIN_OBSERVED_FOR_MODELING:
        return {
            "ready": False,
            "reason": (
                f"At least {MIN_OBSERVED_FOR_MODELING} observed months are required for forecasting "
                f"(currently {len(ts_observed)} observed month(s))."
            ),
        }

    total_months = len(ts_monthly)
    test_len = choose_calendar_block(ts_monthly, end_pos=total_months, horizon=horizon, min_obs=2)
    test_start_idx = max(12, total_months - test_len)

    val_len = choose_calendar_block(ts_monthly, end_pos=test_start_idx, horizon=horizon, min_obs=2)
    val_start_idx = max(12, test_start_idx - val_len)

    train_series = ts_monthly.iloc[:val_start_idx].copy()
    val_series = ts_monthly.iloc[val_start_idx:test_start_idx].copy()
    test_series = ts_monthly.iloc[test_start_idx:].copy()

    if train_series.notna().sum() < 12 or val_series.notna().sum() < 1 or test_series.notna().sum() < 1:
        return {
            "ready": False,
            "reason": "Not enough observed prices in the chronological Train / Validation / Test windows.",
        }

    split_df = pd.DataFrame({
        "Dataset Split": ["Training Set", "Validation Set", "Test Set (Reserved)"],
        "Start Month": [
            train_series.index[0].strftime("%Y-%m"),
            val_series.index[0].strftime("%Y-%m"),
            test_series.index[0].strftime("%Y-%m"),
        ],
        "End Month": [
            train_series.index[-1].strftime("%Y-%m"),
            val_series.index[-1].strftime("%Y-%m"),
            test_series.index[-1].strftime("%Y-%m"),
        ],
        "Calendar Months": [len(train_series), len(val_series), len(test_series)],
        "Observed Months": [
            int(train_series.notna().sum()),
            int(val_series.notna().sum()),
            int(test_series.notna().sum()),
        ],
        "Missing Months": [
            int(train_series.isna().sum()),
            int(val_series.isna().sum()),
            int(test_series.isna().sum()),
        ],
        f"{horizon}-Mo Blocks": [
            "Model Fitting",
            f"{max(1, int(np.ceil(len(val_series) / horizon)))} block(s)",
            f"{max(1, int(np.ceil(len(test_series) / horizon)))} block(s)",
        ],
    })

    # Determine differencing order d from training data only
    train_obs = train_series.dropna()
    adf_train = _safe_adfuller(train_obs)
    train_adf_p = float(adf_train[1]) if adf_train is not None else 1.0
    train_adf_d1_p = None
    if train_adf_p < 0.05:
        d_auto = 0
    else:
        train_diff1 = train_series.diff().dropna()
        adf_d1 = _safe_adfuller(train_diff1) if len(train_diff1) >= 10 else None
        train_adf_d1_p = float(adf_d1[1]) if adf_d1 is not None else None
        d_auto = 1

    # Fit ARIMA candidates on Training data only
    candidate_rows = []
    fitted_models = {}

    if arima_mode == "Manual (p, d, q)":
        orders_to_try = [manual_order]
        d_used = manual_order[1]
    else:
        d_used = d_auto
        orders_to_try = [
            (p, d_auto, q)
            for p in [0, 1, 2]
            for q in [0, 1, 2]
            if not (d_auto == 0 and p == 0 and q == 0)
        ]

    for order in orders_to_try:
        try:
            fit = ARIMA(train_series, order=order).fit()
            converged = bool(fit.mle_retvals.get("converged", True))
            if not np.isfinite(fit.aic):
                continue
            candidate_rows.append({
                "Order (p, d, q)": str(order),
                "AIC": round(float(fit.aic), 2),
                "BIC": round(float(fit.bic), 2),
                "Converged": "Yes" if converged else "No",
                "_order": order,
            })
            fitted_models[order] = fit
        except Exception:
            continue

    if not candidate_rows:
        return {
            "ready": False,
            "reason": f"Could not fit ARIMA model with order {manual_order} on this training series. Try Auto mode or simpler (p, d, q).",
        }

    candidates_df = pd.DataFrame(candidate_rows).sort_values("AIC").reset_index(drop=True)
    converged_df = candidates_df[candidates_df["Converged"] == "Yes"]
    chosen_row = converged_df.iloc[0] if not converged_df.empty else candidates_df.iloc[0]
    best_order = tuple(chosen_row["_order"])
    best_fit = fitted_models[best_order]

    # Residual diagnostics on Training fit
    burn_in = max(best_order[1], 1)
    resid = best_fit.resid.iloc[burn_in:].dropna()
    lb_lag = min(10, max(1, len(resid) // 5))
    lb_df = acorr_ljungbox(resid, lags=[lb_lag], return_df=True)
    lb_stat = float(lb_df["lb_stat"].iloc[0])
    lb_pval = float(lb_df["lb_pvalue"].iloc[0])
    resid_acf, _ = compute_acf_pacf(resid, max_lags=15)

    # Validation comparison: Naive vs. ARIMA
    val_naive = forecast_blockwise(ts_monthly, val_start_idx, test_start_idx, model_type="Naive", horizon=horizon)
    val_arima = forecast_blockwise(ts_monthly, val_start_idx, test_start_idx, model_type="ARIMA", order=best_order, horizon=horizon)
    naive_mae, naive_rmse, n_val_obs = calc_mae_rmse(val_series, val_naive)
    arima_mae, arima_rmse, _ = calc_mae_rmse(val_series, val_arima)

    val_comparison_df = pd.DataFrame({
        "Month": val_series.index.strftime("%Y-%m"),
        "Actual (KHR/KG)": np.round(val_series.values, 2),
        "Naive Forecast": np.round(val_naive.values, 2),
        "Naive Abs Error": np.round(np.abs(val_series.values - val_naive.values), 2),
        f"ARIMA{best_order} Forecast": np.round(val_arima.values, 2),
        "ARIMA Abs Error": np.round(np.abs(val_series.values - val_arima.values), 2),
    })

    val_metrics_df = pd.DataFrame({
        "Model": ["Naive Baseline", f"ARIMA{best_order}"],
        "Observed Val Months": [n_val_obs, n_val_obs],
        "MAE (KHR/KG)": [round(naive_mae, 2), round(arima_mae, 2)],
        "RMSE (KHR/KG)": [round(naive_rmse, 2), round(arima_rmse, 2)],
    })

    arima_valid = np.isfinite(arima_rmse)
    arima_wins = arima_valid and (
        (arima_rmse < naive_rmse) or (np.isclose(arima_rmse, naive_rmse) and arima_mae < naive_mae)
    )
    if arima_wins:
        selected_model_type = "ARIMA"
        selected_model_name = f"ARIMA{best_order}"
        winner_reason = (
            f"{selected_model_name} achieved lower validation RMSE ({arima_rmse:,.2f} vs. {naive_rmse:,.2f} KHR/KG) "
            f"and MAE ({arima_mae:,.2f} vs. {naive_mae:,.2f} KHR/KG)."
        )
    else:
        selected_model_type = "Naive"
        selected_model_name = "Naive Baseline"
        winner_reason = (
            f"Naive Baseline achieved lower or equal validation RMSE ({naive_rmse:,.2f} vs. {arima_rmse:,.2f} KHR/KG). "
            "Over short horizons in stable or random-walk agricultural prices, Naive is often a tough benchmark."
        )

    # One-time reserved Test set evaluation
    test_pred = forecast_blockwise(
        ts_monthly,
        eval_start_idx=test_start_idx,
        eval_end_idx=total_months,
        model_type=selected_model_type,
        order=best_order if selected_model_type == "ARIMA" else None,
        horizon=horizon,
    )
    test_mae, test_rmse, n_test_obs = calc_mae_rmse(test_series, test_pred)

    test_results_df = pd.DataFrame({
        "Month": test_series.index.strftime("%Y-%m"),
        "Actual Test (KHR/KG)": np.round(test_series.values, 2),
        f"{selected_model_name} Forecast": np.round(test_pred.values, 2),
        "Abs Error (KHR/KG)": np.round(np.abs(test_series.values - test_pred.values), 2),
    })

    # Refit winning model on ALL available history and forecast ahead
    future_dates = pd.date_range(
        start=ts_monthly.index[-1] + pd.offsets.MonthBegin(1),
        periods=horizon,
        freq="MS",
    )
    alpha = round(1.0 - ci_level, 4)
    ci_pct = int(round(ci_level * 100))
    last_obs = float(ts_observed.iloc[-1])

    if selected_model_type == "ARIMA":
        final_fit = ARIMA(ts_monthly, order=best_order).fit()
        fc_obj = final_fit.get_forecast(steps=horizon)
        fc_mean = pd.Series(fc_obj.predicted_mean.to_numpy(dtype=float), index=future_dates)
        ci = fc_obj.conf_int(alpha=alpha)
        fc_lower = pd.Series(np.maximum(0.0, ci.iloc[:, 0].to_numpy(dtype=float)), index=future_dates)
        fc_upper = pd.Series(ci.iloc[:, 1].to_numpy(dtype=float), index=future_dates)

        forecast_df = pd.DataFrame({
            "Forecast Month": future_dates.strftime("%Y-%m"),
            "Estimated Price (KHR/KG)": np.round(fc_mean.values, 2),
            f"{ci_pct}% Lower (KHR/KG)": np.round(fc_lower.values, 2),
            f"{ci_pct}% Upper (KHR/KG)": np.round(fc_upper.values, 2),
        })
    else:
        fc_mean = pd.Series([last_obs] * horizon, index=future_dates, dtype=float)
        fc_lower = None
        fc_upper = None

        forecast_df = pd.DataFrame({
            "Forecast Month": future_dates.strftime("%Y-%m"),
            "Estimated Price (KHR/KG)": np.round(fc_mean.values, 2),
            "Method Note": ["Last observed price (Naive Baseline)"] * horizon,
        })

    return {
        "ready": True,
        "ts_monthly": ts_monthly,
        "ts_observed": ts_observed,
        "train_series": train_series,
        "val_series": val_series,
        "test_series": test_series,
        "val_start_idx": val_start_idx,
        "test_start_idx": test_start_idx,
        "split_df": split_df,
        "train_adf_p": train_adf_p,
        "train_adf_d1_p": train_adf_d1_p,
        "d_order": d_used,
        "d_auto": d_auto,
        "arima_mode": arima_mode,
        "candidates_df": candidates_df[["Order (p, d, q)", "AIC", "BIC", "Converged"]],
        "best_order": best_order,
        "best_aic": float(best_fit.aic),
        "resid": resid,
        "resid_mean": float(resid.mean()),
        "resid_std": float(resid.std()),
        "lb_lag": lb_lag,
        "lb_stat": lb_stat,
        "lb_pval": lb_pval,
        "resid_acf": resid_acf,
        "val_naive": val_naive,
        "val_arima": val_arima,
        "naive_mae": naive_mae,
        "naive_rmse": naive_rmse,
        "arima_mae": arima_mae,
        "arima_rmse": arima_rmse,
        "n_val_obs": n_val_obs,
        "val_comparison_df": val_comparison_df,
        "val_metrics_df": val_metrics_df,
        "selected_model_type": selected_model_type,
        "selected_model_name": selected_model_name,
        "winner_reason": winner_reason,
        "test_pred": test_pred,
        "test_mae": test_mae,
        "test_rmse": test_rmse,
        "n_test_obs": n_test_obs,
        "test_results_df": test_results_df,
        "fc_mean": fc_mean,
        "fc_lower": fc_lower,
        "fc_upper": fc_upper,
        "forecast_df": forecast_df,
        "ci_pct": ci_pct,
        "last_obs": last_obs,
        "last_train_date": train_obs.index[-1].strftime("%Y-%m"),
        "last_train_price": float(train_obs.iloc[-1]),
    }


def run_full_modeling(
    ts_monthly: pd.Series,
    horizon: int = 3,
    arima_mode: str = "Auto (Best Train AIC)",
    manual_order: tuple[int, int, int] = (1, 1, 1),
    ci_level: float = 0.95,
) -> dict:
    """Public wrapper converting a pandas Series into hashable tuples for Streamlit caching."""
    if ts_monthly.empty:
        return {"ready": False, "reason": "No observations available for the selected series."}
    dates_iso = tuple(ts_monthly.index.strftime("%Y-%m-%d").tolist())
    values = tuple(None if pd.isna(v) else float(v) for v in ts_monthly.tolist())
    return _run_modeling_cached(dates_iso, values, int(horizon), arima_mode, tuple(manual_order), float(ci_level))


def run_rice_vs_beans_comparison(
    df: pd.DataFrame,
    province: str,
    market: str,
    pricetype: str,
    horizon: int = 3,
    ci_level: float = 0.95,
) -> dict:
    """Compare all 3 rice and bean commodities side-by-side for a market, falling back to national medians if sparse."""
    mkt_df = df[
        (df["admin1"] == province)
        & (df["market"] == market)
        & (df["pricetype"] == pricetype)
        & (df["commodity"].isin(TARGET_COMMODITIES))
    ].copy()

    available = [c for c in TARGET_COMMODITIES if c in mkt_df["commodity"].unique()]
    missing = [c for c in TARGET_COMMODITIES if c not in available]
    use_fallback = len(available) < 2

    suggested_markets = []
    if use_fallback:
        scope_label = f"Cambodia-Wide Monthly Median ({pricetype})"
        pt_df = df[(df["pricetype"] == pricetype) & (df["commodity"].isin(TARGET_COMMODITIES))]
        mkt_mat = pt_df.groupby(["admin1", "market", "commodity"]).size().unstack("commodity")
        complete_pt = mkt_mat.dropna() if mkt_mat.shape[1] == len(TARGET_COMMODITIES) else pd.DataFrame()
        if not complete_pt.empty:
            prov_comp = complete_pt[complete_pt.index.get_level_values(0) == province]
            source = prov_comp if not prov_comp.empty else complete_pt
            top_s = source.assign(_m=source.min(axis=1), _t=source.sum(axis=1)).sort_values(["_m", "_t"], ascending=False).head(5)
            suggested_markets = [f"{m} ({p})" for p, m in top_s.index]

        target_map = {}
        for comm in TARGET_COMMODITIES:
            sub = pt_df[pt_df["commodity"] == comm]
            if not sub.empty:
                med_df = sub.groupby("date", as_index=False)["price"].median()
                med_df["unit"] = "KG"
                med_df["currency"] = "KHR"
                med_df["priceflag"] = "median"
                target_map[comm] = med_df
    else:
        scope_label = f"{market}, {province} ({pricetype})"
        target_map = {comm: mkt_df[mkt_df["commodity"] == comm] for comm in available}

    comp_results = {}
    summary_rows = []
    fc_table_dict = {}

    for comm, sub in target_map.items():
        prep = build_monthly_series(sub, f"{comm} - {scope_label}")
        ts_m = prep["ts_monthly"]
        ts_obs = prep["ts_observed"]
        mean_p = float(ts_obs.mean())
        std_p = float(ts_obs.std()) if len(ts_obs) > 1 else 0.0
        cv_pct = (std_p / mean_p * 100.0) if mean_p != 0 else np.nan
        last_obs = float(ts_obs.iloc[-1])

        model_res = run_full_modeling(ts_m, horizon=horizon, arima_mode="Auto (Best Train AIC)", ci_level=ci_level)
        entry = {
            "ts_monthly": ts_m,
            "ts_observed": ts_obs,
            "observed": len(ts_obs),
            "missing": len(prep["missing_months"]),
            "start": ts_obs.index[0].strftime("%Y-%m"),
            "end": ts_obs.index[-1].strftime("%Y-%m"),
            "mean": mean_p,
            "std": std_p,
            "cv_pct": cv_pct,
            "last_obs": last_obs,
            "model": model_res,
        }
        comp_results[comm] = entry

        if model_res.get("ready"):
            fc_avg = float(model_res["fc_mean"].mean())
            exp_chg = ((fc_avg - last_obs) / last_obs * 100.0) if last_obs != 0 else np.nan
            fc_table_dict[comm] = pd.Series(
                np.round(model_res["fc_mean"].values, 2),
                index=model_res["fc_mean"].index.strftime("%Y-%m"),
            )
            summary_rows.append({
                "Commodity": comm,
                "Obs Months": len(ts_obs),
                "Date Range": f"{entry['start']} to {entry['end']}",
                "Mean (KHR/KG)": round(mean_p, 2),
                "Std Dev": round(std_p, 2),
                "CV (%)": round(cv_pct, 2),
                "Train d": str(model_res["d_order"]),
                "Val Naive RMSE": round(model_res["naive_rmse"], 2),
                "Val ARIMA RMSE": round(model_res["arima_rmse"], 2),
                "Selected Model": model_res["selected_model_name"],
                "Test MAE": round(model_res["test_mae"], 2),
                "Test RMSE": round(model_res["test_rmse"], 2),
                "Last Obs": round(last_obs, 2),
                f"{horizon}-Mo Avg Forecast": round(fc_avg, 2),
                "Expected Chg (%)": round(exp_chg, 2),
            })
        else:
            summary_rows.append({
                "Commodity": comm,
                "Obs Months": len(ts_obs),
                "Date Range": f"{entry['start']} to {entry['end']}",
                "Mean (KHR/KG)": round(mean_p, 2),
                "Std Dev": round(std_p, 2),
                "CV (%)": round(cv_pct, 2),
                "Train d": "N/A",
                "Val Naive RMSE": np.nan,
                "Val ARIMA RMSE": np.nan,
                "Selected Model": "Insufficient data",
                "Test MAE": np.nan,
                "Test RMSE": np.nan,
                "Last Obs": round(last_obs, 2),
                f"{horizon}-Mo Avg Forecast": np.nan,
                "Expected Chg (%)": np.nan,
            })

    summary_df = pd.DataFrame(summary_rows)
    combined_fc_df = pd.DataFrame(fc_table_dict)
    if not combined_fc_df.empty:
        combined_fc_df.index.name = "Forecast Month"
        combined_fc_df = combined_fc_df.reset_index()

    return {
        "scope_label": scope_label,
        "use_fallback": use_fallback,
        "missing_in_market": missing,
        "suggested_markets": suggested_markets,
        "comp_results": comp_results,
        "summary_df": summary_df,
        "combined_fc_df": combined_fc_df,
    }
