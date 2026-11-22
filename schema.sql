-- Crestview Campus Bookstore
-- Student textbook orders, inventory, and cancellation requests.

CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    student TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL,
    pickup_desk TEXT NOT NULL
);

INSERT OR IGNORE INTO orders (order_id, student, title, status, pickup_desk) VALUES
    ('B400', 'Mia Park', 'Intro to Accounting', 'ready for pickup', 'North desk'),
    ('B401', 'Leo Grant', 'Business Statistics', 'ordered', 'South desk'),
    ('B402', 'Ava Chen', 'Marketing Principles', 'ready for pickup', 'North desk'),
    ('B403', 'Ethan Kim', 'Financial Management', 'ordered', 'South desk'),
    ('B404', 'Sophia Lee', 'Business Ethics', 'ready for pickup', 'North desk'),
    ('B405', 'Liam Davis', 'Organizational Behavior', 'ordered', 'South desk');

    CREATE TABLE IF NOT EXISTS textbooks (
    title TEXT PRIMARY KEY,
    course TEXT NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
);

INSERT OR IGNORE INTO textbooks (title, course, price, stock) VALUES
    ('Intro to Accounting', 'ACG2021', 120.00, 4),
    ('Business Statistics', 'QMB3200', 95.00, 0),
    ('Marketing Principles', 'MAR3023', 110.00, 2),
    ('Financial Management', 'FIN3403', 130.00, 0),
    ('Business Ethics', 'MAN3025', 85.00, 5),
    ('Organizational Behavior', 'MAN3301', 100.00, 0);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);