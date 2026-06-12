from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "customer_id",
    "region",
    "channel",
    "product_id",
    "product_name",
    "category",
    "unit_price",
    "unit_cost",
    "quantity",
    "discount_pct",
    "stock_on_hand",
    "reorder_level",
    "lead_time_days",
    "supplier",
}


def load_and_clean(path: str | Path) -> tuple[pd.DataFrame, dict[str, int]]:
    """Load transaction data, remove duplicates, and calculate financial fields."""
    raw = pd.read_csv(path)
    missing_columns = REQUIRED_COLUMNS.difference(raw.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    duplicate_rows = int(raw.duplicated(subset=["order_id"]).sum())
    missing_values = int(raw.isna().sum().sum())

    clean = raw.drop_duplicates(subset=["order_id"], keep="first").copy()
    clean["region"] = clean["region"].fillna("Unknown")
    clean["channel"] = clean["channel"].fillna("Unknown")
    clean["order_date"] = pd.to_datetime(clean["order_date"], errors="coerce")
    clean = clean.dropna(subset=["order_date", "product_id", "quantity"])

    numeric_columns = [
        "unit_price",
        "unit_cost",
        "quantity",
        "discount_pct",
        "stock_on_hand",
        "reorder_level",
        "lead_time_days",
    ]
    for column in numeric_columns:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
    clean = clean.dropna(subset=numeric_columns)

    clean = clean[(clean["quantity"] > 0) & (clean["unit_price"] > 0)]
    clean["gross_revenue"] = clean["unit_price"] * clean["quantity"]
    clean["discount_amount"] = clean["gross_revenue"] * clean["discount_pct"]
    clean["revenue"] = clean["gross_revenue"] - clean["discount_amount"]
    clean["cost"] = clean["unit_cost"] * clean["quantity"]
    clean["profit"] = clean["revenue"] - clean["cost"]
    clean["profit_margin_pct"] = np.where(
        clean["revenue"] > 0, clean["profit"] / clean["revenue"] * 100, 0
    )
    clean["inventory_value"] = clean["stock_on_hand"] * clean["unit_cost"]
    clean["inventory_status"] = np.select(
        [
            clean["stock_on_hand"] <= clean["reorder_level"],
            clean["stock_on_hand"] <= clean["reorder_level"] * 1.5,
        ],
        ["Reorder", "Watch"],
        default="Healthy",
    )
    clean["month"] = clean["order_date"].dt.to_period("M").astype(str)

    clean = clean.sort_values(["order_date", "order_id"]).reset_index(drop=True)
    report = {
        "raw_rows": int(len(raw)),
        "duplicate_order_ids_removed": duplicate_rows,
        "missing_values_resolved": missing_values,
        "clean_rows": int(len(clean)),
    }
    return clean, report


def summary_metrics(data: pd.DataFrame) -> dict[str, float]:
    revenue = float(data["revenue"].sum())
    profit = float(data["profit"].sum())
    return {
        "total_revenue": round(revenue, 2),
        "total_profit": round(profit, 2),
        "profit_margin_pct": round((profit / revenue * 100) if revenue else 0, 2),
        "units_sold": int(data["quantity"].sum()),
        "orders": int(data["order_id"].nunique()),
        "average_order_value": round(
            revenue / data["order_id"].nunique() if len(data) else 0, 2
        ),
    }


def monthly_performance(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby("month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .assign(
            profit_margin_pct=lambda frame: np.where(
                frame["revenue"] > 0,
                frame["profit"] / frame["revenue"] * 100,
                0,
            )
        )
        .round(2)
    )


def category_performance(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby("category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .assign(
            profit_margin_pct=lambda frame: np.where(
                frame["revenue"] > 0,
                frame["profit"] / frame["revenue"] * 100,
                0,
            )
        )
        .sort_values("revenue", ascending=False)
        .round(2)
    )


def product_performance(data: pd.DataFrame) -> pd.DataFrame:
    product = (
        data.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            average_stock=("stock_on_hand", "mean"),
            average_unit_cost=("unit_cost", "mean"),
        )
        .assign(
            profit_margin_pct=lambda frame: np.where(
                frame["revenue"] > 0,
                frame["profit"] / frame["revenue"] * 100,
                0,
            ),
            inventory_turnover=lambda frame: np.where(
                frame["average_stock"] * frame["average_unit_cost"] > 0,
                (frame["units_sold"] * frame["average_unit_cost"])
                / (frame["average_stock"] * frame["average_unit_cost"]),
                0,
            ),
        )
    )
    return product.sort_values("revenue", ascending=False).round(2)


def inventory_health(data: pd.DataFrame) -> pd.DataFrame:
    latest = (
        data.sort_values("order_date")
        .groupby(["product_id", "product_name", "category"], as_index=False)
        .tail(1)
    )
    latest = latest[
        [
            "product_id",
            "product_name",
            "category",
            "stock_on_hand",
            "reorder_level",
            "inventory_value",
            "inventory_status",
            "lead_time_days",
            "supplier",
        ]
    ].copy()
    status_order = {"Reorder": 0, "Watch": 1, "Healthy": 2}
    latest["status_order"] = latest["inventory_status"].map(status_order)
    return (
        latest.sort_values(["status_order", "stock_on_hand"])
        .drop(columns="status_order")
        .reset_index(drop=True)
        .round(2)
    )

