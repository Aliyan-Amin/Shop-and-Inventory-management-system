"""Production entry point: gunicorn/PythonAnywhere import `application` from here.
Needs SECRET_KEY, SHOP_DB (full path), optionally ADMIN_PASSWORD and HTTPS_ONLY=1 in the environment."""
from app import create_app
application = create_app()
