# Power BI Steps

## 1. Load data
Home > Get Data > Text/CSV. Load from the `output` folder:
`returns_fact.csv`, `orders_clean.csv`, `return_rate_by_product.csv`, `orphan_returns.csv`.
(Or Get Data > Oracle Database and load the views from `oracle_queries.sql`.)

## 2. Relationships (Model view)
- `orders_clean[order_id]` 1 to many `returns_fact[order_id]`
- `return_rate_by_product[product_id]` 1 to many `orders_clean[product_id]`
- `return_rate_by_product[product_id]` 1 to many `returns_fact[product_id]`

## 3. Measures (New measure)
```
Units Sold = SUM(orders_clean[quantity])
Units Returned = SUM(returns_fact[return_qty])
Return Rate % = DIVIDE([Units Returned], [Units Sold]) * 100
Refund Value = SUM(returns_fact[refund_amount])
Orphan Returns = COUNTROWS(orphan_returns)
```

## 4. Page 1: Overview
- KPI cards: Units Sold, Units Returned, Return Rate %, Refund Value, Orphan Returns
- Clustered bar: category (axis) vs Return Rate %
- Clustered bar: product_name (axis) vs Return Rate %, Top N filter = 10
- Bar chart: reason (axis) vs Units Returned, Top N filter = 5 (by Units Returned)
- Line chart: return_date (month) vs Units Returned
- Slicers: category, reason, order date range

## 5. Page 2: Drill-down
- Matrix: category > product_name in rows, Units Sold, Units Returned, Return Rate % in values
- Right-click a category bar on Page 1 > Drill through to this page

## 6. Page 3: Data Quality
- Table of `orphan_returns` with all columns
- Card: Orphan Returns

Save as `Returns_Dashboard.pbix`.
