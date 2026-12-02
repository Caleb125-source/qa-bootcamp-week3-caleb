-- Rule 1: Every order belongs to a customer that exists.
-- Finds orders whose customer_id has no matching row in customers.
SELECT o.id AS order_id, o.customer_id
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
WHERE c.id IS NULL;

-- Rule 2: No two customers share an email address.
-- Groups customers by email and keeps any email used more than once.
SELECT email, COUNT(*) AS customer_count
FROM customers
GROUP BY email
HAVING COUNT(*) > 1;

-- Rule 3: Every order item has a quantity of at least 1.
SELECT id AS order_item_id, order_id, quantity
FROM order_items
WHERE quantity < 1;

-- Rule 4: No product has negative stock.
SELECT id AS product_id, name, stock
FROM products
WHERE stock < 0;

-- Rule 5: Every order has at least one item.
-- Finds orders with no matching row in order_items.
SELECT o.id AS order_id
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.id
WHERE oi.id IS NULL;

-- Stretch: An order's total should equal the sum of quantity * unit_price across its items.
-- Compares with a small tolerance (0.005) because decimal prices are stored imprecisely.
SELECT o.id AS order_id,
       o.total,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS calculated_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total
HAVING ABS(o.total - SUM(oi.quantity * oi.unit_price)) > 0.005;
