-- One clean table for every question and for Tableau.
DROP VIEW IF EXISTS clean_sales;

CREATE VIEW clean_sales AS
SELECT
    t.order_date,
    CAST(strftime('%Y', t.order_date) AS INTEGER)            AS year,
    strftime('%Y-%m-01', t.order_date)                       AS month,
    m.market_name,
    m.zone,
    c.customer_name,
    c.customer_type,
    t.product_code,
    -- LEFT JOIN on products: many product codes are missing from the product table,
    -- and an INNER JOIN would silently delete their sales.
    COALESCE(p.product_type, 'Not in product table')         AS product_type,
    t.quantity,
    -- Two sales are in US dollars. Convert at an assumed 75 rupees. Their margin is already in rupees.
    CASE t.currency WHEN 'USD' THEN t.amount * 75 ELSE t.amount END AS revenue,
    t.margin
FROM transactions t
JOIN markets   m ON m.market_code   = t.market_code
JOIN customers c ON c.customer_code = t.customer_code
LEFT JOIN products p ON p.product_code = t.product_code
WHERE t.amount > 0 AND t.quantity > 0;
