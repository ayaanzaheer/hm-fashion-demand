-- One row per customer for the A/B test planning.
-- pre_spend  = spend in the 8 weeks BEFORE the test window
-- post_spend = spend in the last 4 weeks (the test window)
-- Only customers who bought in the 8 weeks before the window are included.
-- That rule uses past data only, so the test could really be run this way.
WITH last_day AS (
    SELECT MAX(t_dat) AS d FROM transactions
)
SELECT customer_id,
       SUM(CASE WHEN t_dat <= d - 28 THEN price ELSE 0 END) AS pre_spend,
       SUM(CASE WHEN t_dat >  d - 28 THEN price ELSE 0 END) AS post_spend
FROM transactions CROSS JOIN last_day
WHERE t_dat > d - 84
GROUP BY customer_id
HAVING COUNT(CASE WHEN t_dat <= d - 28 THEN 1 END) > 0
-- fixed order so results are the same every run
ORDER BY customer_id;
