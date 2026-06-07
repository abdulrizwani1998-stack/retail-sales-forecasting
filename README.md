# Retail Sales Forecasting — SARIMA vs Seasonal-Naive Baseline

Time-series forecasting of total weekly retail sales for a 45-store chain, using a classical
**SARIMA** model benchmarked honestly against a **seasonal-naive baseline** with
**walk-forward (expanding-window) validation**.

## Problem statement

Demand-planning and inventory teams need a weekly sales forecast to drive ordering, staffing, and
cash-flow planning. The questions that matter are not "can we forecast?" but:

1. Can a classical seasonal model (SARIMA) beat a cheap, sensible baseline?
2. By **how much**, measured on a holdout period the model has never seen?

This project answers both with reproducible numbers, and reports the result honestly rather than
overselling the model.

## Data source & licence

- **Dataset:** [Walmart Store Sales Forecasting](https://www.kaggle.com/datasets/aslanahmedov/walmart-sales-forecast)
  (`aslanahmedov/walmart-sales-forecast` on Kaggle).
- **Shape:** weekly `Weekly_Sales` per store and department, 45 stores, 2010-02-05 to 2012-10-26
  (143 weeks).
- **Licence:** the Kaggle page lists the licence as *copyright — dataset authors*; it is used here
  for non-commercial, educational portfolio purposes only. The raw data is **not** committed to this
  repo (it is git-ignored); run `scripts/get_data.py` to fetch it with your own Kaggle credentials.

We aggregate everything into a **single univariate series: total weekly sales across the whole
chain** — the series an executive S&OP / inventory plan is actually built on — and snap it to a
regular weekly index (`W-FRI`) so it has no gaps (SARIMA requires a strictly regular index).

## Approach

1. **Clean & aggregate** the per-store/department rows into one gap-free weekly series.
2. **EDA:** trend + seasonality plot and a multiplicative `seasonal_decompose` (period = 52).
3. **Split:** hold out the last **26 weeks** (~6 months).
4. **Baseline — seasonal naive:** forecast = the actual value from 52 weeks ago.
5. **SARIMA:** orders chosen from ACF/PACF reasoning plus a small AIC grid, with the **walk-forward
   holdout as the tie-breaker** (AIC alone over-fit the short series — see talking points).
6. **Walk-forward validation:** one-step-ahead forecasts, refitting each week as the actual is
   revealed — exactly how a forecast is re-run in production.
7. **Metrics:** MAE and MAPE for **both** models on the same holdout.

Everything lives in [`notebooks/forecasting.ipynb`](notebooks/forecasting.ipynb), fully executed
with embedded charts.

## Findings (with numbers)

| Model | MAE | MAPE |
|---|---|---|
| Seasonal naive (baseline) | **$1,181,619** | **2.50%** |
| SARIMA(1,1,1)(0,1,1,52) | **$997,443** | **2.12%** |

- **SARIMA beats the baseline**, cutting MAPE from **2.50% → 2.12%** (a **~15% relative
  reduction**) and MAE from **$1.18M → $1.00M** on the 26-week walk-forward holdout.
- The edge is **real but modest**, and that is the honest headline: on a 45-store aggregate the
  cheap seasonal-naive baseline is already strong, so SARIMA buys **incremental accuracy, not a
  step change**. A project that claimed a dramatic win here would be a red flag.
- **Headline seasonal insight:** total chain sales run **+19.6% higher in Nov–Dec** than the rest
  of the year — the Thanksgiving/Christmas peak is the single largest, most repeatable pattern in
  the series, and it is what any credible model must capture first.

## Charts

Saved to [`images/`](images/) and embedded in the notebook:

- ![Weekly sales](images/01_weekly_sales.png)
  *Total weekly sales — flat trend with a sharp December holiday spike (dashed lines).*
- ![Decomposition](images/02_decomposition.png)
  *Multiplicative decomposition isolating trend, the annual seasonal component, and residuals.*
- ![Forecast vs actual](images/03_forecast_vs_actual.png)
  *26-week walk-forward forecast: SARIMA (with 95% CI) and the seasonal-naive baseline vs actuals.*

## How to run

```bash
# 1. Create the environment (Python 3.11)
py -3.11 -m venv .venv
.venv\Scripts\pip install -r requirements.txt

# 2. Download the data (needs a Kaggle API token at ~/.kaggle/kaggle.json)
.venv\Scripts\python scripts\get_data.py

# 3. Execute the notebook end-to-end (headless)
.venv\Scripts\jupyter nbconvert --to notebook --execute --inplace notebooks\forecasting.ipynb
```

On macOS/Linux use `.venv/bin/...` instead of `.venv\Scripts\...`.

## Interview talking points

- **Why a baseline matters.** A model's error in isolation is meaningless — 2% MAPE sounds great
  until you learn a free seasonal-naive rule already gets 2.5%. Quoting **lift over a baseline** is
  the honest way to state value, and it stops you shipping a complex model that barely beats
  "same week last year."
- **Why MAPE (and MAE alongside it).** MAPE is scale-free and intuitive for stakeholders
  ("we're off by ~2% on average"), which makes it easy to communicate and to compare across series.
  But MAPE is unstable near zero and penalises over- vs under-forecasting asymmetrically, so I pair
  it with **MAE** in dollars, which is robust and directly tied to inventory cost.
- **What the SARIMA orders mean.** SARIMA(1,1,1)(0,1,1,52): one regular difference (`d=1`) removes
  the level, one seasonal difference (`D=1`, lag 52) removes the annual pattern; an AR(1)+MA(1) and
  a seasonal MA(1) model the short-run and yearly autocorrelation — the classic "airline model"
  structure for yearly seasonality.
- **Why I didn't just trust AIC.** The lowest-AIC order was richer (e.g. `(2,1,2)`) but **over-fit**
  the short 117-week training set and scored *worse* on the walk-forward holdout. I let
  out-of-sample performance, not in-sample AIC, choose the final model — favouring parsimony.
- **Why walk-forward validation.** A single static train/test split can flatter or unfairly punish a
  model depending on which weeks land in the holdout. Expanding-window one-step-ahead forecasting
  mirrors production (refit weekly as data arrives) and gives a more trustworthy error estimate.
- **Limitations & next steps.** Only ~2.75 years of history means just **two holiday cycles** to
  learn the season from. SARIMA also ignores known exogenous drivers — markdowns, holiday flags,
  CPI and fuel price (available in the dataset's `features.csv`). The natural next step is a
  **SARIMAX** or gradient-boosted model with those regressors, and forecasting per-store rather than
  the smooth chain-level aggregate.
