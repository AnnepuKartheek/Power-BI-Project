# Power BI Dashboard Build Guide

This guide turns the committed e-commerce CSV files and verified findings into a reproducible Power BI report. The repository contains a dashboard preview image, not an editable Power BI `.pbix` file. Follow these steps in Power BI Desktop to build and save the editable report locally.

## 1. Import the data

1. Open Power BI Desktop.
2. Select **Get data → Text/CSV** and import `Orders.csv` and `Details.csv`.
3. In Power Query, set `Orders[Order Date]` to **Date** using the source locale that parses `DD-MM-YYYY` (for example, English (United Kingdom)).
4. Set `Order ID`, `CustomerName`, `State`, `City`, `Category`, `Sub-Category` and `PaymentMode` to Text.
5. Set `Amount`, `Profit` and `Quantity` to numeric types. Keep profit values below zero; they are meaningful losses.
6. Rename the queries to `Orders` and `Details`, then **Close & Apply**.

## 2. Create the model

Create this relationship in Model view:

- `Orders[Order ID]` (one) → `Details[Order ID]` (many)
- Cross-filter direction: Single, from Orders to Details.
- Relationship: Active.

The order table is the dimension/header table and Details is the transaction-line fact table. Do not create a many-to-many relationship.

Create a date table using **Modeling → New table**:

```DAX
Date =
ADDCOLUMNS(
    CALENDAR(MIN(Orders[Order Date]), MAX(Orders[Order Date])),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month", FORMAT([Date], "MMM"),
    "Year Month", FORMAT([Date], "YYYY-MM")
)
```

Create an active one-to-many relationship from `Date[Date]` to `Orders[Order Date]`. In Table tools, mark `Date` as the date table using `Date[Date]`. Sort `Date[Month]` by `Date[Month Number]`. Use `Date[Year Month]` for chronological monthly visuals.

## 3. Add DAX measures

Create these measures (Modeling → New measure). These calculations use the source values and do not assume a currency.

```DAX
Total Sales =
SUM(Details[Amount])

Total Profit =
SUM(Details[Profit])

Total Quantity =
SUM(Details[Quantity])

Total Orders =
DISTINCTCOUNT(Orders[Order ID])

Average Order Value =
DIVIDE([Total Sales], [Total Orders], 0)

Orders in Current Detail Context =
DISTINCTCOUNT(Details[Order ID])

Profit Margin =
DIVIDE([Total Profit], [Total Sales], 0)

Sales per Unit =
DIVIDE([Total Sales], [Total Quantity], 0)

Orders per Customer =
DIVIDE(
    [Total Orders],
    DISTINCTCOUNT(Orders[CustomerName]),
    0
)

Customers =
DISTINCTCOUNT(Orders[CustomerName])

Sales Share =
DIVIDE(
    [Total Sales],
    CALCULATE([Total Sales], ALL(Details[Category])),
    0
)
```

Use `Total Orders` for the overall order KPI. Use `Orders in Current Detail Context` in visuals that should respond to fact-table slicers such as PaymentMode or Category; a single-direction relationship does not propagate those filters back to the Orders table. Format `Total Sales`, `Total Profit`, `Average Order Value` and `Sales per Unit` as decimal numbers with two decimals (not currency, unless the currency is independently confirmed). Format `Profit Margin` and `Sales Share` as percentages with two decimals. Format counts as whole numbers.

## 4. Recommended report pages

### Page 1 — Executive Overview

- KPI cards: Total Sales, Total Profit, Profit Margin, Total Orders, Average Order Value.
- Line chart: Total Sales by Date[Year Month].
- Clustered bar chart: Total Sales and Total Profit by Details[Category].
- Bar chart: Total Sales by Orders[State].
- Slicers: Date[Year], Orders[State], Details[Category], Details[PaymentMode].

### Page 2 — Product Performance

- Bar chart: Total Sales by Details[Sub-Category], sorted descending.
- Clustered column chart: Total Sales and Total Profit by Details[Category].
- Matrix: Category → Sub-Category with Total Sales, Total Profit, Total Quantity and Profit Margin.
- Slicers: Category and PaymentMode.

### Page 3 — Customer & Geography

- Table: CustomerName, State, City, Orders in Current Detail Context, Total Sales and Total Profit.
- Bar chart: Top 10 customers by Total Sales (apply a Top N visual filter).
- Map or bar chart: Sales by State; prefer a bar chart if geographic matching is unreliable.
- Slicers: State and City.

### Page 4 — Payment & Profitability

- Bar chart: Total Sales and Total Profit by PaymentMode.
- Matrix: Category × PaymentMode with Total Sales and Total Profit.
- Monthly trend: Total Profit by Date[Year Month], with a zero reference line if available.
- Table of negative-profit sub-categories to support investigation.

## 5. Reconciliation checklist

After building the report, clear all slicers and confirm these source-level totals:

| Measure | Expected result |
|---|---:|
| Total Sales | 437,771 |
| Total Profit | 36,963 |
| Total Quantity | 5,615 |
| Total Orders | 500 |
| Average Order Value | 875.54 |
| Profit Margin | 8.44% |

Category checks:

| Category | Sales | Profit |
|---|---:|---:|
| Electronics | 166,267 | 13,162 |
| Clothing | 144,323 | 13,325 |
| Furniture | 127,181 | 10,476 |

If totals differ, check date parsing, relationship cardinality, duplicate order headers, data types and whether filters are active. The figures above are independently calculated from the committed CSV files and are documented in `VERIFIED_FINDINGS.md`.

## 6. Save and publish

1. Save the report as `Ecommerce_Sales_Analysis.pbix`.
2. Review every page at report and presentation size.
3. Confirm that slicers filter all intended visuals.
4. Verify the reconciliation checklist again.
5. Only then add the `.pbix` file to this repository if it is suitable for public sharing. Check that it contains no private customer or confidential information.

## Design guidance

Use a consistent, restrained theme, clear titles, aligned KPI cards and readable labels. Keep negative profit visible rather than hiding it. Label all monetary values as **dataset units** until a currency is confirmed. Do not describe correlations or descriptive rankings as causes.
