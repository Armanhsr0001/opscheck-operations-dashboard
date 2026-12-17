import sys
from pathlib import Path
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import REQUIRED_COLUMNS, build_business_summary, validate_data


class TestOpsCheck(unittest.TestCase):
    def setUp(self):
        self.valid_row = {
            "order_id": "ORD-0001",
            "order_date": "2026-12-01",
            "region": "North",
            "category": "Books",
            "quantity": 2,
            "unit_price": 100,
            "discount_pct": 10,
            "total_amount": 180,
            "payment_status": "Paid",
            "delivery_status": "Delivered",
        }

    def test_valid_row_is_accepted(self):
        result = validate_data(pd.DataFrame([self.valid_row]))
        self.assertEqual(len(result.clean_data), 1)
        self.assertEqual(len(result.flagged_data), 0)

    def test_incorrect_total_is_flagged(self):
        row = self.valid_row.copy()
        row["total_amount"] = 999
        result = validate_data(pd.DataFrame([row]))
        self.assertEqual(len(result.clean_data), 0)
        self.assertIn("Total amount mismatch", result.flagged_data.iloc[0]["issues"])

    def test_duplicate_ids_are_flagged_on_both_rows(self):
        row2 = self.valid_row.copy()
        row2["region"] = "South"
        result = validate_data(pd.DataFrame([self.valid_row, row2]))
        self.assertEqual(len(result.flagged_data), 2)
        self.assertTrue(result.flagged_data["issues"].str.contains("Duplicate order ID").all())

    def test_business_summary_uses_accepted_data(self):
        result = validate_data(pd.DataFrame([self.valid_row]))
        summary = build_business_summary(result.clean_data)
        self.assertEqual(summary["paid_orders"], 1)
        self.assertEqual(summary["paid_revenue"], 180.0)

    def test_missing_columns_raise_clear_error(self):
        with self.assertRaises(ValueError):
            validate_data(pd.DataFrame({"order_id": ["ORD-1"]}))


if __name__ == "__main__":
    unittest.main()
