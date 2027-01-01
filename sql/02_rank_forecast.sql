-- B3: Which 3 SKUs have the highest 4-week forecast value in each category?
WITH sku_value AS (
    SELECT m.category, f.sku_id, m.sku_name, SUM(f.value_inr) AS value_inr
    FROM forecast_next4w AS f
    JOIN sku_master AS m ON f.sku_id = m.sku_id
    GROUP BY m.category, f.sku_id, m.sku_name
),
ranked AS (
    SELECT
        category, sku_id, sku_name, value_inr,
        RANK() OVER (PARTITION BY category ORDER BY value_inr DESC) AS value_rank,
        100.0 * value_inr / SUM(value_inr) OVER (PARTITION BY category) AS share_pct
    FROM sku_value
)
SELECT category, value_rank, sku_id, sku_name,
       CAST(ROUND(value_inr) AS INTEGER) AS value_inr, ROUND(share_pct, 1) AS share_pct
FROM ranked
WHERE value_rank <= 3
ORDER BY category, value_rank;
