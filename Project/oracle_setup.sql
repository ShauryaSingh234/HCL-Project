CREATE TABLE products (
    product_id    NUMBER PRIMARY KEY,
    product_name  VARCHAR2(60) NOT NULL,
    category      VARCHAR2(30) NOT NULL
);

CREATE TABLE orders (
    order_id     NUMBER PRIMARY KEY,
    order_date   DATE NOT NULL,
    customer_id  NUMBER NOT NULL,
    product_id   NUMBER NOT NULL REFERENCES products(product_id),
    quantity     NUMBER NOT NULL CHECK (quantity > 0),
    unit_price   NUMBER NOT NULL
);

CREATE TABLE returns (
    return_id    NUMBER PRIMARY KEY,
    order_id     NUMBER NOT NULL REFERENCES orders(order_id),
    product_id   NUMBER NOT NULL REFERENCES products(product_id),
    return_date  DATE NOT NULL,
    return_qty   NUMBER NOT NULL CHECK (return_qty > 0),
    reason       VARCHAR2(40) NOT NULL
);

CREATE TABLE orphan_returns (
    return_id    NUMBER PRIMARY KEY,
    order_id     NUMBER,
    product_id   NUMBER,
    return_date  DATE,
    return_qty   NUMBER,
    reason       VARCHAR2(40)
);
