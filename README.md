# Cambodia Rice & Bean Price Forecasting (Streamlit App)

A standalone, interactive **iOS Liquid Glass / Frosted Glass** Streamlit dashboard for comparative time series analysis and forecasting of Cambodian rice and bean market prices (`KHR / KG`).

> **Note:** This app runs **100% independently** from `app.py`, `src/*.py`, and `data/rice_beans_dataset.csv`—it does **not** depend on Jupyter or execute the notebook. The companion notebook (`notebooks/Rice_Bean_Project.ipynb`) is kept untouched for academic reference and model review.

## Features
- **iOS Glass Theme Switcher:** Toggle between **Light Frosted Glass** (projector-friendly) and **Dark Liquid Glass**.
- **6 Interactive Pages:**
  1. **Overview & Quality** — KPI cards, interactive Cambodia market map, data quality checks, commodity coverage, dataset schema & raw records explorer, and project scope/terms.
  2. **Exploratory Analysis** — historical price trend with adjustable moving average, yearly trend, calendar-month seasonality, and descriptive statistics.
  3. **Diagnostics (ADF / ACF)** — Augmented Dickey-Fuller stationarity tests (`d=0`, `d=1`), rolling mean/volatility, and interactive ACF/PACF stem charts.
  4. **Modeling & Forecast** — chronological Train/Validation/Test split, Naive vs. ARIMA (Auto AIC or Manual `(p, d, q)`), Ljung-Box residual diagnostics, one-time Test evaluation, multi-month forecast with confidence ribbon, and CSV download.
  5. **Rice vs. Beans Compare** — side-by-side comparison of `Rice (mixed, low quality)`, `Beans (yardlong, green)`, and `Bean (mung, dry)` (with automatic Cambodia-wide median fallback for sparse markets).
  6. **Summary & Model Guide** — live 8-point executive summary (`.md` download), model/methodology guide, limitations, and farmer decision-support takeaways.
- **Live Sidebar Parameters:** Province (auto-selects best-covered Market), Market, Commodity, Price Type (`Wholesale` / `Retail`), Forecast Horizon (`1–6` mo), ARIMA Mode (Auto vs. Manual `(p, d, q)`), Confidence Level (`95%` / `90%`), and Moving Average Window (`12` / `6` mo).

## Project Structure
```text
├── app.py                          # Standalone Streamlit entry point
├── src/
│   ├── styles.py                   # iOS Liquid/Frosted Glass CSS & UI components
│   ├── data_utils.py               # Cached CSV loading, prep, schema & summary helpers
│   ├── modeling.py                 # Leak-free ADF, ACF/PACF, Naive vs. ARIMA & comparison
│   └── charts.py                   # Transparent interactive Plotly visualizations
├── data/
│   └── rice_beans_dataset.csv      # Runtime dataset (12,332 rows, 2003–2026)
├── notebooks/
│   └── Rice_Bean_Project.ipynb     # Companion academic notebook (kept untouched)
├── .streamlit/config.toml          # Streamlit UI configuration
└── requirements.txt                # Python dependencies
```

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
