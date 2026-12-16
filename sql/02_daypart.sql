-- B1: Delivered orders, late orders and SLA compliance by day-part.
WITH segmented AS (
 SELECT CASE
  WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 7 AND 10 THEN 'Morning'
  WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 11 AND 14 THEN 'Midday'
  WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 15 AND 18 THEN 'Afternoon'
  WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN 'Evening'
  WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 22 AND 23 THEN 'Night' END AS day_part,
  delivery_minutes
 FROM orders_clean WHERE status='delivered'
)
SELECT day_part, COUNT(*) AS orders,
 SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
 ROUND(100.0*SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)/COUNT(*),2) AS compliance_pct
FROM segmented GROUP BY day_part
ORDER BY CASE day_part WHEN 'Morning' THEN 1 WHEN 'Midday' THEN 2 WHEN 'Afternoon' THEN 3 WHEN 'Evening' THEN 4 ELSE 5 END;
