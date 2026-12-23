-- Which product types are rising or dying?
-- Compare the last 12 weeks to the SAME 12 weeks one year earlier,
-- so summer is compared to summer.
-- Use share of all sales, so a change in total H&M sales does not count as a trend.
WITH last_week AS (
    SELECT MAX(week_num) AS w FROM weekly_sales
),
totals AS (
    SELECT product_type_name,
           SUM(CASE WHEN week_num > w - 12 THEN units ELSE 0 END) AS units_now,
           SUM(CASE WHEN week_num > w - 64 AND week_num <= w - 52
                    THEN units ELSE 0 END) AS units_last_year
    FROM weekly_sales CROSS JOIN last_week
    WHERE product_type_name <> 'Unknown'
    GROUP BY product_type_name
),
shares AS (
    SELECT *,
           100.0 * units_now / SUM(units_now) OVER () AS share_now,
           100.0 * units_last_year / SUM(units_last_year) OVER () AS share_last_year
    FROM totals
)
SELECT product_type_name,
       units_last_year,
       units_now,
       ROUND(share_last_year, 2) AS share_last_year_pct,
       ROUND(share_now, 2) AS share_now_pct,
       ROUND(100.0 * (share_now / share_last_year - 1), 1) AS share_change_pct,
       RANK() OVER (ORDER BY share_now / share_last_year DESC) AS rise_rank
FROM shares
-- skip tiny categories, where a few sales look like a huge trend
WHERE share_last_year >= 0.5
ORDER BY rise_rank;
