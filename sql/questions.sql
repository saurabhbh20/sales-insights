-- name: 1. Is revenue falling? January to May of each year
-- June 2020 stops on the 26th, so only full months are compared.
SELECT year,
       ROUND(SUM(revenue) / 1e6, 1) AS revenue_m,
       SUM(quantity)                AS units,
       ROUND(100.0 * SUM(revenue) / LAG(SUM(revenue)) OVER (ORDER BY year) - 100, 1)   AS revenue_change_pct,
       ROUND(100.0 * SUM(quantity) / LAG(SUM(quantity)) OVER (ORDER BY year) - 100, 1) AS units_change_pct
FROM clean_sales
WHERE strftime('%m', order_date) BETWEEN '01' AND '05'
GROUP BY year;

-- name: 2. Which markets explain the fall? January to May, 2019 to 2020
WITH m AS (
    SELECT market_name,
           SUM(CASE WHEN year = 2019 THEN revenue ELSE 0 END) / 1e6 AS y2019,
           SUM(CASE WHEN year = 2020 THEN revenue ELSE 0 END) / 1e6 AS y2020
    FROM clean_sales
    WHERE strftime('%m', order_date) BETWEEN '01' AND '05' AND year IN (2019, 2020)
    GROUP BY market_name
)
SELECT market_name, ROUND(y2019, 1) AS revenue_2019_m, ROUND(y2020, 1) AS revenue_2020_m,
       ROUND(y2020 - y2019, 1) AS change_m, ROUND(100 * (y2020 / NULLIF(y2019, 0) - 1), 1) AS change_pct
FROM m ORDER BY y2020 - y2019;

-- name: 3. How much depends on a few customers?
WITH c AS (
    SELECT customer_name, SUM(revenue) AS revenue FROM clean_sales GROUP BY customer_name
)
SELECT RANK() OVER (ORDER BY revenue DESC)                             AS position,
       customer_name,
       ROUND(revenue / 1e6, 1)                                         AS revenue_m,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1)                AS share_pct,
       ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC) / SUM(revenue) OVER (), 1) AS running_share_pct
FROM c ORDER BY revenue DESC LIMIT 10;

-- name: 4. How much of each market is its biggest customer?
WITH mc AS (
    SELECT market_name, customer_name, SUM(revenue) AS revenue
    FROM clean_sales GROUP BY market_name, customer_name
), ranked AS (
    SELECT *, SUM(revenue) OVER (PARTITION BY market_name) AS market_revenue,
           ROW_NUMBER() OVER (PARTITION BY market_name ORDER BY revenue DESC) AS position
    FROM mc
)
SELECT market_name, ROUND(market_revenue / 1e6, 1) AS market_revenue_m,
       customer_name AS biggest_customer, ROUND(100.0 * revenue / market_revenue, 1) AS its_share_pct
FROM ranked WHERE position = 1 ORDER BY market_revenue DESC;

-- name: 5. Did the biggest customer cause the fall? January to May of each year
WITH g AS (
    SELECT year,
           SUM(CASE WHEN customer_name = 'Electricalsara Stores' THEN revenue ELSE 0 END) / 1e6 AS biggest,
           SUM(revenue) / 1e6 AS total
    FROM clean_sales
    WHERE strftime('%m', order_date) BETWEEN '01' AND '05'
    GROUP BY year
)
SELECT year, ROUND(biggest, 1) AS biggest_customer_m, ROUND(total - biggest, 1) AS everyone_else_m,
       ROUND(100 * biggest / total, 1) AS biggest_share_pct,
       ROUND(100 * ((total - biggest) / LAG(total - biggest) OVER (ORDER BY year) - 1), 1) AS everyone_else_change_pct
FROM g;
