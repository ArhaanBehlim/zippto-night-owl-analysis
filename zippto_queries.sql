-- Zippto Night Owl: SQL Queries for the 12 Business Questions
-- Assumes tables: orders, stores, experiment_assignment, cost_rider_by_hour

-- Base Cleaning CTE (used across questions)
WITH cleaned_raw AS (
    SELECT
        order_id,
        customer_id,
        store_id,
        rider_id,
        CASE LOWER(TRIM(city))
            WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
            WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
            WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad'
        END AS city_clean,
        CASE
            WHEN RIGHT(created_at, 1) = 'Z' THEN CAST(created_at AS TIMESTAMP) + INTERVAL '5 hours 30 minutes'
            ELSE CAST(created_at AS TIMESTAMP)
        END AS created_ist,
        source_system, status, gmv, discount, delivery_fee,
        promised_minutes, delivered_minutes, is_test,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY created_at) AS rn
    FROM orders
),
orders_clean AS (
    SELECT * FROM cleaned_raw
    WHERE rn = 1 AND is_test = FALSE
),
refunds AS (
    SELECT REPLACE(order_id, '-R', '') AS parent_order_id, SUM(gmv) AS refund_gmv
    FROM orders_clean WHERE status = 'REFUNDED'
    GROUP BY 1
),
delivered_orders AS (
    SELECT
        o.*,
        COALESCE(r.refund_gmv, 0) AS refund_gmv,
        o.gmv + COALESCE(r.refund_gmv, 0) AS net_gmv,
        CASE WHEN EXTRACT(HOUR FROM o.created_ist) BETWEEN 0 AND 3 THEN 'night' ELSE 'day' END AS period,
        CASE WHEN o.created_ist >= TIMESTAMP '2026-09-28 00:00:00' THEN TRUE ELSE FALSE END AS is_since_launch
    FROM orders_clean o
    LEFT JOIN refunds r ON o.order_id = r.parent_order_id
    WHERE o.status = 'DELIVERED'
)

-- Q1: Delivered orders after cleaning (all 16 weeks)
SELECT COUNT(*) AS q1_delivered_orders FROM delivered_orders;

-- Q2: Net GMV by city since launch, ranked
SELECT city_clean, ROUND(SUM(net_gmv), 2) AS net_gmv
FROM delivered_orders WHERE is_since_launch = TRUE
GROUP BY city_clean ORDER BY net_gmv DESC;

-- Q3: Share of orders since launch that are night orders (%)
SELECT ROUND(100.0 * SUM(CASE WHEN period = 'night' THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_share_pct
FROM delivered_orders WHERE is_since_launch = TRUE;

-- Q4: AOV (GMV) night vs day since launch
SELECT period, ROUND(AVG(gmv), 2) AS aov
FROM delivered_orders WHERE is_since_launch = TRUE
GROUP BY period;

-- Q5: On-time % night vs day since launch
SELECT period, ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END), 2) AS on_time_pct
FROM delivered_orders WHERE is_since_launch = TRUE
GROUP BY period;

-- Q8: Night repeat rate (customers with 2+ night orders since launch)
WITH night_cust AS (
    SELECT customer_id, COUNT(*) AS cnt
    FROM delivered_orders WHERE is_since_launch = TRUE AND period = 'night'
    GROUP BY customer_id
)
SELECT ROUND(100.0 * SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_rate_pct
FROM night_cust;

-- Q9: Refund rate night vs day since launch
SELECT period, ROUND(-100.0 * SUM(refund_gmv) / SUM(gmv), 2) AS refund_rate_pct
FROM delivered_orders WHERE is_since_launch = TRUE
GROUP BY period;

-- Q10: Duplicate order rows removed
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicates_removed FROM orders;

-- Q11: Raw rows with timestamps in UTC
SELECT COUNT(*) AS raw_utc_rows FROM orders WHERE RIGHT(created_at, 1) = 'Z';

-- Q12: Experiment night orders per assigned user & % lift
WITH night_counts AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders WHERE is_since_launch = TRUE AND period = 'night'
    GROUP BY customer_id
)
SELECT
    e.experiment_group,
    COUNT(*) AS users,
    SUM(COALESCE(n.night_orders, 0)) AS total_night_orders,
    ROUND(AVG(COALESCE(n.night_orders, 0)), 4) AS night_orders_per_user
FROM experiment_assignment e
LEFT JOIN night_counts n ON e.customer_id = n.customer_id
GROUP BY e.experiment_group;
