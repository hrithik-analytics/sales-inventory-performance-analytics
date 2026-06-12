CREATE DATABASE IF NOT EXISTS sales_inventory_analytics;
USE sales_inventory_analytics;

CREATE TABLE sales_inventory (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    region VARCHAR(50) NOT NULL,
    channel VARCHAR(30) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_price DECIMAL(12, 2) NOT NULL,
    unit_cost DECIMAL(12, 2) NOT NULL,
    quantity INT NOT NULL,
    discount_pct DECIMAL(5, 4) NOT NULL,
    stock_on_hand INT NOT NULL,
    reorder_level INT NOT NULL,
    lead_time_days INT NOT NULL,
    supplier VARCHAR(100) NOT NULL,
    gross_revenue DECIMAL(14, 2) NOT NULL,
    discount_amount DECIMAL(14, 2) NOT NULL,
    revenue DECIMAL(14, 2) NOT NULL,
    cost DECIMAL(14, 2) NOT NULL,
    profit DECIMAL(14, 2) NOT NULL,
    profit_margin_pct DECIMAL(8, 2) NOT NULL,
    inventory_value DECIMAL(14, 2) NOT NULL,
    inventory_status VARCHAR(20) NOT NULL,
    month CHAR(7) NOT NULL,
    INDEX idx_order_date (order_date),
    INDEX idx_product (product_id),
    INDEX idx_category_region (category, region)
);

