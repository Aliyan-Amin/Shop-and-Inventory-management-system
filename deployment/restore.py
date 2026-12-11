"""Restore the database from a backup. STOP THE APP FIRST.

  python ../deployment/restore.py backups/backup-20261211-101500.db [shop.db]

Checks the backup is a healthy SQLite file, saves the current database as before-restore-*.db,
then copies the backup into place. Nothing is changed if any check fails.
"""
import shutil, sqlite3, sys, time
from pathlib import Path


def restore(backup_path, db_path="shop.db"):
    if not Path(backup_path).exists():
        raise SystemExit(f"{backup_path} not found")
    check = sqlite3.connect(backup_path)
    try:
        ok = check.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        has_tables = check.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='products'").fetchone()[0]
    except sqlite3.DatabaseError as error:
        raise SystemExit(f"Not a valid backup: {error}")
    finally:
        check.close()
    if not (ok and has_tables):
        raise SystemExit("Backup failed the health check; nothing was changed")
    saved = None
    if Path(db_path).exists():
        saved = f"before-restore-{time.strftime('%Y%m%d-%H%M%S')}.db"
        shutil.copy2(db_path, saved)
    shutil.copy2(backup_path, db_path)
    return saved


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    saved = restore(*sys.argv[1:3])
    print("Restored." + (f" Previous database kept as {saved}" if saved else ""))
