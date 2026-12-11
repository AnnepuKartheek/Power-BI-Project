# Verified E-commerce Dataset Findings

This report summarises calculations independently reproduced from the committed `Orders.csv` and `Details.csv` files. Values are in source dataset units; the files do not identify a currency.

## Data scope and validation

| Check | Result |
|---|---:|
| Order records | 500 |
| Transaction-detail records | 1,500 |
| Reporting period | 1 January 2018 – 31 December 2018 |
| Distinct order IDs | 500 |
| Duplicate order IDs in Orders | 0 |
| Detail rows without a matching order | 0 |
| Rows with blank required fields | 0 |
| States represented | 19 |
| Cities represented | 25 |

## Overall performance

| KPI | Result |
|---|---:|
| Sales amount | 437,771 |
| Profit | 36,963 |
| Quantity | 5,615 |
| Distinct orders | 500 |
| Average sales amount per order | 875.54 |
| Profit margin | 8.44% |

Average sales amount per order is total detail-row sales divided by distinct order count. Profit margin is total profit divided by total sales.

## Category performance

| Category | Sales amount | Profit | Quantity | Profit margin |
|---|---:|---:|---:|---:|
| Electronics | 166,267 | 13,162 | 1,154 | 7.92% |
| Clothing | 144,323 | 13,325 | 3,516 | 9.23% |
| Furniture | 127,181 | 10,476 | 945 | 8.24% |

Electronics contributed the largest sales amount, while Clothing generated the highest total profit and profit margin.

## Other observations

- Maharashtra recorded the highest state sales amount: 102,498.
- Printers was the highest-sales sub-category: 59,252; Saree followed at 59,094.
- COD had the largest payment-mode sales amount: 155,181.
- Credit Card recorded the highest payment-mode profit: 12,612.
- January had the highest monthly sales amount: 61,632.
- November recorded the highest monthly profit: 10,253.
- Four months recorded negative total profit: May (-3,730), July (-2,138), September (-1,399) and December (-1,604).
- Five sub-categories recorded negative total profit: Electronic Games (-644), Kurti (-401), Skirt (-315), Leggings (-130) and Furnishings (-806).

## Interpretation cautions

- These are descriptive results for this dataset, not evidence of causal drivers or wider market performance.
- Sales amounts are not labelled with a currency in the source data.
- Payment-mode distinct-order counts may overlap if an order contains more than one payment mode.
- Negative profit values are retained; they should not be removed when assessing profitability.
- The SQL script in `sql/ecommerce_analysis.sql` documents reproducible MySQL queries. The figures in this report were independently aggregated from the CSV source files; they are not represented as output from a MySQL server execution.

## Reproducibility

Source files: `Orders.csv`, `Details.csv`.

Python workflow: `analysis.py`.

MySQL analysis: `sql/ecommerce_analysis.sql`.

The headline totals reconcile to the committed source rows: sales 437,771; profit 36,963; quantity 5,615.
