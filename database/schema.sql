-- Idempotent: safe to run on every start (this is also how upgrades are applied, see docs/scm).
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, price INTEGER NOT NULL CHECK(price>0), stock INTEGER NOT NULL CHECK(stock>=0));
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products, customer_id INTEGER REFERENCES customers, qty INTEGER NOT NULL, total INTEGER NOT NULL, on_credit INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers, amount INTEGER NOT NULL CHECK(amount>0), created TEXT DEFAULT CURRENT_TIMESTAMP);
-- Added in v1.1 (change request CR-001): debts carried over from the paper ledger.
CREATE TABLE IF NOT EXISTS opening_debts(customer_id INTEGER PRIMARY KEY REFERENCES customers, amount INTEGER NOT NULL CHECK(amount>0), created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_payments_customer ON payments(customer_id);
