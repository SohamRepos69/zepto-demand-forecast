-- E3: Which SKUs have fewer than 4 non-festive weeks in weeks 133 to 144?
SELECT
    m.sku_id,
    m.sku_name,
    COUNT(w.week_no) AS non_festive_weeks
FROM sku_master AS m
LEFT JOIN weekly_demand AS w
    ON m.sku_id = w.sku_id
    AND w.week_no BETWEEN 133 AND 144
    AND w.is_festive_week = 0
GROUP BY m.sku_id, m.sku_name
HAVING COUNT(w.week_no) < 4
ORDER BY m.sku_id;
