-- name: Sales with no matching product
SELECT COUNT(*) AS sales_rows,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM clean_sales), 1)         AS pct_of_rows,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM clean_sales), 1) AS pct_of_revenue,
       COUNT(DISTINCT product_code)                                            AS product_codes
FROM clean_sales
WHERE product_type = 'Not in product table';

-- name: Sales not in rupees
SELECT currency, COUNT(*) AS sales_rows, SUM(amount) AS amount
FROM transactions WHERE currency <> 'INR' GROUP BY currency;

-- name: Market names with more than one code
SELECT market_name, GROUP_CONCAT(market_code, ', ') AS codes
FROM markets GROUP BY market_name HAVING COUNT(*) > 1;

-- name: Markets with no sales
SELECT m.market_name FROM markets m
LEFT JOIN transactions t ON t.market_code = m.market_code
WHERE t.market_code IS NULL;

-- name: First and last sale
SELECT MIN(order_date) AS first_sale, MAX(order_date) AS last_sale FROM clean_sales;
