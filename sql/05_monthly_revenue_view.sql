-- Monthly revenue, exposed as a view.
CREATE OR REPLACE VIEW monthly_revenue AS
SELECT
    DATE_TRUNC('month', ordered_at) AS order_month,
    SUM(amount) AS revenue
FROM orders
GROUP BY order_month;
