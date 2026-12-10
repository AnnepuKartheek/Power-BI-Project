[![Python analysis checks](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml/badge.svg)](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml)

# E-commerce Sales Analysis | Power BI & Python

An end-to-end portfolio project using an e-commerce dataset to explore sales, profit, product categories and geographic performance. The repository includes source CSV files, a Power BI dashboard preview, a data dictionary, a reproducible Python analysis script and automated tests.

## Dashboard Preview

![E-commerce sales dashboard preview](Ecommerce%20sales%20data_page-0001.jpg)

## Business Questions

- What are the overall sales, profit and quantity?
- Which product categories contribute most to sales and profit?
- How are sales distributed across states and cities?
- How do payment modes and sub-categories contribute to performance?
- How does sales performance change over time?

## Dataset

| File | Rows | Description |
|---|---:|---|
| `Orders.csv` | 500 | Order ID, order date, customer name, state and city |
| `Details.csv` | 1,500 | Order ID, amount, profit, quantity, category, sub-category and payment mode |

- Reporting period: **1 January 2018 – 31 December 2018**
- Relationship: `Orders[Order ID]` (one) to `Details[Order ID]` (many)
- The source files contain 500 distinct orders and 1,500 transaction-detail rows.
- See [DATA_DICTIONARY.md](DATA_DICTIONARY.md) for field definitions and model notes.

## Verified Dataset Highlights

The following figures are documented from analysis of the supplied CSV files.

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

### Category Performance

| Category | Sales amount | Profit |
|---|---:|---:|
| Electronics | 166,267 | 13,162 |
| Clothing | 144,323 | 13,325 |
| Furniture | 127,181 | 10,476 |

Electronics has the highest sales amount; Clothing has the highest profit in this dataset.

**Unit note:** The source files do not specify a currency. All amounts are therefore shown in dataset units, without a currency symbol.

## Tools and Concepts

- **Power BI:** data modelling, KPI cards, calculated measures, slicers, drill-downs and dashboard design.
- **Python:** Pandas-based data preparation and exploratory analysis.
- **Visualization:** Matplotlib charts.
- **Quality checks:** required-column validation, date parsing, numeric validation, duplicate order-ID detection and unmatched detail-ID checks.
- **Testing:** automated unit tests and a GitHub Actions workflow.

## Suggested DAX Measures

Create these measures after importing the two CSV files. Adjust table names if your Power BI model uses different names.

```DAX
Total Sales = SUM(Details[Amount])

Total Profit = SUM(Details[Profit])

Total Quantity = SUM(Details[Quantity])

Total Orders = DISTINCTCOUNT(Orders[Order ID])

Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)

Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)
```

## Reproduce the Python Analysis

### 1. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 2. Run the analysis

```bash
python analysis.py --orders Orders.csv --details Details.csv --output-dir outputs
```

### 3. Run the tests

```bash
python -m unittest discover -s tests -v
```

## Generated Outputs

The Python script creates the following files in the selected output directory:

- `kpi_summary.csv` — headline performance measures.
- `category_performance.csv` — sales, profit and quantity by category.
- `monthly_performance.csv` — monthly sales, profit and quantity.
- `state_performance.csv` — sales and profit by state.
- `sales_by_category.png` — category sales chart.
- `monthly_sales_trend.png` — monthly sales trend chart.

## Repository Structure

- `Orders.csv` — order-level data.
- `Details.csv` — transaction-detail data.
- `DATA_DICTIONARY.md` — column definitions and relationship notes.
- `analysis.py` — reproducible Python EDA workflow.
- `tests/test_analysis.py` — automated validation tests.
- `requirements.txt` — Python dependencies.
- `.github/workflows/python-analysis.yml` — automated test and analysis workflow.
- `Ecommerce sales data_page-0001.jpg` — dashboard preview.

## Power BI File

The repository currently includes a dashboard preview and the source data; an editable `.pbix` file is not included. Add the Power BI file if it is available and appropriate for public sharing.

---
*This project is intended as a portfolio demonstration of business intelligence, SQL-adjacent data modelling, Python analysis and reproducible reporting. No currency is assumed.*
