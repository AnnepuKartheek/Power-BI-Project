"""Reproducible EDA for the e-commerce sales project.

Run from this folder:
    python analysis.py --orders Orders.csv --details Details.csv --output-dir outputs

The script does not assume a currency because the source data does not specify one.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ORDER_COLUMNS = {"Order ID", "Order Date", "CustomerName", "State", "City"}
DETAIL_COLUMNS = {
    "Order ID", "Amount", "Profit", "Quantity",
    "Category", "Sub-Category", "PaymentMode",
}


def load_data(orders_path: Path, details_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    orders = pd.read_csv(orders_path)
    details = pd.read_csv(details_path)

    missing_orders = ORDER_COLUMNS - set(orders.columns)
    missing_details = DETAIL_COLUMNS - set(details.columns)
    if missing_orders or missing_details:
        raise ValueError(
            f"Missing columns — Orders: {sorted(missing_orders)}; "
            f"Details: {sorted(missing_details)}"
        )

    orders["Order ID"] = orders["Order ID"].astype(str).str.strip()
    details["Order ID"] = details["Order ID"].astype(str).str.strip()
    orders["Order Date"] = pd.to_datetime(
        orders["Order Date"], format="%d-%m-%Y", errors="coerce"
    )

    for column in ["Amount", "Profit", "Quantity"]:
        details[column] = pd.to_numeric(details[column], errors="coerce")

    if orders["Order ID"].duplicated().any():
        raise ValueError("Orders.csv contains duplicate Order ID values.")
    if orders["Order Date"].isna().any():
        raise ValueError("Some order dates could not be parsed.")
    if details[["Amount", "Profit", "Quantity"]].isna().any().any():
        raise ValueError("Amount, Profit or Quantity contains missing/non-numeric values.")

    orphan_ids = set(details["Order ID"]) - set(orders["Order ID"])
    if orphan_ids:
        raise ValueError(f"Details.csv contains {len(orphan_ids)} unmatched Order IDs.")

    return orders, details


def save_analysis(orders: pd.DataFrame, details: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    merged = details.merge(orders, on="Order ID", how="left", validate="many_to_one")

    total_sales = details["Amount"].sum()
    total_profit = details["Profit"].sum()
    total_quantity = details["Quantity"].sum()
    total_orders = orders["Order ID"].nunique()

    kpis = pd.DataFrame(
        [
            ("Total sales amount", total_sales),
            ("Total profit", total_profit),
            ("Total quantity", total_quantity),
            ("Distinct orders", total_orders),
            ("Average sales amount per order", total_sales / total_orders if total_orders else 0),
            ("Profit margin", total_profit / total_sales if total_sales else 0),
        ],
        columns=["KPI", "Value"],
    )
    kpis.to_csv(output_dir / "kpi_summary.csv", index=False)

    category = (
        details.groupby("Category", as_index=False)
        .agg(Sales=("Amount", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
        .sort_values("Sales", ascending=False)
    )
    category.to_csv(output_dir / "category_performance.csv", index=False)

    monthly = (
        merged.assign(Month=merged["Order Date"].dt.to_period("M").astype(str))
        .groupby("Month", as_index=False)
        .agg(Sales=("Amount", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
        .sort_values("Month")
    )
    monthly.to_csv(output_dir / "monthly_performance.csv", index=False)

    state = (
        merged.groupby("State", as_index=False)
        .agg(Sales=("Amount", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=False)
    )
    state.to_csv(output_dir / "state_performance.csv", index=False)

    # Chart 1: category sales
    ax = category.plot(x="Category", y="Sales", kind="bar", legend=False, rot=0)
    ax.set_title("Sales Amount by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sales amount (dataset units)")
    plt.tight_layout()
    plt.savefig(output_dir / "sales_by_category.png", dpi=160)
    plt.close()

    # Chart 2: monthly sales
    ax = monthly.plot(x="Month", y="Sales", kind="line", marker="o", legend=False)
    ax.set_title("Monthly Sales Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales amount (dataset units)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "monthly_sales_trend.png", dpi=160)
    plt.close()

    print(f"Analysis complete. Results saved to: {output_dir.resolve()}")
    print(kpis.to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyse e-commerce order and detail CSV files.")
    parser.add_argument("--orders", type=Path, default=Path("Orders.csv"))
    parser.add_argument("--details", type=Path, default=Path("Details.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()

    orders, details = load_data(args.orders, args.details)
    save_analysis(orders, details, args.output_dir)


if __name__ == "__main__":
    main()
