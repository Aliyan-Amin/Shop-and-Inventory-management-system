
import sqlite3, tempfile, threading, unittest
from pathlib import Path
from unittest import mock
import support  # noqa: F401  (sets sys.path)
from services import Shop, ShopError
from security import LoginThrottle, same_token
from app import create_app


def new_shop():
    return Shop(str(Path(tempfile.mkdtemp()) / "t.db"))


class ServiceRules(unittest.TestCase):
    def setUp(self):
        self.shop = new_shop()
        self.shop.add_product("Sugar", 150, 10)
        self.shop.add_customer("Ali", "0300")

    def test_credit_sale_and_payment(self):
        self.shop.sell(1, 2, 1, True)
        self.shop.pay(1, 100)
        self.assertEqual(self.shop.debt(1), 200)

    def test_bad_requests_are_rejected(self):
        for call in (lambda: self.shop.sell(1, 11), lambda: self.shop.sell(1, -1),
                     lambda: self.shop.sell(1, 1, None, True), lambda: self.shop.pay(1, 5)):
            self.assertRaises(ShopError, call)

    def test_failed_sale_rolls_back_stock(self):
        self.assertRaises(ShopError, self.shop.sell, 1, 1, 99, True)
        self.assertEqual(self.shop.query("SELECT stock FROM products")[0][0], 10)

    # --- boundaries and robustness of inputs ---
    def test_input_boundaries(self):
        self.shop.sell(1, 10)
        for bad in ("0", "abc", "", None, "1.5", "10000001", "-3"):
            self.assertRaises(ShopError, self.shop.add_product, "X", bad, 1)
        self.assertRaises(ShopError, self.shop.add_product, "X" * 81, 5, 1)
        self.assertRaises(ShopError, self.shop.add_product, "   ", 5, 1)
        self.shop.add_product("Zero stock is fine", 5, 0)

    def test_duplicates_give_friendly_errors(self):
        self.assertRaises(ShopError, self.shop.add_product, "Sugar", 1, 1)
        self.assertRaises(ShopError, self.shop.add_customer, "Other", "0300")

    # --- Edit Customer tests ---
    def test_edit_customer_updates_name_and_phone(self):
        self.shop.edit_customer(1, "Ahmed", "0311")
        row = self.shop.query("SELECT name, phone FROM customers WHERE id=1")[0]
        self.assertEqual(tuple(row), ("Ahmed", "0311"))

    def test_edit_customer_rejects_duplicate_phone(self):
        self.shop.add_customer("Usman", "0322")
        self.assertRaises(ShopError, self.shop.edit_customer, 1, "Ahmed", "0322")
        row = self.shop.query("SELECT name, phone FROM customers WHERE id=1")[0]
        self.assertEqual(tuple(row), ("Ali", "0300"))

    def test_edit_customer_rejects_empty_fields(self):
        self.assertRaises(ShopError, self.shop.edit_customer, 1, "", "0311")
        self.assertRaises(ShopError, self.shop.edit_customer, 1, "Ahmed", "")

    def test_edit_customer_missing_customer_is_error(self):
        self.assertRaises(ShopError, self.shop.edit_customer, 999, "Ahmed", "0311")

    def test_edit_customer_does_not_change_debt(self):
        self.shop.sell(1, 3, 1, True)
        debt_before = self.shop.debt(1)
        self.shop.edit_customer(1, "Ahmed", "0311")
        self.assertEqual(self.shop.debt(1), debt_before)

    def test_update_and_delete_missing_product_are_errors(self):  # defect D2
        self.assertRaises(ShopError, self.shop.update_product, 999, 5, 5)
        self.assertRaises(ShopError, self.shop.delete_product, 999)

    def test_product_with_sales_cannot_be_deleted(self):
        self.shop.sell(1, 1)
        self.assertRaises(ShopError, self.shop.delete_product, 1)

    def test_customers_with_debt_matches_debt(self):  # refactoring R4
        self.shop.sell(1, 3, 1, True)
        row = self.shop.customers_with_debt()[0]
        self.assertEqual((row["name"], row["due"]), ("Ali", self.shop.debt(1)))
        self.assertEqual(row["due"], 450)

    def test_cash_sale_does_not_add_debt(self):
        self.shop.sell(1, 2, 1, False)
        self.assertEqual(self.shop.debt(1), 0)

    def test_two_payments_cannot_overpay(self):  # defect D1
        self.shop.sell(1, 2, 1, True)
        results = []

        def pay():
            try:
                self.shop.pay(1, 200)
                results.append("ok")
            except ShopError:
                results.append("refused")

        threads = [threading.Thread(target=pay) for _ in range(2)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(sorted(results), ["ok", "refused"])
        self.assertEqual(self.shop.debt(1), 100)

    def test_locked_database_is_retried_then_reported(self):
        calls = []

        def flaky(db):
            calls.append(1)
            if len(calls) < 3:
                raise sqlite3.OperationalError("database is locked")
            return "done"

        with mock.patch("time.sleep"):
            self.assertEqual(self.shop._transaction(flaky), "done")
            calls.clear()
            always = mock.Mock(side_effect=sqlite3.OperationalError("database is locked"))
            self.assertRaises(ShopError, self.shop._transaction, always)
            self.assertEqual(always.call_count, 3)

    def test_other_database_errors_are_not_hidden(self):
        boom = mock.Mock(side_effect=sqlite3.OperationalError("disk I/O error"))
        self.assertRaises(sqlite3.OperationalError, self.shop._transaction, boom)

    def test_password_change(self):
        self.assertRaises(ShopError, self.shop.change_password, "admin", "short")
        self.assertRaises(ShopError, self.shop.change_password, "nobody", "long enough 1")
        self.shop.change_password("admin", "long enough 1")
        self.assertTrue(self.shop.login("admin", "long enough 1"))
        self.assertFalse(self.shop.login("admin", "admin123"))


class Security(unittest.TestCase):
    def test_throttle_blocks_then_unblocks(self):
        now = [0]
        t = LoginThrottle(limit=3, lock_seconds=60, clock=lambda: now[0])
        for _ in range(3):
            self.assertFalse(t.blocked("a"))
            t.failed("a")
        self.assertTrue(t.blocked("a"))
        self.assertFalse(t.blocked("b"))
        now[0] = 61
        self.assertFalse(t.blocked("a"))
        t.succeeded("a")

    def test_same_token(self):
        self.assertTrue(same_token("abc", "abc"))
        self.assertFalse(same_token("abc", "abd"))
        self.assertFalse(same_token(None, None))
        self.assertFalse(same_token("", ""))


class Pages(unittest.TestCase):
    def setUp(self):
        self.path = str(Path(tempfile.mkdtemp()) / "t.db")
        self.client = create_app(self.path).test_client()

    def token(self):
        self.client.get("/login")
        with self.client.session_transaction() as s:
            return s["token"]

    def login(self, password="admin123"):
        return self.client.post("/login", data={
            "username": "admin",
            "password": password,
            "token": self.token()
        }, follow_redirects=True)

    def post(self, url, **data):
        with self.client.session_transaction() as s:
            data["token"] = s["token"]
        return self.client.post(url, data=data, follow_redirects=True)

    def test_login_page_and_home(self):
        self.assertIn(b"New sale", self.login().data)

    def test_wrong_password(self):
        self.assertIn(b"Wrong username or password", self.login("nope").data)

    def test_login_is_throttled(self):
        for _ in range(5):
            self.login("nope")
        self.assertIn(b"Too many wrong attempts", self.login().data)

    def test_pages_need_login(self):
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_post_without_token_is_rejected(self):
        self.login()
        self.assertEqual(self.client.post("/action/product", data={"name": "x"}).status_code, 400)

    def test_session_is_renewed_at_login(self):
        before = self.token()
        self.login()
        with self.client.session_transaction() as s:
            self.assertNotEqual(s["token"], before)

    def test_health_is_public(self):
        r = self.client.get("/health")
        self.assertEqual((r.status_code, r.data), (200, b"ok"))

    def test_unknown_page_and_action(self):
        self.login()
        self.assertEqual(self.client.get("/nope").status_code, 404)
        with self.client.session_transaction() as s:
            token = s["token"]
        self.assertEqual(self.client.post("/action/hack", data={"token": token}).status_code, 404)

    def test_garbage_form_values_never_crash(self):
        self.login()
        for payload in (
            {"product_id": "abc", "qty": "x"},
            {"product_id": "1", "qty": "1", "customer_id": "zzz", "credit": "on"}
        ):
            self.assertEqual(self.post("/action/sale", **payload).status_code, 200)

    def test_user_sees_friendly_messages(self):
        self.login()
        self.assertIn(b"Price must be a whole number",
                      self.post("/action/product", name="A", price="x", stock="1").data)
        self.assertIn(b"Saved",
                      self.post("/action/product", name="A", price="5", stock="1").data)
        self.assertIn(b"Product not found",
                      self.post("/action/delete", id="999").data)

    # --- Edit Customer web route test ---
    def test_edit_customer_route_with_token(self):
        self.login()
        self.post("/action/customer", name="Ali", phone="0300")

        page = self.post(
            "/action/editcustomer",
            id="1",
            name="Ahmed",
            phone="0311"
        )

        self.assertIn(b"Ahmed", page.data)
        self.assertIn(b"0311", page.data)

    def test_unexpected_error_is_hidden_and_logged(self):
        self.login()
        with mock.patch("services.Shop.add_customer", side_effect=RuntimeError("secret detail")):
            page = self.post("/action/customer", name="A", phone="1")
        self.assertIn(b"Could not save", page.data)
        self.assertNotIn(b"secret detail", page.data)


if __name__ == "__main__":
    unittest.main()
