# Dashboard Changelog

## Portfolio draft — December 2026

File prepared locally: `Ecommerce_Sales_Dashboard_Portfolio_v2.pbix`

### Changes made to the original report layout

- Replaced the dataset-specific dashboard heading with **E-COMMERCE SALES PERFORMANCE DASHBOARD**.
- Updated KPI labels to business-friendly names.
- Replaced the misleading `Sum of AOV` card with a distinct order-count card.
- Improved chart titles for monthly profit, state sales, category quantity, payment-mode quantity, sub-category profit and top-customer sales.
- Retained the original embedded data model and report page structure.

### Validation status

- The PBIX container/package structure was inspected and passed ZIP integrity checking.
- The original embedded data model was retained in the modified package.
- The modified report has **not** been opened, refreshed or visually validated in Power BI Desktop.
- The correct Average Order Value measure has **not** yet been added to the embedded model. The AOV card was replaced with Total Orders to avoid presenting an incorrect aggregation as AOV.
- Do not treat this draft as a final, Power BI Desktop-verified deliverable.

### Final validation checklist

- [ ] Open the PBIX in Power BI Desktop.
- [ ] Confirm all visuals render and source data loads.
- [ ] Add and verify the measure below:

```DAX
Average Order Value =
DIVIDE(
    SUM(Details[Amount]),
    DISTINCTCOUNT(Orders[Order ID]),
    0
)
```

- [ ] Confirm the unfiltered result is approximately `875.54` for the supplied 2018 dataset.
- [ ] Confirm total sales `437,771`, total profit `36,963`, quantity `5,615`, and distinct orders `500`.
- [ ] Test slicers and interactions across all visuals.
- [ ] Save the validated final PBIX and only then replace this draft in the portfolio.

All amount values are dataset units; the source data does not specify a currency.
