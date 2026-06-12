from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analytics import (  # noqa: E402
    category_performance,
    inventory_health,
    load_and_clean,
    monthly_performance,
    product_performance,
    summary_metrics,
)


RAW_DATA = ROOT / "data" / "raw" / "sales_inventory_transactions.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
DASHBOARD_DATA = ROOT / "docs" / "data.js"
DATABASE = ROOT / "data" / "sales_inventory.db"


def money(value: float) -> str:
    return f"INR {value:,.0f}"


def main() -> None:
    clean, quality = load_and_clean(RAW_DATA)
    summary = summary_metrics(clean)
    monthly = monthly_performance(clean)
    category = category_performance(clean)
    product = product_performance(clean)
    inventory = inventory_health(clean)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    DASHBOARD_DATA.parent.mkdir(parents=True, exist_ok=True)

    clean.to_csv(PROCESSED_DIR / "clean_sales_inventory.csv", index=False)
    monthly.to_csv(PROCESSED_DIR / "monthly_kpis.csv", index=False)
    category.to_csv(PROCESSED_DIR / "category_performance.csv", index=False)
    product.to_csv(PROCESSED_DIR / "product_performance.csv", index=False)
    inventory.to_csv(PROCESSED_DIR / "inventory_health.csv", index=False)

    with sqlite3.connect(DATABASE) as connection:
        clean.to_sql("sales_inventory", connection, if_exists="replace", index=False)
        monthly.to_sql("monthly_kpis", connection, if_exists="replace", index=False)
        category.to_sql("category_performance", connection, if_exists="replace", index=False)
        product.to_sql("product_performance", connection, if_exists="replace", index=False)

    dashboard_records = clean.copy()
    dashboard_records["order_date"] = dashboard_records["order_date"].dt.strftime("%Y-%m-%d")
    payload = dashboard_records[
        [
            "order_id",
            "order_date",
            "month",
            "region",
            "channel",
            "product_name",
            "category",
            "quantity",
            "revenue",
            "profit",
            "stock_on_hand",
            "reorder_level",
            "inventory_status",
        ]
    ].round(2)
    DASHBOARD_DATA.write_text(
        "window.SALES_DATA = "
        + json.dumps(payload.to_dict(orient="records"), separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )

    top_product = product.iloc[0]
    best_category = category.iloc[0]
    reorder_count = int((inventory["inventory_status"] == "Reorder").sum())
    executive_summary = f"""# Executive Summary

## Portfolio performance

- Revenue: {money(summary["total_revenue"])}
- Profit: {money(summary["total_profit"])}
- Profit margin: {summary["profit_margin_pct"]:.1f}%
- Units sold: {summary["units_sold"]:,}
- Orders analyzed: {summary["orders"]:,}

## Key findings

1. **{top_product["product_name"]}** was the highest-revenue product at
   {money(float(top_product["revenue"]))}.
2. **{best_category["category"]}** contributed the most revenue at
   {money(float(best_category["revenue"]))}.
3. **{reorder_count} products** were at or below their reorder level in the
   latest inventory snapshot.
4. The project converted {quality["raw_rows"]:,} raw rows into
   {quality["clean_rows"]:,} validated transaction records after duplicate
   removal and missing-value handling.

## Recommended actions

- Prioritize replenishment for products flagged as `Reorder`, especially when
  supplier lead time exceeds seven days.
- Protect margin on high-revenue products by monitoring discount depth.
- Use category and regional trends to align purchase orders with demand.
- Review slow-moving products monthly and consider bundles or targeted offers.
"""
    (REPORTS_DIR / "executive_summary.md").write_text(executive_summary, encoding="utf-8")
    (REPORTS_DIR / "data_quality_report.json").write_text(
        json.dumps(quality, indent=2), encoding="utf-8"
    )
    (REPORTS_DIR / "summary_metrics.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    print(json.dumps({"quality": quality, "summary": summary}, indent=2))


if __name__ == "__main__":
    main()
