from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis import load_data, save_analysis


class EcommerceAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.orders_path = self.root / "Orders.csv"
        self.details_path = self.root / "Details.csv"

        pd.DataFrame(
            [
                ["O-1", "01-01-2018", "A", "State A", "City A"],
                ["O-2", "02-01-2018", "B", "State B", "City B"],
            ],
            columns=["Order ID", "Order Date", "CustomerName", "State", "City"],
        ).to_csv(self.orders_path, index=False)

        pd.DataFrame(
            [
                ["O-1", 100, 20, 2, "Electronics", "Phones", "Card"],
                ["O-1", 50, -5, 1, "Clothing", "Shirts", "COD"],
                ["O-2", 150, 30, 3, "Electronics", "Laptops", "Card"],
            ],
            columns=[
                "Order ID", "Amount", "Profit", "Quantity",
                "Category", "Sub-Category", "PaymentMode",
            ],
        ).to_csv(self.details_path, index=False)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_load_data_parses_dates_and_preserves_rows(self):
        orders, details = load_data(self.orders_path, self.details_path)
        self.assertEqual(len(orders), 2)
        self.assertEqual(len(details), 3)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(orders["Order Date"]))

    def test_orphan_detail_order_is_rejected(self):
        details = pd.read_csv(self.details_path)
        details.loc[0, "Order ID"] = "UNKNOWN"
        details.to_csv(self.details_path, index=False)
        with self.assertRaisesRegex(ValueError, "unmatched Order IDs"):
            load_data(self.orders_path, self.details_path)

    def test_duplicate_order_header_is_rejected(self):
        orders = pd.read_csv(self.orders_path)
        orders = pd.concat([orders, orders.iloc[[0]]], ignore_index=True)
        orders.to_csv(self.orders_path, index=False)
        with self.assertRaisesRegex(ValueError, "duplicate Order ID"):
            load_data(self.orders_path, self.details_path)

    def test_non_numeric_measure_is_rejected(self):
        details = pd.read_csv(self.details_path)
        details["Amount"] = details["Amount"].astype(str)
        details.loc[0, "Amount"] = "not-a-number"
        details.to_csv(self.details_path, index=False)
        with self.assertRaisesRegex(ValueError, "non-numeric"):
            load_data(self.orders_path, self.details_path)

    def test_blank_order_identifier_is_rejected(self):
        orders = pd.read_csv(self.orders_path)
        orders.loc[0, "Order ID"] = " "
        orders.to_csv(self.orders_path, index=False)
        with self.assertRaisesRegex(ValueError, "missing or blank"):
            load_data(self.orders_path, self.details_path)

    def test_invalid_date_is_rejected(self):
        orders = pd.read_csv(self.orders_path)
        orders.loc[0, "Order Date"] = "not-a-date"
        orders.to_csv(self.orders_path, index=False)
        with self.assertRaisesRegex(ValueError, "could not be parsed"):
            load_data(self.orders_path, self.details_path)

    def test_non_positive_quantity_is_rejected(self):
        details = pd.read_csv(self.details_path)
        details.loc[0, "Quantity"] = 0
        details.to_csv(self.details_path, index=False)
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            load_data(self.orders_path, self.details_path)

    def test_outputs_are_created_and_reconciled(self):
        orders, details = load_data(self.orders_path, self.details_path)
        output_dir = self.root / "outputs"
        save_analysis(orders, details, output_dir)
        expected = {
            "kpi_summary.csv",
            "category_performance.csv",
            "subcategory_performance.csv",
            "payment_mode_performance.csv",
            "monthly_performance.csv",
            "state_performance.csv",
            "customer_performance.csv",
            "sales_by_category.png",
            "monthly_sales_trend.png",
        }
        self.assertTrue(expected.issubset({p.name for p in output_dir.iterdir()}))
        kpis = pd.read_csv(output_dir / "kpi_summary.csv").set_index("KPI")["Value"]
        self.assertEqual(kpis["Total sales amount"], 300)
        self.assertEqual(kpis["Total profit"], 45)
        self.assertEqual(kpis["Total quantity"], 6)
        self.assertEqual(kpis["Distinct orders"], 2)

        payment = pd.read_csv(output_dir / "payment_mode_performance.csv")
        self.assertEqual(payment["Sales"].sum(), 300)

        customers = pd.read_csv(output_dir / "customer_performance.csv")
        self.assertEqual(customers["Sales"].sum(), 300)
        self.assertEqual(customers["Orders"].sum(), 2)

        category = pd.read_csv(output_dir / "category_performance.csv")
        self.assertIn("Profit Margin", category.columns)
        self.assertAlmostEqual(
            category.loc[category["Category"] == "Electronics", "Profit Margin"].iloc[0],
            50 / 250,
        )

        customers = pd.read_csv(output_dir / "customer_performance.csv")
        self.assertEqual(customers["Sales"].sum(), 300)
        self.assertEqual(customers["Orders"].sum(), 2)

        category = pd.read_csv(output_dir / "category_performance.csv")
        self.assertIn("Profit Margin", category.columns)
        self.assertAlmostEqual(
            category.loc[category["Category"] == "Electronics", "Profit Margin"].iloc[0],
            50 / 250,
        )


if __name__ == "__main__":
    unittest.main()
