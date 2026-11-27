# Product Returns and Refund Analysis

## Problem Statement
An online retailer sells 20 products in 4 categories. Management cannot see which products and categories are returned most, why customers return them, or how reliable the return records are. This project merges the orders and returns tables, cleans them, and reports return KPIs through Python, Oracle SQL and Power BI.

## KPI Definitions
| KPI | Definition |
|---|---|
| Return Rate % | Units returned / units sold x 100 (per product, category, overall) |
| Top 5 Return Reasons | Reasons ranked by units returned |
| Refund Value | Units returned x unit price |
| Orphan Returns | Return rows whose order_id does not exist in orders |
| Partial Return | Return quantity lower than ordered quantity |
| Repeated Return | Same order line returned in more than one return row |

## ER Diagram
```mermaid
erDiagram
    PRODUCTS ||--o{ ORDERS : "sold in"
    ORDERS ||--o{ RETURNS : "returned as"
    PRODUCTS ||--o{ RETURNS : "of"
    PRODUCTS { number product_id PK
               varchar product_name
               varchar category }
    ORDERS { number order_id PK
             date order_date
             number customer_id
             number product_id FK
             number quantity
             number unit_price }
    RETURNS { number return_id PK
              number order_id FK
              number product_id FK
              date return_date
              number return_qty
              varchar reason }
    ORPHAN_RETURNS { number return_id PK
                     number order_id
                     number product_id
                     date return_date
                     number return_qty
                     varchar reason }
```

## Data Source
`generate_data.py` creates a reproducible dataset (seed 42): 20 products, 6,000 order lines, 674 return rows. It deliberately includes orphan returns, partial returns and repeated returns. To use a real dataset, replace the three CSV files in `data/` keeping the same column names.

## How to Run
1. `pip install -r requirements.txt`
2. `python generate_data.py`
3. `python clean_merge.py` (writes everything in `output/`)
4. In Oracle SQL Developer run, in order: `oracle_setup.sql`, `output/insert_data.sql`, `oracle_queries.sql`
5. Build the dashboard using `PowerBI_Guide.md`

## Cleaning Rules
- Duplicate rows and nulls removed
- Returns with no matching order go to `orphan_returns.csv` and are excluded from rates
- Partial returns kept as is
- Repeated returns on one order line are summed; any quantity above the ordered quantity is capped
- Returns dated before the order date are rejected

## Test Cases
| Case | Handling | Result |
|---|---|---|
| Return without matching order | Moved to orphan table | 40 rows reported |
| Partial returns | Kept with actual quantity | 36 rows |
| Repeated returns | Summed and capped at ordered quantity | 33 order lines, 31 rows capped |
| Manual check of 5 products | Pure-Python loop vs pandas | 5 of 5 PASS (`manual_verification.csv`) |

## Results
- Overall return rate: 9.47%
- Return rate by category: Clothing 14.94%, Electronics 9.70%, Beauty 6.77%, Home 6.47%
- Highest product return rates: Sneakers 19.62%, Jeans 18.13%, Jacket 15.94%
- Top 5 reasons: Defective Product (154), Not As Described (143), Wrong Size (136), Changed Mind (135), Wrong Item (83)

## Insights
1. Clothing is returned more than twice as often as Home; Sneakers and Jeans alone account for the highest rates, and Wrong Size is the main cause in this category, so a size guide would help most.
2. Electronics returns are driven by defects, which points to supplier quality checks for Smartwatch and Wireless Earbuds.
3. 40 return rows (6% of all return rows) cannot be matched to an order, so the returns system needs order_id validation.

## Acceptance Criteria Check
| Criteria | Status |
|---|---|
| Return rate per product and category correct | Done in Python and Oracle views, manually verified for 5 products |
| Top 5 return reasons shown | `top_5_reasons.csv`, `v_return_reasons`, Power BI page 1 |
| Orphan return rows reported | `orphan_returns.csv`, `v_orphan_returns`, Power BI page 3 |

## Deliverables Checklist
| Deliverable | File |
|---|---|
| Problem statement and KPI definitions | this README |
| ER diagram | this README |
| Python cleaning script | `clean_merge.py`, `generate_data.py` |
| Oracle SQL scripts | `oracle_setup.sql`, `output/insert_data.sql`, `oracle_queries.sql` |
| Power BI dashboard | Build with `PowerBI_Guide.md`, save as `.pbix` |
| Data-quality report | `output/data_quality_report.txt` |
| Insights summary | this README |
| GitHub repository | Upload this folder |
| Demo video | Record your screen while running steps 3 to 5 |
