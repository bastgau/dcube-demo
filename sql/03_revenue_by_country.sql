-- Revenue and number of orders per country.
SELECT
    cus.country,
    COUNT(ord.order_id) AS order_count,
    SUM(ord.amount) AS revenue
FROM customers AS cus
INNER JOIN orders AS ord
    ON cus.customer_id = ord.customer_id
GROUP BY cus.country
ORDER BY revenue DESC;
