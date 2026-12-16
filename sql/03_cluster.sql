-- B2: Rank dark-store clusters within each city from highest late rate to lowest.
WITH cluster_stats AS (
 SELECT city, cluster, COUNT(*) AS orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        ROUND(100.0*SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)/COUNT(*),2) AS compliance_pct,
        1.0*SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END)/COUNT(*) AS late_rate
 FROM orders_clean WHERE status='delivered' GROUP BY city, cluster
), ranked AS (
 SELECT *, DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS worst_to_best_rank
 FROM cluster_stats
)
SELECT city, cluster, orders, late_orders, compliance_pct, worst_to_best_rank
FROM ranked ORDER BY city, worst_to_best_rank, cluster;
