# Power BI Model Guide

## Recommended model

Use a star schema:

- `FactSalesInventory`: the cleaned transaction CSV.
- `DimDate`: a continuous calendar table related to `order_date`.
- `DimProduct`: unique product, category, supplier, price, and cost fields.
- `DimRegion`: unique region values.
- `DimChannel`: unique sales channels.

Relationships should be one-to-many from each dimension to the fact table.
Use single-direction filtering.

## Suggested report pages

1. **Executive Overview**
   - KPI cards: revenue, profit, margin, units sold, orders.
   - Monthly revenue and profit trend.
   - Revenue by category and region.
2. **Product Performance**
   - Top products by revenue and profit.
   - Product margin versus units sold.
   - Category and channel slicers.
3. **Inventory Health**
   - Reorder and watch-list cards.
   - Latest stock versus reorder level.
   - Supplier lead-time table.
4. **Regional Analysis**
   - Revenue and profit by region.
   - Channel mix by region.

## Data refresh

1. Replace the raw CSV with updated transaction data.
2. Run `python scripts/analyze.py`.
3. Refresh the Power BI model.

