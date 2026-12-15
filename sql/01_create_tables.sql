-- Tables of the demo schema.
CREATE OR REPLACE TABLE customers (
    customer_id NUMBER AUTOINCREMENT PRIMARY KEY,
    full_name VARCHAR(200) NOT NULL,
    country VARCHAR(2),
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE OR REPLACE TABLE orders (
    order_id NUMBER AUTOINCREMENT PRIMARY KEY,
    customer_id NUMBER NOT NULL REFERENCES customers (customer_id),
    amount NUMBER(12, 2) NOT NULL,
    ordered_at TIMESTAMP_NTZ NOT NULL
);
