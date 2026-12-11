[![Python analysis checks](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml/badge.svg)](https://github.com/AnnepuKartheek/Power-BI-Project/actions/workflows/python-analysis.yml)

# E-commerce Sales Analysis | Power BI & Python

An end-to-end portfolio project using an e-commerce dataset to explore sales, profit, product categories and geographic performance. The repository includes source CSV files, a Power BI dashboard preview, a data dictionary, a reproducible Python analysis script, automated tests and a GitHub Actions workflow.

## Dashboard Preview

![E-commerce sales dashboard preview](Ecommerce%20sales%20data_page-0001.jpg)

## Business Questions

- What are the overall sales, profit and quantity?
- Which product categories and sub-categories contribute most to sales and profit?
- How are sales distributed across states and cities?
- How do payment modes contribute to performance?
- How does sales performance change over time?
- Which customers contribute most to sales, profit and order volume?
- How does profit margin vary across product categories and months?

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

See [VERIFIED_FINDINGS.md](VERIFIED_FINDINGS.md) for the validation summary, category margins, geographic and payment-mode observations, monthly loss periods and interpretation notes. Use [POWER_BI_BUILD_GUIDE.md](POWER_BI_BUILD_GUIDE.md) for the data model, DAX measures, dashboard page plan and reconciliation checklist.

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

**Unit note:** The source files do not specify a currency. All amounts are shown in dataset units, without a currency symbol.



## Additional Dataset Observations

The repository's transaction rows also show:

- **COD** has the largest sales amount among payment modes: 155,181 dataset units (about 35.4% of total sales).
- **Credit Card** records the highest total profit among payment modes: 12,612 dataset units.
- **Printers** is the highest-sales sub-category at 59,252 dataset units, narrowly ahead of Saree at 59,094.
- **Maharashtra** has the highest state-level sales amount at 102,498 dataset units.

These are descriptive findings from this dataset, not claims about a wider business or market. Payment-mode order counts can overlap if an order contains more than one payment mode.

## Tools and Concepts

- **Power BI:** data modelling, KPI cards, calculated measures, slicers, drill-downs and dashboard design.
- **Python:** Pandas-based data preparation and exploratory analysis.
- **Visualization:** Matplotlib charts.
- **Quality checks:** required-column and blank-field validation, date parsing, numeric validation, duplicate order-ID detection, positive-quantity validation and unmatched detail-ID checks.
- **Testing:** automated unit tests and GitHub Actions.

## SQL Analysis Extension

The `sql/ecommerce_analysis.sql` script provides a MySQL 8.0+ version of the same business analysis, including executive KPIs, category and sub-category performance, monthly trends, state/city comparisons, payment-mode analysis, customer ranking and data-quality checks.

Before running the script, create the `orders` and `order_details` tables using the schema and source-column mapping documented at the top of the SQL file. Import the CSV dates as `DATE` values, parsing the source format `DD-MM-YYYY`. The SQL has been added as a reproducible analysis asset; query execution against a MySQL server is still required to validate the results in that environment.

## Suggested DAX Measures

```DAX
Total Sales = SUM(Details[Amount])
Total Profit = SUM(Details[Profit])
Total Quantity = SUM(Details[Quantity])
Total Orders = DISTINCTCOUNT(Orders[Order ID])
Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)
Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)
```

## Reproduce the Python Analysis

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the analysis:

```bash
python analysis.py --orders Orders.csv --details Details.csv --output-dir outputs
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

## Generated Outputs

The following files are created locally when you run `analysis.py`; they are not committed to the repository. The `outputs/` directory is ignored by Git to keep generated artifacts separate from source files.

- `kpi_summary.csv` — headline performance measures.
- `category_performance.csv` — sales, profit, quantity and profit margin by category.
- `subcategory_performance.csv` — sales, profit and quantity by sub-category.
- `payment_mode_performance.csv` — sales, distinct orders and quantity by payment mode.
- `monthly_performance.csv` — monthly sales, profit, quantity and profit margin.
- `customer_performance.csv` — customer-level sales, profit, distinct orders, quantity and profit margin.
- `state_performance.csv` — sales, profit and distinct orders by state.
- `sales_by_category.png` — category sales chart.
- `monthly_sales_trend.png` — monthly sales trend chart.

## Repository Structure

- `Orders.csv` and `Details.csv` — source data.
- `DATA_DICTIONARY.md` — column definitions and relationship notes.
- `VERIFIED_FINDINGS.md` — independently reproduced dataset metrics and observations.
- `POWER_BI_BUILD_GUIDE.md` — Power BI model setup, DAX measures, report layout and reconciliation steps.
- `analysis.py` — reproducible Python EDA workflow, including customer contribution and profitability metrics.
- `sql/ecommerce_analysis.sql` — MySQL queries for the same e-commerce business questions and data-quality checks.
- `ml_analysis.py` — explainable regression workflow with a baseline and permutation importance.
- `tests/test_analysis.py` — automated tests.
- `requirements.txt` — Python dependencies.
- `.github/workflows/python-analysis.yml` — automated checks.
- `Ecommerce sales data_page-0001.jpg` — dashboard preview.

## Explainable Sales Amount Modeling Extension

The repository also includes a reproducible regression exercise that estimates transaction-line sales amount from quantity, product grouping, payment mode and order geography. Its output files are generated locally when you run the script; `ml_outputs/` is ignored by Git and is not included in the repository by default.

- `ml_analysis.py` — end-to-end regression workflow.
- `ml_outputs/model_metrics.csv` — held-out test metrics for a median baseline and random forest.
- `ml_outputs/permutation_importance.csv` — model-agnostic feature importance on held-out data.
- `ml_outputs/test_predictions.csv` — actual and predicted values for the test split.
- `ml_outputs/permutation_importance.png` — feature-importance chart.

Run it with:

```bash
python -m pip install -r requirements.txt
python ml_analysis.py --orders Orders.csv --details Details.csv --output-dir ml_outputs
```

The preprocessing steps are kept inside a scikit-learn pipeline and are fitted only on the training split. The model is compared with a median baseline. Permutation importance describes how much shuffling an input feature reduces held-out model performance; it is not a causal explanation. Since the dataset is small and observational, treat the results as a learning demonstration rather than a production model. The dataset does not specify a currency, so the target is expressed in dataset units.

## Latest Dashboard Update
See [DASHBOARD_CHANGELOG.md](DASHBOARD_CHANGELOG.md) for the exact layout changes and a Power BI Desktop validation checklist.


The locally prepared portfolio copy of the original report is named `Ecommerce_Sales_Dashboard_Portfolio_v2.pbix`. Its report layout was adjusted to use a business-focused dashboard title and clearer visual titles, and the misleading AOV card was replaced with a distinct-order-count card. The embedded data model was retained.

**Validation status:** the PBIX package structure was checked, but the modified report has not yet been opened and visually validated in Power BI Desktop. The corrected Average Order Value measure has not yet been added to the embedded model. Treat this as a work-in-progress dashboard version until those checks are completed.

## Editable Power BI Project

An editable Power BI Project (PBIP) source package has been prepared separately with three report pages (Executive Overview, Product Performance, and Customer & Geography), a semantic model, and reusable DAX measures. It is not currently committed to this repository, and it is not a verified `.pbix` export.

To use the prepared project, extract the supplied `Ecommerce_Sales_Analysis_PBIP.zip` package and open `Ecommerce_Sales_Analysis.pbip` in Power BI Desktop. When prompted to connect to the public raw GitHub CSV sources, choose **Anonymous** authentication and refresh the data. Review the report in Power BI Desktop and reconcile the headline KPIs against [VERIFIED_FINDINGS.md](VERIFIED_FINDINGS.md) before publishing or sharing.

The PBIP package is available as a separate download in the project conversation. A `.pbix` file should only be added here after it has been opened, refreshed, visually checked, and confirmed safe for public sharing.

---
*This project demonstrates business intelligence, data modelling, Python analysis, validation and reproducible reporting. No currency is assumed.*
