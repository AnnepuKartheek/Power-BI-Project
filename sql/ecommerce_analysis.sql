-- E-commerce Sales Analysis | MySQL 8.0+
-- Dataset: Orders.csv (order header) and Details.csv (transaction lines)
-- Import the CSVs into tables matching the schema below before running.
-- Monetary values are source dataset units; the source does not specify currency.
--
-- Suggested table structure:
-- CREATE TABLE orders (
--   order_id VARCHAR(50) PRIMARY KEY,
--   order_date DATE NOT NULL,
--   customer_name VARCHAR(255) NOT NULL,
--   state VARCHAR(100) NOT NULL,
--   city VARCHAR(100) NOT NULL
-- );
-- CREATE TABLE order_details (
--   detail_id BIGINT AUTO_INCREMENT PRIMARY KEY,
--   order_id VARCHAR(50) NOT NULL,
--   amount DECIMAL(14,2) NOT NULL,
--   profit DECIMAL(14,2) NOT NULL,
--   quantity DECIMAL(12,2) NOT NULL,
--   category VARCHAR(100) NOT NULL,
--   sub_category VARCHAR(100) NOT NULL,
--   payment_mode VARCHAR(100) NOT NULL,
--   CONSTRAINT fk_detail_order FOREIGN KEY (order_id) REFERENCES orders(order_id)
-- );
--
-- Map source headers as follows:
-- Orders: Order ID -> order_id; Order Date -> order_date;
-- CustomerName -> customer_name; State -> state; City -> city.
-- Details: Order ID -> order_id; Amount -> amount; Profit -> profit;
-- Quantity -> quantity; Category -> category; Sub-Category -> sub_category;
-- PaymentMode -> payment_mode.
-- Parse source dates in DD-MM-YYYY format during import.

-- 1. Executive KPI summary
SELECT
    ROUND(SUM(d.amount), 2) AS total_sales_amount,
    ROUND(SUM(d.profit), 2) AS total_profit,
    ROUND(SUM(d.quantity), 2) AS total_quantity,
    COUNT(DISTINCT o.order_id) AS distinct_orders,
    ROUND(SUM(d.amount) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_sales_per_order,
    ROUND(100 * SUM(d.profit) / NULLIF(SUM(d.amount), 0), 2) AS profit_margin_pct
FROM orders o
JOIN order_details d ON d.order_id = o.order_id;

-- 2. Category performance and profit margin
SELECT
    d.category,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    ROUND(SUM(d.quantity), 2) AS quantity,
    ROUND(100 * SUM(d.profit) / NULLIF(SUM(d.amount), 0), 2) AS profit_margin_pct
FROM order_details d
GROUP BY d.category
ORDER BY sales_amount DESC;

-- 3. Sub-category performance
SELECT
    d.category,
    d.sub_category,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    ROUND(SUM(d.quantity), 2) AS quantity
FROM order_details d
GROUP BY d.category, d.sub_category
ORDER BY sales_amount DESC;

-- 4. Monthly sales and profit trend
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS order_month,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    ROUND(100 * SUM(d.profit) / NULLIF(SUM(d.amount), 0), 2) AS profit_margin_pct
FROM orders o
JOIN order_details d ON d.order_id = o.order_id
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY order_month;

-- 5. State-level performance
SELECT
    o.state,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders o
JOIN order_details d ON d.order_id = o.order_id
GROUP BY o.state
ORDER BY sales_amount DESC;

-- 6. City-level performance
SELECT
    o.state,
    o.city,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders o
JOIN order_details d ON d.order_id = o.order_id
GROUP BY o.state, o.city
ORDER BY sales_amount DESC;

-- 7. Payment-mode performance
-- Distinct order counts can overlap when one order uses multiple payment modes.
SELECT
    d.payment_mode,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    SUM(d.quantity) AS quantity,
    COUNT(DISTINCT d.order_id) AS distinct_orders
FROM order_details d
GROUP BY d.payment_mode
ORDER BY sales_amount DESC;

-- 8. Top 10 customers by sales
SELECT
    o.customer_name,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit,
    COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders o
JOIN order_details d ON d.order_id = o.order_id
GROUP BY o.customer_name
ORDER BY sales_amount DESC, o.customer_name
LIMIT 10;

-- 9. Sales and profit by payment mode and category
SELECT
    d.category,
    d.payment_mode,
    ROUND(SUM(d.amount), 2) AS sales_amount,
    ROUND(SUM(d.profit), 2) AS profit
FROM order_details d
GROUP BY d.category, d.payment_mode
ORDER BY d.category, sales_amount DESC;

-- 10. Data-quality checks: duplicate order keys
SELECT order_id, COUNT(*) AS occurrences
FROM orders
GROUP BY order_id
HAVING COUNT(*) > 1;

-- 11. Data-quality checks: orphan transaction rows
SELECT d.order_id, COUNT(*) AS orphan_detail_rows
FROM order_details d
LEFT JOIN orders o ON o.order_id = d.order_id
WHERE o.order_id IS NULL
GROUP BY d.order_id;

-- 12. Data-quality checks: invalid measures
SELECT *
FROM order_details
WHERE amount IS NULL
   OR profit IS NULL
   OR quantity IS NULL
   OR quantity <= 0;

-- 13. Reconciliation: sales by category should sum to total sales
SELECT
    category,
    ROUND(SUM(amount), 2) AS category_sales
FROM order_details
GROUP BY category
WITH ROLLUP;
