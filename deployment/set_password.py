"""Change the admin password (run from the source folder): python ../deployment/set_password.py
Asks for the password so it never appears in shell history or the process list."""
import getpass, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from services import Shop, ShopError

try:
    new = getpass.getpass("New admin password (8+ characters): ")
    if new != getpass.getpass("Repeat: "):
        raise SystemExit("Passwords differ; nothing changed")
    Shop("shop.db").change_password("admin", new)
    print("Password changed")
except ShopError as error:
    raise SystemExit(str(error))
