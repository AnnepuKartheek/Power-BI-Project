# E-commerce Dataset Dictionary

## Orders.csv — order-level table

| Column | Meaning | Expected type |
|---|---|---|
| Order ID | Unique order identifier; primary key in this table | Text |
| Order Date | Date the order was placed; source format DD-MM-YYYY | Date |
| CustomerName | Customer name recorded for the order | Text |
| State | State associated with the order | Text |
| City | City associated with the order | Text |

## Details.csv — transaction detail table

| Column | Meaning | Expected type |
|---|---|---|
| Order ID | Order identifier linking each detail row to Orders.csv | Text |
| Amount | Sales amount recorded for the detail row | Numeric |
| Profit | Profit recorded for the detail row; negative values may represent losses | Numeric |
| Quantity | Quantity recorded for the detail row | Numeric |
| Category | Product category | Text |
| Sub-Category | Product sub-category | Text |
| PaymentMode | Payment mode recorded for the detail row | Text |

## Relationship and validation

- Join `Orders[Order ID]` to `Details[Order ID]`.
- The expected model is one order header to many detail rows.
- The provided snapshot contains 500 distinct order IDs in Orders.csv and 1,500 rows in Details.csv.
- Validate uniqueness of Orders[Order ID] and confirm every Details[Order ID] exists in Orders[Order ID].
- Amounts are reported in source dataset units. No currency is specified in the source files; do not add a currency symbol without independent confirmation.
- The analysis script checks required columns, date parsing, numeric values, duplicate order IDs and unmatched detail rows.
