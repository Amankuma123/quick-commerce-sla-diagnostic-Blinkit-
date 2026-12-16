-- X3: Weekly Evening share and compliance.

WITH tagged AS (
    SELECT
        STRFTIME('%W', order_ts) AS week_no,
        CASE
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER)
                 BETWEEN 19 AND 21
            THEN 'Evening'
            ELSE 'Outside Evening'
        END AS period,
        delivery_minutes
    FROM orders_clean
    WHERE status = 'delivered'
),
weekly_totals AS (
    SELECT
        week_no,
        COUNT(*) AS delivered_orders,
        SUM(CASE WHEN period = 'Evening'
            THEN 1 ELSE 0 END) AS evening_orders
    FROM tagged
    GROUP BY week_no
),
period_stats AS (
    SELECT
        week_no,
        period,
        COUNT(*) AS period_orders,
        SUM(CASE WHEN delivery_minutes <= 10
            THEN 1 ELSE 0 END) AS on_time_orders
    FROM tagged
    GROUP BY week_no, period
)
SELECT
    CAST(w.week_no AS INTEGER) - 43 AS project_week,
    w.delivered_orders,
    ROUND(100.0 * w.evening_orders / w.delivered_orders, 2)
        AS evening_share_pct,
    p.period,
    p.period_orders,
    ROUND(100.0 * p.on_time_orders / p.period_orders, 2)
        AS compliance_pct
FROM weekly_totals w
JOIN period_stats p ON w.week_no = p.week_no
ORDER BY w.week_no, p.period;
