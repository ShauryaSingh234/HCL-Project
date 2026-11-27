CREATE OR REPLACE VIEW v_return_rate_product AS
SELECT p.product_id,
       p.product_name,
       p.category,
       s.units_sold,
       NVL(r.units_returned, 0) AS units_returned,
       ROUND(100 * NVL(r.units_returned, 0) / s.units_sold, 2) AS return_rate_pct
FROM products p
JOIN (SELECT product_id, SUM(quantity) AS units_sold FROM orders GROUP BY product_id) s
  ON s.product_id = p.product_id
LEFT JOIN (SELECT product_id, SUM(return_qty) AS units_returned FROM returns GROUP BY product_id) r
  ON r.product_id = p.product_id;

CREATE OR REPLACE VIEW v_return_rate_category AS
SELECT category,
       SUM(units_sold) AS units_sold,
       SUM(units_returned) AS units_returned,
       ROUND(100 * SUM(units_returned) / SUM(units_sold), 2) AS return_rate_pct
FROM v_return_rate_product
GROUP BY category;

CREATE OR REPLACE VIEW v_return_reasons AS
SELECT reason,
       SUM(return_qty) AS units_returned,
       RANK() OVER (ORDER BY SUM(return_qty) DESC) AS reason_rank
FROM returns
GROUP BY reason;

CREATE OR REPLACE VIEW v_reasons_by_product AS
SELECT p.product_name, r.reason, SUM(r.return_qty) AS units_returned
FROM returns r
JOIN products p ON p.product_id = r.product_id
GROUP BY p.product_name, r.reason;

CREATE OR REPLACE VIEW v_monthly_returns AS
SELECT TRUNC(return_date, 'MM') AS return_month, SUM(return_qty) AS units_returned
FROM returns
GROUP BY TRUNC(return_date, 'MM');

CREATE OR REPLACE VIEW v_orphan_returns AS
SELECT o.return_id, o.order_id, o.product_id, o.return_date, o.return_qty, o.reason
FROM orphan_returns o
WHERE NOT EXISTS (SELECT 1 FROM orders x WHERE x.order_id = o.order_id);

SELECT * FROM v_return_rate_product ORDER BY return_rate_pct DESC;

SELECT * FROM v_return_rate_category ORDER BY return_rate_pct DESC;

SELECT * FROM v_return_reasons WHERE reason_rank <= 5 ORDER BY reason_rank;

SELECT COUNT(*) AS orphan_rows FROM v_orphan_returns;

SELECT product_id, units_sold, units_returned, return_rate_pct
FROM v_return_rate_product
WHERE product_id IN (1, 6, 8, 11, 16)
ORDER BY product_id;
