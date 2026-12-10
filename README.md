[![Python data analysis checks](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml/badge.svg)](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml)

# E-commerce Sales Analysis | Power BI

## Project Overview

An interactive Power BI project analysing an e-commerce dataset for the 2018 calendar year. The analysis combines order-level information with transaction details to review sales, profit, quantity, product categories, payment methods and geographic distribution.

## Business Objective

Turn raw transaction data into a clear performance view that helps answer:

- What are the overall sales, profit and quantity?
- Which product categories contribute most to sales and profit?
- How do customers place orders and which payment modes are used?
- How are sales distributed across states and cities?
- Which sub-categories contribute to business performance?

## Dataset and Data Model

| File | Rows | Description |
|---|---:|---|
| `Orders.csv` | 500 | Order ID, order date, customer name, state and city |
| `Details.csv` | 1,500 | Order ID, amount, profit, quantity, category, sub-category and payment mode |

- Reporting period: **1 January 2018 – 31 December 2018**
- Key: `Order ID`
- Relationship: `Orders[Order ID]` (one) → `Details[Order ID]` (many)
- The supplied data has 500 distinct orders and three detail rows per order.

## Verified Dataset Highlights

The following values were calculated directly from the CSV files in this repository.

| KPI | Result |
|---|---:|
| Total sales amount | 437,771 |
| Total profit | 36,963 |
| Total quantity | 5,615 |
| Distinct orders | 500 |
| Average sales amount per order | 875.54 |
| Profit margin | 8.44% |
| States represented | 19 |
| Cities represented | 25 |

*The source files do not specify a currency, so amounts are presented in dataset units without a currency symbol.*

### Category Performance

| Category | Sales amount | Profit |
|---|---:|---:|
| Electronics | 166,267 | 13,162 |
| Clothing | 144,323 | 13,325 |
| Furniture | 127,181 | 10,476 |

Electronics records the highest sales amount, while Clothing records the highest profit in this dataset.

## Tools and Skills Demonstrated

- Microsoft Power BI
- Data modelling and one-to-many relationships
- KPI development and DAX fundamentals
- Interactive filtering and dashboard storytelling
- Data validation and reconciliation with source CSV files

## Suggested DAX Measures

Use the following measures after loading the two CSV files. Adjust table names if your model uses different names.

```DAX
Total Sales = SUM(Details[Amount])

Total Profit = SUM(Details[Profit])

Total Quantity = SUM(Details[Quantity])

Total Orders = DISTINCTCOUNT(Orders[Order ID])

Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)

Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)
```

## Reproduction Steps

1. Open Power BI Desktop.
2. Import `Orders.csv` and `Details.csv`.
3. Set appropriate data types, especially the order date and numeric columns.
4. Create the one-to-many relationship using `Order ID`.
5. Add the measures above.
6. Build visuals for sales, profit, quantity, category, sub-category, payment mode and geography.
7. Reconcile the report totals against the verified dataset highlights in this README.

## Repository Contents

- `Orders.csv` — order-level data
- `Details.csv` — transaction detail data
- `Ecommerce sales data_page-0001.jpg` — dashboard preview
- `README.md` — project documentation

## Next Improvements

- Include the editable `.pbix` report if it is available and suitable for public sharing.
- Add a data dictionary and dashboard screenshots.
- Document the slicers, visuals and key business takeaways.
- Add time-based analysis after validating the date hierarchy and measures.

---
*All numerical highlights above are derived from the repository's CSV data. No currency unit is assumed.*

## Python Exploratory Data Analysis

This repository also includes a reproducible Python workflow that validates the source files and creates KPI summaries and charts.

### Run locally

```bash
python -m pip install -r requirements.txt
python analysis.py --orders Orders.csv --details Details.csv --output-dir outputs
```

### Generated outputs

- `outputs/kpi_summary.csv` — headline performance measures
- `outputs/category_performance.csv` — sales, profit and quantity by category
- `outputs/monthly_performance.csv` — monthly sales and profit trend
- `outputs/state_performance.csv` — state-level performance
- `outputs/sales_by_category.png` — category sales chart
- `outputs/monthly_sales_trend.png` — monthly sales chart

The script checks required columns, numeric fields, date parsing, duplicate order IDs and unmatched detail records before producing outputs. Amounts remain in dataset units because no currency is specified.
