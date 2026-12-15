-- Sample data.
INSERT INTO customers (full_name, country)
VALUES
    ('Ada Martin', 'FR'),
    ('Lin Dupont', 'BE'),
    ('Sam Keller', 'CH');

INSERT INTO orders (customer_id, amount, ordered_at)
VALUES
    (1, 120.50, '2026-11-03 10:15:00'),
    (1, 42.00, '2026-12-01 09:00:00'),
    (2, 310.99, '2026-12-05 17:30:00');
