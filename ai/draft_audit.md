# D2. Audit of the AI draft

The question was the Diwali-week uplift for 2024 by category: Diwali-week units divided by the average weekly units of the 12 weeks before it, excluding festive weeks.

## Draft result on the raw tables

```
     category  diwali_week_units  base_units  uplift
    Beverages             3415.0      3036.0    1.12
Diyas & Decor             1905.0      1280.0    1.49
   Dry Fruits             1953.0      1192.0    1.64
       Snacks             4829.0      3545.0    1.36
      Staples             4112.0      4034.0    1.02
       Sweets             2362.0      1600.0    1.48
```

## Defects found

| # | Defect | Proof | Fix |
|---|---|---|---|
| 1 | Wrong Diwali week | The calendar gives week 95 as "Diwali run-up" and week 96 as "Diwali" (query 1). The baseline window is one week off too | Use week 96, with weeks 84 to 95 as the 12 weeks before it |
| 2 | Festive weeks are inside the baseline | Weeks 86, 88, 92, 93 and 95 are festive (query 1), and the draft has no filter for them | Add `is_festive_week = 0` |
| 3 | Messy SKU IDs are lost in the join | 2,149 of 30,374 raw rows find no match in `sku_master` (query 2) | Trim and uppercase `sku_id` first |
| 4 | Entry errors are counted as sales | 12 values are above 1,000, the largest 8,294 (query 3). One is 4,347 units of SKU012 on 28 September 2024, in week 91, inside the baseline | Set values above 1,000 to blank |
| 5 | Duplicate rows are counted twice | 50 extra rows in the raw file (query 4). Only 1 falls in weeks 83 to 96, so it does not change the uplift at 2 decimals | Drop exact duplicates |
| 6 | Blank days count as zero sales | `SUM` skips blanks, so 24 blank days in weeks 83 to 96 (query 5) make those weeks look smaller | Use 7 times the average of the non-blank days |

## Proof queries

```sql
-- Query 1: which weeks around Diwali 2024 are festive?
SELECT DISTINCT week_no, festival_label
FROM calendar
WHERE week_no BETWEEN 83 AND 97 AND is_festive_week = 1;
```

```
 week_no   festival_label
      86   Raksha Bandhan
      88 Ganesh Chaturthi
      92         Navratri
      93         Navratri
      95    Diwali run-up
      96           Diwali
      97      Post-Diwali
```

```sql
-- Query 2: how many raw rows are lost in the join?
SELECT COUNT(*) AS raw_rows, SUM(CASE WHEN s.sku_id IS NULL THEN 1 ELSE 0 END) AS lost_rows
FROM raw_daily_sales AS d
LEFT JOIN sku_master AS s ON d.sku_id = s.sku_id;
```

```
 raw_rows  lost_rows
    30374       2149
```

```sql
-- Query 3: how many entry errors are there, and how large?
SELECT COUNT(*) AS entry_errors, MAX(units_sold) AS largest
FROM raw_daily_sales
WHERE units_sold > 1000;
```

```
 entry_errors  largest
           12   8294.0
```

```sql
-- Query 4: how many extra duplicate rows are there?
SELECT SUM(copies - 1) AS extra_rows
FROM (SELECT COUNT(*) AS copies FROM raw_daily_sales
      GROUP BY sale_date, sku_id, units_sold, selling_price);
```

```
 extra_rows
         50
```

```sql
-- Query 5: how many blank days are in weeks 83 to 96?
SELECT COUNT(*) AS blank_days
FROM raw_daily_sales AS d
JOIN calendar AS c ON d.sale_date = c.date
WHERE d.units_sold IS NULL AND c.week_no BETWEEN 83 AND 96;
```

```
 blank_days
         24
```

## Corrected query on the cleaned tables

```sql
WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
    FROM weekly_demand AS w
    JOIN sku_master AS s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category, ROUND(w.units) AS diwali_week_units, ROUND(b.base_units) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk AS w
JOIN base AS b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category
```

```
     category  diwali_week_units  base_units  uplift
    Beverages             3970.0      3383.0    1.17
Diyas & Decor             3033.0       942.0    3.22
   Dry Fruits             2689.0      1184.0    2.27
       Snacks             6813.0      3683.0    1.85
      Staples             5162.0      4060.0    1.27
       Sweets             3670.0      1493.0    2.46
```

## Before and after

| Category | Draft uplift | Corrected uplift |
|---|---|---|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The corrected values are higher in every category mainly because the draft measured the run-up week instead of Diwali week and left festive weeks in the baseline. Diyas & Decor moves the most, because the 4,347-unit entry error also inflated its baseline.
