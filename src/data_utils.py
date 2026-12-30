"""Cached dataset loading, data quality checks, and NaN-preserving monthly series preparation."""

from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

TARGET_COMMODITIES = [
    "Rice (mixed, low quality)",
    "Beans (yardlong, green)",
    "Bean (mung, dry)",
]

COMMODITY_COLORS = {
    "Rice (mixed, low quality)": "#0ea5e9",
    "Beans (yardlong, green)": "#10b981",
    "Bean (mung, dry)": "#f59e0b",
}


@st.cache_data(show_spinner=False)
def load_dataset(csv_path: str = "data/rice_beans_dataset.csv") -> pd.DataFrame:
    """Load the Cambodian rice and bean market price CSV without modifying it."""
    path = Path(csv_path)
    if not path.is_file():
        alt = Path(__file__).resolve().parent.parent / "data" / "rice_beans_dataset.csv"
        path = alt
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def get_data_quality_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Run core data quality checks on the full dataset."""
    return pd.DataFrame({
        "Check Item": [
            "Total Records",
            "Missing Values (All Columns)",
            "Exact Duplicate Records",
            "Invalid / Unparseable Dates",
            "Non-Positive Prices (price <= 0)",
            "Available Provinces (admin1)",
            "Available Markets (market)",
            "Available Commodities",
            "Available Price Types",
            "Currencies",
            "Measurement Units",
            "Overall Date Coverage",
        ],
        "Result": [
            f"{len(df):,}",
            f"{int(df.isna().sum().sum()):,}",
            f"{int(df.duplicated().sum()):,}",
            f"{int(df['date'].isna().sum()):,}",
            f"{int((df['price'] <= 0).sum()):,}",
            str(df["admin1"].nunique()),
            str(df["market"].nunique()),
            str(df["commodity"].nunique()),
            ", ".join(sorted(df["pricetype"].dropna().unique())),
            ", ".join(sorted(df["currency"].dropna().unique())),
            ", ".join(sorted(df["unit"].dropna().unique())),
            f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}",
        ],
    })


def get_commodity_coverage(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Summarize record counts, geographic reach, dates, and series availability per market."""
    target_df = df[df["commodity"].isin(TARGET_COMMODITIES)].copy()
    coverage_df = (
        target_df.groupby(["commodity", "pricetype", "unit", "currency"])
        .agg(
            Records=("price", "size"),
            Provinces=("admin1", "nunique"),
            Markets=("market", "nunique"),
            Start_Date=("date", lambda s: s.min().strftime("%Y-%m-%d")),
            End_Date=("date", lambda s: s.max().strftime("%Y-%m-%d")),
            Min_Price_KHR=("price", "min"),
            Max_Price_KHR=("price", "max"),
        )
        .reset_index()
        .rename(columns={
            "commodity": "Commodity",
            "pricetype": "Price Type",
            "unit": "Unit",
            "currency": "Currency",
            "Start_Date": "Start Date",
            "End_Date": "End Date",
            "Min_Price_KHR": "Min (KHR)",
            "Max_Price_KHR": "Max (KHR)",
        })
    )

    max_possible = len(TARGET_COMMODITIES) * max(1, target_df["pricetype"].nunique())
    series_per_market = (
        target_df[["admin1", "market", "commodity", "pricetype"]]
        .drop_duplicates()
        .groupby(["admin1", "market"])
        .size()
    )
    dist_df = (
        series_per_market.value_counts()
        .sort_index()
        .reset_index()
    )
    dist_df.columns = [f"Available Series (Out of {max_possible})", "Number of Markets"]
    return coverage_df, dist_df, max_possible


def get_best_default_market(df: pd.DataFrame) -> tuple[str, str]:
    """Dynamically pick a (province, market) with full coverage across all target commodities & price types."""
    provinces = sorted(df["admin1"].dropna().unique().tolist())
    pricetypes = sorted(df["pricetype"].dropna().unique().tolist())
    target_df = df[df["commodity"].isin(TARGET_COMMODITIES)]

    counts = (
        target_df.groupby(["admin1", "market", "commodity", "pricetype"])
        .size()
        .unstack(["commodity", "pricetype"])
    )
    expected_cols = len(TARGET_COMMODITIES) * len(pricetypes)
    complete = counts.dropna() if counts.shape[1] == expected_cols else pd.DataFrame()
    if not complete.empty:
        best_pair = (
            complete.assign(_min=complete.min(axis=1), _tot=complete.sum(axis=1))
            .sort_values(["_min", "_tot"], ascending=False)
            .index[0]
        )
        return str(best_pair[0]), str(best_pair[1])

    fallback_prov = provinces[0]
    fallback_mkt = sorted(df.loc[df["admin1"] == fallback_prov, "market"].dropna().unique().tolist())[0]
    return fallback_prov, fallback_mkt


def pick_best_market_for_province(df: pd.DataFrame, province: str, commodity: str, pricetype: str) -> str:
    """Pick the best-covered market in a newly chosen province while keeping all markets selectable."""
    prov_markets = sorted(df.loc[df["admin1"] == province, "market"].dropna().unique().tolist())
    if not prov_markets:
        return ""
    prov_target = df[
        (df["admin1"] == province)
        & (df["commodity"].isin(TARGET_COMMODITIES))
        & (df["pricetype"] == pricetype)
    ]
    comm_counts = prov_target[prov_target["commodity"] == commodity].groupby("market").size()
    n_comms = prov_target.groupby("market")["commodity"].nunique()

    scored = [
        (int(n_comms.get(m, 0)), int(comm_counts.get(m, 0)), m)
        for m in prov_markets
    ]
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return scored[0][2]


def get_market_availability_table(df: pd.DataFrame, province: str, market: str) -> pd.DataFrame:
    """Return available target commodity x price-type series inside a specific market."""
    sub = df[
        (df["admin1"] == province)
        & (df["market"] == market)
        & (df["commodity"].isin(TARGET_COMMODITIES))
    ]
    if sub.empty:
        return pd.DataFrame()
    return (
        sub.groupby(["commodity", "pricetype"])
        .agg(
            Observations=("price", "size"),
            Start_Date=("date", lambda s: s.min().strftime("%Y-%m-%d")),
            End_Date=("date", lambda s: s.max().strftime("%Y-%m-%d")),
        )
        .reset_index()
        .rename(columns={
            "commodity": "Commodity",
            "pricetype": "Price Type",
            "Start_Date": "Start Date",
            "End_Date": "End Date",
        })
    )


def build_monthly_series(sub_df: pd.DataFrame, series_label: str) -> dict:
    """Build a regular Month-Start (MS) time series while preserving missing months as NaN."""
    if sub_df.empty:
        return {
            "ready": False,
            "ts_monthly": pd.Series(dtype=float),
            "ts_observed": pd.Series(dtype=float),
            "missing_months": [],
            "duplicate_months": 0,
            "prep_summary_df": pd.DataFrame(),
            "dup_df": pd.DataFrame(),
        }

    prep_df = sub_df.sort_values("date").copy()
    units_found = prep_df["unit"].dropna().unique().tolist()
    currencies_found = prep_df["currency"].dropna().unique().tolist()
    unit_status = f"{', '.join(units_found)} ({'OK' if units_found == ['KG'] else 'CHECK'})"
    currency_status = f"{', '.join(currencies_found)} ({'OK' if currencies_found == ['KHR'] else 'CHECK'})"

    observed_days = sorted(prep_df["date"].dt.day.unique().tolist())
    prep_df["year_month"] = prep_df["date"].dt.to_period("M")
    duplicate_months = int(prep_df["year_month"].duplicated().sum())

    if duplicate_months > 0:
        dup_df = prep_df[prep_df["year_month"].duplicated(keep=False)][["date", "price", "priceflag"]].copy()
        monthly_values = prep_df.groupby("year_month")["price"].mean()
    else:
        dup_df = pd.DataFrame()
        monthly_values = prep_df.set_index("year_month")["price"]

    full_range = pd.period_range(start=monthly_values.index.min(), end=monthly_values.index.max(), freq="M")
    ts_monthly = monthly_values.reindex(full_range)
    ts_monthly.index = ts_monthly.index.to_timestamp(how="start")
    ts_monthly.index.freq = "MS"
    ts_monthly.name = "price_khr"

    ts_observed = ts_monthly.dropna()
    missing_months = [dt.strftime("%Y-%m") for dt in ts_monthly[ts_monthly.isna()].index]

    prep_summary_df = pd.DataFrame({
        "Preparation Check": [
            "Selected Series",
            "Starting Date (Observed)",
            "Ending Date (Observed)",
            "Observation Day(s) of Month",
            "Total Calendar Months in Span",
            "Available Observed Months",
            "Missing Months Count (Kept as NaN)",
            "Duplicate Monthly Observations",
            "Measurement Unit Check (Expected: KG)",
            "Currency Check (Expected: KHR)",
        ],
        "Result": [
            series_label,
            prep_df["date"].min().strftime("%Y-%m-%d"),
            prep_df["date"].max().strftime("%Y-%m-%d"),
            ", ".join(str(d) for d in observed_days),
            str(len(ts_monthly)),
            str(len(ts_observed)),
            str(len(missing_months)),
            str(duplicate_months),
            unit_status,
            currency_status,
        ],
    })

    return {
        "ready": True,
        "ts_monthly": ts_monthly,
        "ts_observed": ts_observed,
        "missing_months": missing_months,
        "duplicate_months": duplicate_months,
        "prep_summary_df": prep_summary_df,
        "dup_df": dup_df,
    }


def compute_descriptive_stats(ts_observed: pd.Series) -> dict:
    """Calculate summary statistics on real observed monthly prices."""
    mean_p = float(ts_observed.mean())
    median_p = float(ts_observed.median())
    min_p = float(ts_observed.min())
    max_p = float(ts_observed.max())
    min_date = ts_observed.idxmin().strftime("%Y-%m")
    max_date = ts_observed.idxmax().strftime("%Y-%m")
    var_p = float(ts_observed.var()) if len(ts_observed) > 1 else 0.0
    std_p = float(ts_observed.std()) if len(ts_observed) > 1 else 0.0
    cv_pct = (std_p / mean_p * 100.0) if mean_p != 0 else np.nan

    stats_df = pd.DataFrame({
        "Statistic": [
            "Observed Months",
            "Mean Price (KHR/KG)",
            "Median Price (KHR/KG)",
            "Minimum Price (KHR/KG)",
            "Maximum Price (KHR/KG)",
            "Price Range (Max - Min)",
            "Variance (KHR^2)",
            "Standard Deviation (KHR/KG)",
            "Coefficient of Variation (%)",
        ],
        "Value": [
            f"{len(ts_observed)}",
            f"{mean_p:,.2f}",
            f"{median_p:,.2f}",
            f"{min_p:,.2f} (in {min_date})",
            f"{max_p:,.2f} (in {max_date})",
            f"{max_p - min_p:,.2f}",
            f"{var_p:,.2f}",
            f"{std_p:,.2f}",
            f"{cv_pct:.2f}%",
        ],
    })

    return {
        "mean": mean_p,
        "median": median_p,
        "min": min_p,
        "max": max_p,
        "min_date": min_date,
        "max_date": max_date,
        "range": max_p - min_p,
        "variance": var_p,
        "std": std_p,
        "cv_pct": cv_pct,
        "stats_df": stats_df,
    }


def get_dataset_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Return a clean schema table summarizing each column's type, sample value, and completeness."""
    return pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Sample Value": [
            df[col].iloc[0].strftime("%Y-%m-%d") if col == "date" and pd.notna(df[col].iloc[0]) else str(df[col].iloc[0])
            for col in df.columns
        ],
        "Non-Null Count": [f"{int(df[col].notna().sum()):,}" for col in df.columns],
    })


def format_executive_summary_markdown(
    series_label: str,
    prep: dict,
    stats: dict,
    model_res: dict,
    horizon: int,
) -> str:
    """Build a presentation-ready 8-point Markdown executive summary for download and display."""
    ts_obs = prep["ts_observed"]
    start_ym = ts_obs.index[0].strftime("%Y-%m")
    end_ym = ts_obs.index[-1].strftime("%Y-%m")
    missing_count = len(prep["missing_months"])

    fc_lines = "\n".join(
        f"  - **{row['Forecast Month']}:** {row['Estimated Price (KHR/KG)']:,.2f} KHR/KG"
        for _, row in model_res["forecast_df"].iterrows()
    )

    return f"""# Executive Summary — Cambodia Rice & Bean Price Forecasting

1. **Selected Series:** {series_label}
2. **Historical Coverage:** {start_ym} to {end_ym} ({len(ts_obs)} observed months; {missing_count} missing months kept as `NaN`)
3. **Historical Price Summary:** Mean = {stats['mean']:,.2f} KHR/KG | Median = {stats['median']:,.2f} | Min = {stats['min']:,.2f} ({stats['min_date']}) | Max = {stats['max']:,.2f} ({stats['max_date']}) | Std = {stats['std']:,.2f} | CV = {stats['cv_pct']:.1f}%
4. **Stationarity (Training Set Only):** ADF p-value = {model_res['train_adf_p']:.4f} → differencing order `d = {model_res['d_order']}`
5. **Validation Comparison ({horizon}-Month Horizon):** Naive Baseline (MAE = {model_res['naive_mae']:,.2f}, RMSE = {model_res['naive_rmse']:,.2f}) vs. ARIMA{model_res['best_order']} (MAE = {model_res['arima_mae']:,.2f}, RMSE = {model_res['arima_rmse']:,.2f})
6. **Selected Winning Model:** {model_res['selected_model_name']} ({model_res['arima_mode']})
7. **One-Time Reserved Test Evaluation:** MAE = {model_res['test_mae']:,.2f} KHR/KG | RMSE = {model_res['test_rmse']:,.2f} KHR/KG ({model_res['n_test_obs']} observed test month(s))
8. **Next {horizon}-Month Estimated Market Price Forecast:**
{fc_lines}

---
*Disclaimer: These values are statistical estimates of wholesale/retail market prices derived from historical data—not guaranteed future prices and not direct farm-gate prices.*
"""
