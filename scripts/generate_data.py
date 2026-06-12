from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "raw" / "sales_inventory_transactions.csv"
RNG = np.random.default_rng(42)

PRODUCTS = [
    ("P001", "ApexBook 14", "Laptops", 64999, 51200, "Nova Systems"),
    ("P002", "ApexBook Pro", "Laptops", 84999, 66800, "Nova Systems"),
    ("P003", "WorkMate 15", "Laptops", 55999, 44200, "Orbit Tech"),
    ("P004", "Fusion Mouse", "Accessories", 1299, 610, "PeriWorks"),
    ("P005", "TypePro Keyboard", "Accessories", 2499, 1320, "PeriWorks"),
    ("P006", "Vision HD Webcam", "Accessories", 3299, 1850, "Vision Labs"),
    ("P007", "CoreX 16GB RAM", "Components", 4199, 3120, "Silicon Hub"),
    ("P008", "CoreX 32GB RAM", "Components", 7499, 5580, "Silicon Hub"),
    ("P009", "PowerMax 650W", "Components", 5899, 4210, "VoltEdge"),
    ("P010", "Swift SSD 1TB", "Storage", 6999, 4970, "DataForge"),
    ("P011", "Swift SSD 2TB", "Storage", 11999, 8820, "DataForge"),
    ("P012", "Vault HDD 4TB", "Storage", 8299, 6140, "DataForge"),
    ("P013", "LinkPro Router", "Networking", 4499, 2940, "NetAxis"),
    ("P014", "MeshWave Duo", "Networking", 8999, 6290, "NetAxis"),
    ("P015", "SwitchHub 8P", "Networking", 3799, 2470, "NetAxis"),
]

CATEGORY_WEIGHTS = {
    "Laptops": 0.16,
    "Accessories": 0.27,
    "Components": 0.22,
    "Storage": 0.20,
    "Networking": 0.15,
}
REGIONS = ["Tamil Nadu", "Karnataka", "Kerala", "Telangana"]
REGION_WEIGHTS = [0.42, 0.24, 0.19, 0.15]
CHANNELS = ["Retail", "Online", "Corporate"]
CHANNEL_WEIGHTS = [0.39, 0.36, 0.25]


def main() -> None:
    rows: list[dict[str, object]] = []
    stock = {product[0]: int(RNG.integers(45, 150)) for product in PRODUCTS}
    product_weights = np.array([CATEGORY_WEIGHTS[item[2]] for item in PRODUCTS])
    product_weights = product_weights / product_weights.sum()

    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    seasonal_weights = np.array(
        [1.0 + (date.month in {10, 11, 12}) * 0.45 + (date.month == 6) * 0.15 for date in dates]
    )
    seasonal_weights = seasonal_weights / seasonal_weights.sum()

    for index in range(768):
        product_index = int(RNG.choice(len(PRODUCTS), p=product_weights))
        product_id, product_name, category, unit_price, unit_cost, supplier = PRODUCTS[
            product_index
        ]
        order_date = pd.Timestamp(RNG.choice(dates, p=seasonal_weights))
        if category == "Laptops":
            quantity = int(RNG.choice([1, 1, 1, 2, 2, 3]))
        else:
            quantity = int(RNG.integers(1, 7))

        if stock[product_id] < quantity + 8:
            stock[product_id] += int(RNG.integers(65, 125))
        stock[product_id] -= quantity

        discount_pct = float(
            RNG.choice([0.0, 0.03, 0.05, 0.08, 0.10, 0.12], p=[0.23, 0.16, 0.25, 0.18, 0.12, 0.06])
        )
        reorder_level = {
            "Laptops": 18,
            "Accessories": 38,
            "Components": 28,
            "Storage": 25,
            "Networking": 22,
        }[category]
        rows.append(
            {
                "order_id": f"ORD-{index + 1:05d}",
                "order_date": order_date.date().isoformat(),
                "customer_id": f"CUST-{int(RNG.integers(1, 321)):04d}",
                "region": str(RNG.choice(REGIONS, p=REGION_WEIGHTS)),
                "channel": str(RNG.choice(CHANNELS, p=CHANNEL_WEIGHTS)),
                "product_id": product_id,
                "product_name": product_name,
                "category": category,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "quantity": quantity,
                "discount_pct": discount_pct,
                "stock_on_hand": stock[product_id],
                "reorder_level": reorder_level,
                "lead_time_days": int(RNG.integers(3, 15)),
                "supplier": supplier,
            }
        )

    data = pd.DataFrame(rows).sort_values(["order_date", "order_id"]).reset_index(drop=True)

    missing_indices = RNG.choice(data.index, size=8, replace=False)
    data.loc[missing_indices[:4], "region"] = np.nan
    data.loc[missing_indices[4:], "channel"] = np.nan

    duplicates = data.sample(12, random_state=42)
    raw = pd.concat([data, duplicates], ignore_index=True).sample(frac=1, random_state=42)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(OUTPUT, index=False)
    print(f"Generated {len(raw)} raw rows at {OUTPUT}")


if __name__ == "__main__":
    main()

