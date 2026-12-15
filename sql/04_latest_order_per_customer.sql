-- Latest order of each customer (Snowflake QUALIFY clause).
SELECT
    customer_id,
    order_id,
    amount,
    ordered_at
FROM orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC) = 1;
