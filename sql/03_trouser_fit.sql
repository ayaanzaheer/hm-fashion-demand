-- The baggy vs skinny question.
-- Fit is not its own column, so read it from the product name and description.
-- An item that mentions both fits, or neither, goes in 'other'.
-- Adult departments only, since kids items follow different patterns.
CREATE OR REPLACE TABLE fit_labels AS
WITH fits AS (
    -- 'wide' and 'slim' must be next to 'leg' or 'fit' in the description,
    -- so a 'wide waistband' does not count as baggy
    SELECT article_id,
           regexp_matches(lower(prod_name), 'skinny|slim')
             OR regexp_matches(lower(coalesce(detail_desc, '')),
                               'skinny|slim[^.]{0,12}(leg|fit)') AS is_skinny,
           regexp_matches(lower(prod_name), 'wide|baggy|loose|relaxed')
             OR regexp_matches(lower(coalesce(detail_desc, '')),
                               'baggy|(wide|loose|relaxed)[^.]{0,12}(leg|fit)') AS is_baggy
    FROM articles
    WHERE product_type_name = 'Trousers'
      AND index_group_name IN ('Ladieswear', 'Menswear', 'Divided')
)
SELECT article_id,
       CASE WHEN is_skinny AND NOT is_baggy THEN 'skinny_slim'
            WHEN is_baggy AND NOT is_skinny THEN 'baggy_wide'
            ELSE 'other' END AS fit
FROM fits;

-- share of trouser sales by month
SELECT date_trunc('month', t.t_dat) AS month,
       COUNT(*) AS units,
       ROUND(100.0 * AVG(CASE WHEN fit = 'skinny_slim' THEN 1 ELSE 0 END), 2) AS skinny_slim_pct,
       ROUND(100.0 * AVG(CASE WHEN fit = 'baggy_wide' THEN 1 ELSE 0 END), 2) AS baggy_wide_pct
FROM transactions t
JOIN fit_labels l ON t.article_id = l.article_id
GROUP BY 1
-- drop months with only part of the data (first and last month)
HAVING COUNT(DISTINCT t.t_dat) >= 25
ORDER BY 1;
