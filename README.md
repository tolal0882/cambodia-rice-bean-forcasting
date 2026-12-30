# Cambodia Rice & Bean Price Forecasting

A standalone, macOS-inspired **Liquid Glass** Streamlit dashboard for comparative time series analysis and forecasting of Cambodian rice and bean market prices (`KHR / KG`).

> **Note:** Runs 100% independently from `app.py`, `src/*.py`, and `data/rice_beans_dataset.csv`. The companion notebook (`notebooks/Rice_Bean_Project.ipynb`) is kept untouched for academic reference.

## Views (4 Focused Pages)
1. **Dashboard** — Latest price, historical mean, volatility (CV%), `h`-month forecast, interactive Cambodia market map, series snapshot, CSV / `.md` exports, and a collapsible drawer for dataset quality, coverage, schema, and raw records.
2. **Explore & Diagnostics** — Tabbed view for **Trend & Seasonality** (historical + MA, yearly & monthly profiles, descriptive stats), **Stationarity (ADF)** (`d=0`, `d=1`, rolling mean/std), and **ACF & PACF** stem plots.
3. **Models & Evaluation** — Tabbed view for **Validation & Test** (Naive vs. ARIMA side-by-side + one-time reserved test), **Train / Val / Test Split**, and **ARIMA & Residuals** (AIC ranking + 3-panel Ljung-Box diagnostics).
4. **Rice vs. Beans** — Side-by-side comparison of `Rice (mixed, low quality)`, `Beans (yardlong, green)`, and `Bean (mung, dry)` across **Prices & Index**, **Seasonality**, and **Forecasts** (with automatic Cambodia-wide median fallback for sparse markets).

## Sidebar Controls
- **Market Selection:** Province (auto-picks best-covered Market), Market, Commodity, Price Type (`Wholesale` / `Retail`, kept separate)
- **Forecast Horizon:** `1–6` months
- **Advanced Parameters (collapsible):** ARIMA Mode (`Auto AIC` / `Manual (p, d, q)`), Confidence Interval (`95%` / `90%`), Moving Average Window (`12` / `6` mo), and Appearance (`Light Liquid Glass` / `Dark Liquid Glass`)

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
