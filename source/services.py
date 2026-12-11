"""Business rules. Routes call this class (a facade); only this class touches the database."""
import logging
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

from validation import ShopError, password_ok, positive, required, whole_number

__all__ = ["Shop", "ShopError", "positive", "required"]  # re-exported: app.py and tests import from here

SCHEMA = Path(__file__).parent.parent / "database" / "schema.sql"
DEMO_PASSWORD = "admin123"
RETRIES = 3

log = logging.getLogger("shop")

DEBT_SQL = """COALESCE((SELECT SUM(total) FROM sales WHERE customer_id={c} AND on_credit=1),0)
            + COALESCE((SELECT amount FROM opening_debts WHERE customer_id={c}),0)
            - COALESCE((SELECT SUM(amount) FROM payments WHERE customer_id={c}),0)"""


class Shop:
    def __init__(self, path):
        self.path = path
        admin_password = os.environ.get("ADMIN_PASSWORD") or DEMO_PASSWORD
        with closing(self._connect()) as db:
            db.executescript(SCHEMA.read_text())
            db.execute("INSERT OR IGNORE INTO users(username,password) VALUES(?,?)",
                       ("admin", generate_password_hash(admin_password)))
            db.commit()
        if self.login("admin", DEMO_PASSWORD):
            log.warning("The demo admin password is still in use. Run deployment/set_password.py.")

    # ---- infrastructure ------------------------------------------------------------------
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=5)  # wait if the database is busy
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def _transaction(self, work):
        """Run work(db) in one transaction. Retry when the database is locked (fault tolerance)."""
        for attempt in range(1, RETRIES + 1):
            try:
                with closing(self._connect()) as db:
                    db.execute("BEGIN IMMEDIATE")  # take the write lock now, so checks and writes agree
                    try:
                        result = work(db)
                        db.commit()
                        return result
                    except BaseException:
                        db.rollback()
                        raise
            except sqlite3.OperationalError as error:
                if "locked" in str(error) and attempt < RETRIES:
                    log.warning("database locked, retry %d", attempt)
                    time.sleep(0.2 * attempt)
                    continue
                if "locked" in str(error):
                    raise ShopError("The shop database is busy. Please try again.")
                raise

    def query(self, sql, args=()):
        with closing(self._connect()) as db:
            return db.execute(sql, args).fetchall()

    def _write(self, sql, args, on_integrity_error, on_missing=None):
        def work(db):
            changed = db.execute(sql, args).rowcount
            if on_missing and not changed:
                raise ShopError(on_missing)
        try:
            self._transaction(work)
        except sqlite3.IntegrityError:
            raise ShopError(on_integrity_error)

    def health(self):
        return self.query("SELECT 1")[0][0] == 1

    # ---- users ---------------------------------------------------------------------------
    def login(self, username, password):
        rows = self.query("SELECT password FROM users WHERE username=?", (username,))
        return bool(rows) and check_password_hash(rows[0]["password"], password)

    def change_password(self, username, new_password):
        password_ok(new_password)
        self._write("UPDATE users SET password=? WHERE username=?",
                    (generate_password_hash(new_password), username), "Could not change password",
                    on_missing="User not found")
        
    def change_own_password(self, username, old, new, confirm):
        """A logged-in user changes their own password (the old one must be right)."""
        if not self.login(username, old or ""):
            raise ShopError("Current password is wrong")
        if new != confirm:
            raise ShopError("New passwords do not match")
        if new == old:
            raise ShopError("New password must be different from the old one")
        self.change_password(username, new)  # also checks the 8-character rule    

    # ---- products ------------------------------------------------------------------------
    def add_product(self, name, price, stock):
        self._write("INSERT INTO products(name,price,stock) VALUES(?,?,?)",
                    (required(name, "Name"), positive(price, "Price"), whole_number(stock, "Stock", 0)),
                    "This product already exists")

    def update_product(self, product_id, price, stock):
        self._write("UPDATE products SET price=?, stock=? WHERE id=?",
                    (positive(price, "Price"), whole_number(stock, "Stock", 0), product_id),
                    "Could not update product", on_missing="Product not found")

    def delete_product(self, product_id):
        self._write("DELETE FROM products WHERE id=?", (product_id,),
                    "This product has sales, so it cannot be deleted", on_missing="Product not found")

    # ---- customers, sales, debt ------------------------------------------------------------
    def add_customer(self, name, phone):
        self._write("INSERT INTO customers(name,phone) VALUES(?,?)",
                    (required(name, "Name"), required(phone, "Phone")),
                    "This phone number is already registered")

    def sell(self, product_id, qty, customer_id=None, on_credit=False):
        qty = positive(qty, "Quantity")
        if on_credit and not customer_id:
            raise ShopError("Choose a customer for a credit sale")

        def work(db):  # stock and sale are saved together or not at all
            changed = db.execute("UPDATE products SET stock=stock-? WHERE id=? AND stock>=?",
                                 (qty, product_id, qty)).rowcount
            if not changed:
                raise ShopError("Not enough stock, or product not found")
            db.execute("""INSERT INTO sales(product_id,customer_id,qty,total,on_credit)
                          SELECT id,?,?,price*?,? FROM products WHERE id=?""",
                       (customer_id or None, qty, qty, int(on_credit), product_id))
        try:
            self._transaction(work)
        except sqlite3.IntegrityError:
            raise ShopError("Customer not found")

    def debt(self, customer_id):
        return self.query(f"SELECT {DEBT_SQL.format(c='?')} AS due", (customer_id,) * 3)[0]["due"]

    def customers_with_debt(self):
        """One query instead of one per customer (refactoring R4)."""
        return self.query(f"SELECT c.*, {DEBT_SQL.format(c='c.id')} AS due FROM customers c ORDER BY c.name")

    def pay(self, customer_id, amount):
        amount = positive(amount, "Amount")

        def work(db):  # the debt check and the insert share one locked transaction (defect D1)
            due = db.execute(f"SELECT {DEBT_SQL.format(c='?')}", (customer_id,) * 3).fetchone()[0]
            if amount > due:
                raise ShopError("Payment is more than the amount owed")
            db.execute("INSERT INTO payments(customer_id,amount) VALUES(?,?)", (customer_id, amount))
        try:
            self._transaction(work)
        except sqlite3.IntegrityError:
            raise ShopError("Customer not found")

    # ---- legacy data -----------------------------------------------------------------------
    def import_opening_debts(self, rows):
        """rows: [(name, phone, amount)]. All rows are saved or none (see importer.py)."""
        def work(db):
            for name, phone, amount in rows:
                db.execute("INSERT OR IGNORE INTO customers(name,phone) VALUES(?,?)", (name, phone))
                customer_id = db.execute("SELECT id FROM customers WHERE phone=?", (phone,)).fetchone()[0]
                if db.execute("SELECT 1 FROM opening_debts WHERE customer_id=?", (customer_id,)).fetchone():
                    raise ShopError(f"{name} ({phone}) already has an opening balance")
                db.execute("INSERT INTO opening_debts(customer_id,amount) VALUES(?,?)", (customer_id, amount))
        self._transaction(work)
