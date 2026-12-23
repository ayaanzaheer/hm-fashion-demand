-- Trouser fit changes a lot with the seasons, so compare the same weeks
-- one year apart instead of the first and last month.
-- 'Full year' = last 52 weeks vs the 52 weeks before.
-- 'Last 12 weeks' = those weeks vs the same weeks a year (364 days) earlier.
WITH last_day AS (
    SELECT MAX(t_dat) AS d FROM transactions
),
sales AS (
    SELECT l.fit, date_diff('day', t.t_dat, d) AS days_ago
    FROM transactions t
    JOIN fit_labels l ON t.article_id = l.article_id
    CROSS JOIN last_day
),
periods AS (
    SELECT 'Full year' AS period, fit, days_ago >= 364 AS is_before
    FROM sales WHERE days_ago < 728
    UNION ALL
    SELECT 'Last 12 weeks', fit, days_ago >= 364
    FROM sales WHERE days_ago < 84 OR days_ago BETWEEN 364 AND 447
)
SELECT period,
       fit,
       ROUND(100.0 * SUM(CASE WHEN is_before THEN n ELSE 0 END)
             / SUM(SUM(CASE WHEN is_before THEN n ELSE 0 END)) OVER (PARTITION BY period), 1) AS before_pct,
       ROUND(100.0 * SUM(CASE WHEN NOT is_before THEN n ELSE 0 END)
             / SUM(SUM(CASE WHEN NOT is_before THEN n ELSE 0 END)) OVER (PARTITION BY period), 1) AS after_pct
FROM (SELECT period, fit, is_before, COUNT(*) AS n FROM periods GROUP BY ALL)
GROUP BY period, fit
ORDER BY period, fit;
