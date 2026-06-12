from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analytics import load_and_clean, monthly_performance, summary_metrics


class AnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            {
                "order_id": "O-1",
                "order_date": "2025-01-01",
                "customer_id": "C-1",
                "region": "Tamil Nadu",
                "channel": "Retail",
                "product_id": "P-1",
                "product_name": "Product One",
                "category": "Storage",
                "unit_price": 1000,
                "unit_cost": 600,
                "quantity": 2,
                "discount_pct": 0.10,
                "stock_on_hand": 10,
                "reorder_level": 12,
                "lead_time_days": 5,
                "supplier": "Supplier A",
            },
            {
                "order_id": "O-2",
                "order_date": "2025-02-01",
                "customer_id": "C-2",
                "region": "Kerala",
                "channel": "Online",
                "product_id": "P-2",
                "product_name": "Product Two",
                "category": "Accessories",
                "unit_price": 500,
                "unit_cost": 250,
                "quantity": 1,
                "discount_pct": 0,
                "stock_on_hand": 30,
                "reorder_level": 10,
                "lead_time_days": 3,
                "supplier": "Supplier B",
            },
        ]

    def write_csv(self, rows: list[dict[str, object]]) -> Path:
        temporary = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        temporary.close()
        path = Path(temporary.name)
        pd.DataFrame(rows).to_csv(path, index=False)
        self.addCleanup(path.unlink, missing_ok=True)
        return path

    def test_cleaning_removes_duplicate_order_ids(self) -> None:
        path = self.write_csv(self.rows + [self.rows[0]])
        clean, quality = load_and_clean(path)
        self.assertEqual(len(clean), 2)
        self.assertEqual(quality["duplicate_order_ids_removed"], 1)

    def test_summary_metrics_calculate_revenue_and_profit(self) -> None:
        clean, _ = load_and_clean(self.write_csv(self.rows))
        summary = summary_metrics(clean)
        self.assertEqual(summary["total_revenue"], 2300.0)
        self.assertEqual(summary["total_profit"], 850.0)
        self.assertEqual(summary["units_sold"], 3)

    def test_monthly_performance_returns_two_months(self) -> None:
        clean, _ = load_and_clean(self.write_csv(self.rows))
        result = monthly_performance(clean)
        self.assertEqual(result["month"].tolist(), ["2025-01", "2025-02"])


if __name__ == "__main__":
    unittest.main()

