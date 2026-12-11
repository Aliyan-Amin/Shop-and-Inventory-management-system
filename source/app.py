import logging, os, secrets
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from security import LoginThrottle, same_token
from services import Shop, ShopError

PUBLIC_ENDPOINTS = ("login", "static", "health")


def create_app(db_path=None):
    app = Flask(__name__)
    logging.basicConfig(filename=os.environ.get("SHOP_LOG", "shop.log"), level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    app.secret_key = os.environ.get("SECRET_KEY")
    if not app.secret_key:  # sessions would end on every restart and differ between workers
        logging.warning("SECRET_KEY is not set; using a temporary key. Set it before deploying.")
        app.secret_key = secrets.token_hex(16)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=os.environ.get("HTTPS_ONLY") == "1")
    shop = Shop(db_path or os.environ.get("SHOP_DB", "shop.db"))
    throttle = LoginThrottle()

    @app.before_request
    def guard():
        session.setdefault("token", secrets.token_hex(16))
        if request.method == "POST" and not same_token(request.form.get("token"), session["token"]):
            abort(400)
        if request.endpoint not in PUBLIC_ENDPOINTS and "user" not in session:
            return redirect(url_for("login"))

    @app.get("/health")
    def health():
        try:
            return ("ok", 200) if shop.health() else ("database check failed", 503)
        except Exception:
            logging.exception("health check failed")
            return "database unreachable", 503

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "")
            if throttle.blocked(username):
                flash("Too many wrong attempts. Wait a minute and try again.")
            elif shop.login(username, request.form.get("password", "")):
                throttle.succeeded(username)
                session.clear()  # new session after login (prevents session fixation)
                session["token"], session["user"] = secrets.token_hex(16), username
                logging.info("login ok: %s", username)
                return redirect(url_for("home"))
            else:
                throttle.failed(username)
                logging.warning("login failed: %s", username)
                flash("Wrong username or password")
        return render_template("login.html")

    @app.route("/")
    def home():
        return render_template("home.html", customers=shop.customers_with_debt(),
            products=shop.query("SELECT * FROM products ORDER BY name"),
            sales=shop.query("""SELECT s.*,p.name product,c.name customer FROM sales s
                JOIN products p ON p.id=s.product_id LEFT JOIN customers c ON c.id=s.customer_id
                ORDER BY s.id DESC LIMIT 10"""))

    @app.post("/action/<name>")
    def action(name):
        f = request.form
        actions = {
            "product": lambda: shop.add_product(f.get("name"), f.get("price"), f.get("stock")),
            "customer": lambda: shop.add_customer(f.get("name"), f.get("phone")),
            "sale": lambda: shop.sell(f.get("product_id"), f.get("qty"), f.get("customer_id"), "credit" in f),
            "payment": lambda: shop.pay(f.get("customer_id"), f.get("amount")),
            "update": lambda: shop.update_product(f.get("id"), f.get("price"), f.get("stock")),
            "delete": lambda: shop.delete_product(f.get("id")),
            "password": lambda: shop.change_own_password(session["user"], f.get("old"), f.get("new"), f.get("confirm")),
        }
        if name not in actions:
            abort(404)
        try:
            actions[name]()
            logging.info("%s saved by %s", name, session["user"])
            flash("Saved")
        except ShopError as error:  # user mistake: show the message
            flash(str(error))
        except Exception:  # our fault: log everything, show nothing technical
            logging.exception("%s failed", name)
            flash("Could not save. Please try again.")
        return redirect(url_for("home"))

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.errorhandler(400)
    def bad_request(_):
        return "Bad request (the page may have expired). Go back and reload.", 400

    @app.errorhandler(404)
    def not_found(_):
        return "Page not found", 404

    @app.errorhandler(500)
    def server_error(_):
        logging.exception("unhandled error")
        return "Something went wrong. It has been logged.", 500
    return app

if __name__ == "__main__":
    create_app().run()
