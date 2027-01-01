# Zepto SKU-level demand forecast

Forecast of weekly demand for one Mumbai dark-store cluster over the four weeks around Diwali 2025. All data is synthetic.

## Run order

```
pip install pandas numpy
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python run_sql.py sql/02_rank_forecast.sql
python backtest.py
python run_sql.py sql/03_cold_start.sql
python cold_start.py
```

Run `backtest.py` after `forecast.py`, because it adds the band columns to `outputs/forecast_next4w.csv`.

## A1. Clean

Output of `python clean_data.py`:

```
Before cleaning | rows: 30374 | distinct sku_id: 96
After rule 1 | rows: 30324 | distinct sku_id: 96
After rule 2 | rows: 30324 | distinct sku_id: 33
After rule 3 | rows: 30324 | distinct sku_id: 33
After rule 4 | rows: 30324 | distinct sku_id: 33
Values blanked by rule 4: 12
After rule 5 | rows: 30324 | distinct sku_id: 33
Blank units_sold in total: 254
```

## A2. Weekly table

`sql/01_weekly_demand.sql` writes `data/weekly_demand.csv` with 4,332 rows. The three SKUs launched on 8 September 2025 have 4 weeks each.

## A3. Data-quality log

| Rule | Rows affected | Check that proves the fix |
|---|---|---|
| 1. Drop exact duplicates | 50 removed | Rows go from 30,374 to 30,324 |
| 2. Trim and uppercase `sku_id` | 2,143 changed | Distinct SKU IDs go from 96 to 33 |
| 3. Price text to a whole number | 30,324 converted, 24,188 of them had "Rs." or "₹" | Every row converts to an integer, and each SKU has one price |
| 4. Blank values above 1,000 | 12 blanked | The script prints 12 |
| 5. Other blanks stay blank | 242 left as they were | 254 blanks in total (242 + 12) |

**Blank `units_sold`:**

- **Do I need this column?** Yes, it is what the forecast is built on.
- **What does a blank mean?** The day's sales were not recorded, or the entry was wrong.
- **Would filling it invent information?** Yes. Writing 0 would say nothing was sold, which we do not know, and it would pull the weekly figure down. The weekly figure uses the average of the days that were recorded.

## B2. Forecast for weeks 145 to 148

Output of `python forecast.py`:

```
Forecast rows: 120
                        forecast_units   value_inr
week_no festival_label
145     NaN                    17604.0   6908891.0
146     Diwali run-up          23751.0   9592995.0
147     Diwali                 29852.0  12222899.0
148     Post-Diwali            16501.0   6245979.0
Total units: 87707 | Total INR: 34970763
Cold-start SKUs left out:
sku_id                sku_name
SKU031 Dark Chocolate Gift Box
SKU032   Sugar-Free Mithai Box
SKU033       Eco Clay Diya Set
```

## B3. Top 3 SKUs by category

Output of `sql/02_rank_forecast.sql`:

```
     category  value_rank sku_id             sku_name  value_inr  share_pct
    Beverages           1 SKU025   Rose Sharbat 750ml    1009205       30.5
    Beverages           2 SKU024  Coconut Water 200ml     860389       26.0
    Beverages           3 SKU022   Filter Coffee 250g     760681       23.0
Diyas & Decor           1 SKU012   Rangoli Colour Set    1070670       37.1
Diyas & Decor           2 SKU011 Clay Diya Pack of 12     878183       30.4
Diyas & Decor           3 SKU015  Torana Door Hanging     363876       12.6
   Dry Fruits           1 SKU006         Almonds 500g    1938768       24.5
   Dry Fruits           2 SKU007         Cashews 500g    1894293       23.9
   Dry Fruits           3 SKU008         Raisins 500g    1609152       20.3
       Snacks           1 SKU016     Namkeen Mix 400g    1119986       36.6
       Snacks           2 SKU020  Masala Peanuts 200g     591581       19.4
       Snacks           3 SKU018          Chakli 250g     475725       15.6
      Staples           1 SKU029            Sugar 1kg    3449487       28.4
      Staples           2 SKU026     Sunflower Oil 1L    2982038       24.6
      Staples           3 SKU030           Ghee 500ml    2794611       23.0
       Sweets           1 SKU005     Rasgulla Tin 1kg    1582579       27.9
       Sweets           2 SKU004 Motichoor Ladoo 500g    1273620       22.5
       Sweets           3 SKU002      Soan Papdi 500g    1254076       22.1
```

## C1. Backtest

Output of `python backtest.py`, for origins 94, 113 and 134:

```
Backtest rows: 360
MAPE overall:
ape_model         8.81
ape_no_uplift    16.22
                 ape_model  ape_no_uplift
is_festive_week
0                     7.69           7.69
1                    10.39          28.17
               ape_model  ape_no_uplift
category
Beverages           7.93          11.05
Diyas & Decor      10.07          20.11
Dry Fruits         10.10          18.59
Snacks              8.70          16.27
Staples             8.17           9.21
Sweets              7.92          22.10
mu: 0.0192 | s: 0.1115
Within 1 s: 66.9 % (rule: 68%)
Within 2 s: 96.9 % (rule: 95%)
Actuals inside the band: 96.7 %
Band: forecast x 0.8007 to forecast x 1.2377
Lower units: 70225 | INR: 28000126
Upper units: 108558 | INR: 43284519
```

Each origin uses only the weeks up to itself. The rows are in `outputs/backtest.csv`.

## C2. Accuracy tables

| Group | Model MAPE | No-uplift MAPE |
|---|---|---|
| Overall | 8.81% | 16.22% |
| Non-festive weeks | 7.69% | 7.69% |
| Festive weeks | 10.39% | 28.17% |

- **Overall:** the festival multipliers cut the average error from 16.22% to 8.81%.
- **Festive or not:** all of the gain comes from festive weeks, because both forecasts are the same when there is no festival.

| Category | Model MAPE | No-uplift MAPE |
|---|---|---|
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

- **By category:** the model is better in all six, with the largest gain in Sweets and the smallest in Staples.

## C3. Accuracy band

| Measure | Value |
|---|---|
| Mean error (mu) | 0.0192 |
| Standard deviation (s) | 0.1115 |
| Within 1 s | 66.9%, against 68% |
| Within 2 s | 96.9%, against 95% |
| Actuals inside the band | 96.7% |
| Band | forecast x 0.8007 to forecast x 1.2377 |

**Verdict:** the errors follow the empirical rule closely and 96.7% of actuals fall inside the band, so it is reasonable to use for ordering. `lower_units` and `upper_units` are in `outputs/forecast_next4w.csv`.

## D1 to D3. AI-assisted check

D1 and D3 are in `ai/prompt_library.md`. D2 is in `ai/draft_audit.md`.

## E1. Decision memo

See `docs/decision_memo.md`.

## E2. Model card

**What it forecasts:** weekly units and INR value for 30 core SKUs in weeks 145 to 148 (6 October to 2 November 2025).

**Data:** synthetic daily sales for 144 whole weeks, 2 January 2023 to 5 October 2025.

**Method:**

1. Turn cleaned daily sales into weekly units.
2. Baseline: average the non-festive weeks among the last 12 weeks.
3. Festive ratio: divide each past festive week by its own baseline.
4. Multiplier: average the ratios by category and festival.
5. Forecast: baseline times multiplier, or times 1 when there is no festival.

**Accuracy:** the average error over 360 backtest rows is 8.81%, against 16.22% without uplift. It is 10.39% in festive weeks and 7.69% in other weeks. The band is forecast x 0.8007 to forecast x 1.2377, and 96.7% of backtest actuals fell inside it.

**Drift risks:**

| Risk | Metric to watch | Re-fit when |
|---|---|---|
| The forecast gets worse overall | Average ape of the latest 4 weeks | Above 13.2% (1.5 times 8.81%) |
| Festivals behave differently | Actual festive ratio against the multiplier, by category | More than 20% apart |
| Normal demand moves | Share of actuals inside the band over the latest 4 weeks | Below 90% |

**Limitations:**

- The data is synthetic.
- Each festival has only two or three past occurrences, so the multipliers rest on few examples.
- The baseline is an average of past weeks, so it runs slightly behind growing sales. Actuals were 1.9% above forecast on average.

## E3. Cold-start extension

**(a)** Output of `sql/03_cold_start.sql`:

```
sku_id                sku_name  non_festive_weeks
SKU031 Dark Chocolate Gift Box                  2
SKU032   Sugar-Free Mithai Box                  2
SKU033       Eco Clay Diya Set                  2
```

**(b) to (d)** Output of `python cold_start.py`:

```
Cold-start rows: 12 | Total INR: 4043766
sku_id  week_no festival_label  n_weeks  baseline_units  multiplier  forecast_units  price_inr  value_inr
SKU031      145            NaN        2           613.0        1.00          613.00        625  383125.00
SKU031      146  Diwali run-up        2           613.0        1.64         1002.43        625  626517.19
SKU031      147         Diwali        2           613.0        2.45         1499.44        625  937148.35
SKU031      148    Post-Diwali        2           613.0        0.71          434.91        625  271820.20
SKU032      145            NaN        2           505.5        1.00          505.50        480  242640.00
SKU032      146  Diwali run-up        2           505.5        1.64          826.63        480  396784.68
SKU032      147         Diwali        2           505.5        2.45         1236.49        480  593513.02
SKU032      148    Post-Diwali        2           505.5        0.71          358.64        480  172148.65
SKU033      145            NaN        2           304.5        1.00          304.50        185   56332.50
SKU033      146  Diwali run-up        2           304.5        2.37          720.90        185  133367.11
SKU033      147         Diwali        2           304.5        3.35         1020.02        185  188704.24
SKU033      148    Post-Diwali        2           304.5        0.74          225.22        185   41665.35
Navratri check:
sku_id  week_no  predicted  actual   ape
SKU031      143     764.78   886.0 13.68
SKU031      144     764.78   718.0  6.51
SKU032      143     630.66   804.0 21.56
SKU032      144     630.66   791.0 20.27
SKU033      143     337.40   409.0 17.51
SKU033      144     337.40   370.0  8.81
Mean ape: 14.72
Baseline intervals:
sku_id  n  baseline   sd   low  high
SKU031  2     613.0 59.4 530.7 695.3
SKU032  2     505.5 84.1 388.9 622.1
SKU033  2     304.5 43.1 244.7 364.3
```

**(c) Navratri check:** the average error is 14.72%, against 8.81% in the backtest, and five of the six predictions were too low. This is a generous check, because the Navratri multipliers already include weeks 143 and 144 for the 30 main SKUs.

**(d) How far to trust these forecasts:** The 30 main SKUs have at least 4 normal weeks each, while these three have only n = 2, so the lead should trust them much less. Order in small lots and review weekly. With n = 2, a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic.

## E4. AI log

See `AI_LOG.md`.
