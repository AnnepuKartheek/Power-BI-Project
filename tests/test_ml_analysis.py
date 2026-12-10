"""Tests for the explainable sales regression workflow."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from ml_analysis import run_analysis


class ExplainableMLTests(unittest.TestCase):
    def test_end_to_end_analysis_writes_metrics_and_explanations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            orders_path = root / "Orders.csv"
            details_path = root / "Details.csv"
            output_dir = root / "outputs"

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

            metrics = run_analysis(orders_path, details_path, output_dir)

            self.assertEqual(set(metrics["Model"]), {"Median baseline", "Random forest"})
            self.assertTrue((output_dir / "model_metrics.csv").exists())
            self.assertTrue((output_dir / "permutation_importance.csv").exists())
            self.assertTrue((output_dir / "test_predictions.csv").exists())
            self.assertTrue((output_dir / "permutation_importance.png").exists())


if __name__ == "__main__":
    unittest.main()
