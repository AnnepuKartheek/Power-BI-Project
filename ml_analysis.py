"""Explainable sales prediction using a leakage-aware scikit-learn pipeline.

Run:
    python ml_analysis.py --orders Orders.csv --details Details.csv --output-dir ml_outputs

The target is transaction-line Amount. Results are predictive diagnostics for this
small portfolio dataset, not a production forecasting system.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


CATEGORICAL_FEATURES = ["Category", "Sub-Category", "PaymentMode", "State", "City"]
NUMERIC_FEATURES = ["Quantity"]
TARGET = "Amount"


def load_model_data(orders_path: Path, details_path: Path) -> tuple[pd.DataFrame, pd.Series]:
    """Load, validate and join order-level context to transaction-line data."""
    orders = pd.read_csv(orders_path)
    details = pd.read_csv(details_path)
    required_orders = {"Order ID", "State", "City"}
    required_details = {"Order ID", TARGET, *NUMERIC_FEATURES, *CATEGORICAL_FEATURES[:3]}
    missing_orders = required_orders - set(orders.columns)
    missing_details = required_details - set(details.columns)
    if missing_orders or missing_details:
        raise ValueError(
            f"Missing columns — Orders: {sorted(missing_orders)}; "
            f"Details: {sorted(missing_details)}"
        )
    if orders["Order ID"].duplicated().any():
        raise ValueError("Orders.csv must contain one row per Order ID.")
    data = details.merge(
        orders[["Order ID", "State", "City"]],
        on="Order ID",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    if data["_merge"].ne("both").any():
        raise ValueError("Some detail rows do not match an order.")
    data = data.drop(columns="_merge")
    for column in [TARGET, *NUMERIC_FEATURES]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[[TARGET, *NUMERIC_FEATURES]].isna().any().any():
        raise ValueError("Target/features contain missing or non-numeric values.")
    if not np.isfinite(data[[TARGET, *NUMERIC_FEATURES]].to_numpy(dtype=float)).all():
        raise ValueError("Target/features contain non-finite values.")
    if (data["Quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")
    for column in CATEGORICAL_FEATURES:
        data[column] = data[column].astype("string").str.strip()
        if data[column].isna().any() or data[column].eq("").any():
            raise ValueError(f"{column} contains missing or blank values.")
    return data[CATEGORICAL_FEATURES + NUMERIC_FEATURES], data[TARGET]


def build_model() -> Pipeline:
    """Build preprocessing and regression as one pipeline to avoid leakage."""
    preprocessing = ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
            ("numeric", "passthrough", NUMERIC_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            (
                "model",
                RandomForestRegressor(
                    n_estimators=300,
                    min_samples_leaf=2,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def run_analysis(orders_path: Path, details_path: Path, output_dir: Path) -> pd.DataFrame:
    X, y = load_model_data(orders_path, details_path)
    if len(X) < 20:
        raise ValueError("At least 20 transaction rows are required for a train/test split.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    baseline = DummyRegressor(strategy="median")
    baseline.fit(X_train, y_train)
    model = build_model()
    model.fit(X_train, y_train)

    baseline_predictions = baseline.predict(X_test)
    predictions = model.predict(X_test)
    metrics = pd.DataFrame(
        [
            {
                "Model": "Median baseline",
                "MAE": mean_absolute_error(y_test, baseline_predictions),
                "RMSE": np.sqrt(mean_squared_error(y_test, baseline_predictions)),
                "R2": r2_score(y_test, baseline_predictions),
            },
            {
                "Model": "Random forest",
                "MAE": mean_absolute_error(y_test, predictions),
                "RMSE": np.sqrt(mean_squared_error(y_test, predictions)),
                "R2": r2_score(y_test, predictions),
            },
        ]
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(output_dir / "model_metrics.csv", index=False)
    pd.DataFrame(
        {"actual_amount": y_test.to_numpy(), "predicted_amount": predictions}
    ).to_csv(output_dir / "test_predictions.csv", index=False)

    importance = permutation_importance(
        model,
        X_test,
        y_test,
        n_repeats=10,
        random_state=42,
        scoring="neg_mean_absolute_error",
        n_jobs=-1,
    )
    importance_frame = pd.DataFrame(
        {
            "feature": X_test.columns,
            "permutation_importance_mean": importance.importances_mean,
            "permutation_importance_std": importance.importances_std,
        }
    ).sort_values("permutation_importance_mean", ascending=False)
    importance_frame.to_csv(output_dir / "permutation_importance.csv", index=False)

    ax = importance_frame.sort_values("permutation_importance_mean").plot(
        x="feature", y="permutation_importance_mean", kind="barh", legend=False
    )
    ax.set_title("Permutation Importance on Held-out Data")
    ax.set_xlabel("Decrease in model score when feature is shuffled")
    ax.set_ylabel("Input feature")
    plt.tight_layout()
    plt.savefig(output_dir / "permutation_importance.png", dpi=160)
    plt.close()
    print(metrics.to_string(index=False))
    print(f"Outputs saved to: {output_dir.resolve()}")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Explainable transaction amount regression.")
    parser.add_argument("--orders", type=Path, default=Path("Orders.csv"))
    parser.add_argument("--details", type=Path, default=Path("Details.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("ml_outputs"))
    args = parser.parse_args()
    run_analysis(args.orders, args.details, args.output_dir)


if __name__ == "__main__":
    main()
