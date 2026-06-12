-- 1. Monthly revenue, profit, margin, and units sold
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(revenue), 0) * 100, 2) AS profit_margin_pct,
    SUM(quantity) AS units_sold
FROM sales_inventory
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY sales_month;

-- 2. Top-performing products by revenue
SELECT
    product_name,
    category,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    SUM(quantity) AS units_sold
FROM sales_inventory
GROUP BY product_name, category
ORDER BY revenue DESC
LIMIT 10;

-- 3. Category contribution and profit margin
SELECT
    category,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(revenue) / SUM(SUM(revenue)) OVER () * 100, 2) AS revenue_share_pct,
    ROUND(SUM(profit) / NULLIF(SUM(revenue), 0) * 100, 2) AS profit_margin_pct
FROM sales_inventory
GROUP BY category
ORDER BY revenue DESC;

-- 4. Latest stock position and reorder alerts
WITH latest_snapshot AS (
    SELECT
        product_id,
        product_name,
        category,
        stock_on_hand,
        reorder_level,
        lead_time_days,
        supplier,
        ROW_NUMBER() OVER (
            PARTITION BY product_id
            ORDER BY order_date DESC, order_id DESC
        ) AS row_num
    FROM sales_inventory
)
SELECT
    product_name,
    category,
    stock_on_hand,
    reorder_level,
    lead_time_days,
    supplier,
    CASE
        WHEN stock_on_hand <= reorder_level THEN 'Reorder'
        WHEN stock_on_hand <= reorder_level * 1.5 THEN 'Watch'
        ELSE 'Healthy'
    END AS inventory_status
FROM latest_snapshot
WHERE row_num = 1
ORDER BY
    CASE
        WHEN stock_on_hand <= reorder_level THEN 1
        WHEN stock_on_hand <= reorder_level * 1.5 THEN 2
        ELSE 3
    END,
    stock_on_hand;

-- 5. Regional and channel sales performance
SELECT
    region,
    channel,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(AVG(revenue), 2) AS average_order_value
FROM sales_inventory
GROUP BY region, channel
ORDER BY revenue DESC;

-- 6. Products with low sales velocity and high average stock
SELECT
    product_name,
    category,
    SUM(quantity) AS units_sold,
    ROUND(AVG(stock_on_hand), 1) AS average_stock,
    ROUND(SUM(quantity) / NULLIF(AVG(stock_on_hand), 0), 2) AS turnover_proxy
FROM sales_inventory
GROUP BY product_name, category
HAVING turnover_proxy < 2.5
ORDER BY turnover_proxy, average_stock DESC;

