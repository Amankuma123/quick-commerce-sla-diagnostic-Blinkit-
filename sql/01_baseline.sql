-- A3: Overall, city and week-level SLA compliance.
SELECT COUNT(*) AS delivered_orders,
       SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
       ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered';

SELECT city, COUNT(*) AS delivered_orders,
       SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
       ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered' GROUP BY city ORDER BY city;

SELECT CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS project_week,
       COUNT(*) AS delivered_orders,
       SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
       ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean WHERE status = 'delivered'
GROUP BY STRFTIME('%W', order_ts) ORDER BY STRFTIME('%W', order_ts);
