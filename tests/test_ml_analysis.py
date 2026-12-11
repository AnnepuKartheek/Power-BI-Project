"""Tests for the explainable sales regression workflow."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from ml_analysis import load_model_data, run_analysis


class ExplainableMLTests(unittest.TestCase):
    def _write_inputs(self, root: Path) -> tuple[Path, Path]:
        orders_path = root / "Orders.csv"
        details_path = root / "Details.csv"
        orders = pd.DataFrame(
            {
                "Order ID": [f"O{i:03d}" for i in range(30)],
                "State": ["State A" if i % 2 == 0 else "State B" for i in range(30)],
                "City": ["City A" if i % 3 == 0 else "City B" for i in range(30)],
            }
        )
        details = pd.DataFrame(
            {
                "Order ID": [f"O{i:03d}" for i in range(30)],
                "Amount": [float(100 + (i % 5) * 20 + i) for i in range(30)],
                "Quantity": [1 + (i % 4) for i in range(30)],
                "Category": ["A" if i % 2 == 0 else "B" for i in range(30)],
                "Sub-Category": ["X" if i % 3 == 0 else "Y" for i in range(30)],
                "PaymentMode": ["Card" if i % 2 == 0 else "Cash" for i in range(30)],
            }
        )
        orders.to_csv(orders_path, index=False)
        details.to_csv(details_path, index=False)
        return orders_path, details_path

    def test_end_to_end_analysis_writes_metrics_and_explanations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path, details_path = self._write_inputs(root)
            output_dir = root / "outputs"

            metrics = run_analysis(orders_path, details_path, output_dir)

            self.assertEqual(set(metrics["Model"]), {"Median baseline", "Random forest"})
            self.assertTrue((output_dir / "model_metrics.csv").exists())
            self.assertTrue((output_dir / "permutation_importance.csv").exists())
            self.assertTrue((output_dir / "test_predictions.csv").exists())
            self.assertTrue((output_dir / "permutation_importance.png").exists())

    def test_unmatched_order_id_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path, details_path = self._write_inputs(root)
            details = pd.read_csv(details_path)
            details.loc[0, "Order ID"] = "UNKNOWN"
            details.to_csv(details_path, index=False)

            with self.assertRaisesRegex(ValueError, "do not match an order"):
                load_model_data(orders_path, details_path)

    def test_non_positive_quantity_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path, details_path = self._write_inputs(root)
            details = pd.read_csv(details_path)
            details.loc[0, "Quantity"] = 0
            details.to_csv(details_path, index=False)

            with self.assertRaisesRegex(ValueError, "greater than zero"):
                load_model_data(orders_path, details_path)

    def test_non_numeric_target_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path, details_path = self._write_inputs(root)
            details = pd.read_csv(details_path, dtype={"Amount": "string"})
            details.loc[0, "Amount"] = "not-a-number"
            details.to_csv(details_path, index=False)

            with self.assertRaisesRegex(ValueError, "missing or non-numeric"):
                load_model_data(orders_path, details_path)

    def test_missing_category_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path, details_path = self._write_inputs(root)
            details = pd.read_csv(details_path)
            details.loc[0, "Category"] = None
            details.to_csv(details_path, index=False)

            with self.assertRaisesRegex(ValueError, "Category contains missing or blank"):
                load_model_data(orders_path, details_path)


if __name__ == "__main__":
    unittest.main()
