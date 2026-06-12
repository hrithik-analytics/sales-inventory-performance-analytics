# Power BI DAX Measures

Create a table named `SalesInventory` from
`data/processed/clean_sales_inventory.csv`, then add these measures.

```DAX
Total Revenue =
SUM(SalesInventory[revenue])

Total Cost =
SUM(SalesInventory[cost])

Total Profit =
SUM(SalesInventory[profit])

Profit Margin % =
DIVIDE([Total Profit], [Total Revenue], 0)

Units Sold =
SUM(SalesInventory[quantity])

Order Count =
DISTINCTCOUNT(SalesInventory[order_id])

Average Order Value =
DIVIDE([Total Revenue], [Order Count], 0)

Inventory Value =
SUM(SalesInventory[inventory_value])

Products to Reorder =
CALCULATE(
    DISTINCTCOUNT(SalesInventory[product_id]),
    SalesInventory[inventory_status] = "Reorder"
)

Revenue Previous Month =
CALCULATE(
    [Total Revenue],
    DATEADD('Date'[Date], -1, MONTH)
)

Revenue MoM % =
DIVIDE(
    [Total Revenue] - [Revenue Previous Month],
    [Revenue Previous Month],
    0
)

Revenue YTD =
TOTALYTD([Total Revenue], 'Date'[Date])
```

