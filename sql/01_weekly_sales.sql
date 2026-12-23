-- Turn 31M purchases into one row per product type per week.
-- Weeks are counted back from the last day, so every week is a full 7 days.
-- week_num 0 is the oldest full week.
CREATE OR REPLACE TABLE weekly_sales AS
WITH dates AS (
    SELECT MAX(t_dat) AS last_day, MIN(t_dat) AS first_day FROM transactions
),
span AS (
    SELECT last_day,
           (date_diff('day', first_day, last_day) + 1) // 7 AS n_weeks
    FROM dates
),
labeled AS (
    SELECT a.product_type_name,
           a.index_group_name,
           t.customer_id,
           t.price,
           s.n_weeks - 1 - (date_diff('day', t.t_dat, s.last_day) // 7) AS week_num,
           s.last_day,
           s.n_weeks
    FROM transactions t
    JOIN articles a ON t.article_id = a.article_id
    CROSS JOIN span s
)
SELECT product_type_name,
       week_num,
       MIN(last_day) - CAST((MIN(n_weeks) - 1 - week_num) * 7 + 6 AS INTEGER) AS week_start,
       COUNT(*) AS units,
       COUNT(DISTINCT customer_id) AS buyers,
       SUM(price) AS revenue
FROM labeled
WHERE week_num >= 0
GROUP BY product_type_name, week_num;
