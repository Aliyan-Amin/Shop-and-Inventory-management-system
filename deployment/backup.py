"""Back up the database safely while the app runs.

  python ../deployment/backup.py [shop.db] [backups] [keep]     (run from the source folder)

Makes backups/backup-YYYYmmdd-HHMMSS.db with SQLite's online backup, checks the copy with
PRAGMA integrity_check, and keeps only the newest `keep` copies (default 7).
Exit code 0 = backup verified, 1 = failed (so a scheduler can alert you).
"""
import sqlite3, sys, time
from pathlib import Path


def backup(db_path="shop.db", folder="backups", keep=7):
    if not Path(db_path).exists():
        raise SystemExit(f"{db_path} not found. Run this from the source folder.")
    Path(folder).mkdir(exist_ok=True)
    target_path = Path(folder) / f"backup-{time.strftime('%Y%m%d-%H%M%S')}.db"
    source, target = sqlite3.connect(db_path), sqlite3.connect(target_path)
    try:
        source.backup(target)
        result = target.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        target.close(); source.close()
    if result != "ok":
        target_path.unlink()
        raise SystemExit(f"Backup FAILED integrity check: {result}")
    for old in sorted(Path(folder).glob("backup-*.db"))[:-keep]:
        old.unlink()  # retention: do not fill the disk
    return target_path


if __name__ == "__main__":
    args = sys.argv[1:]
    print("Backup saved and verified:", backup(*(args[:2] + [int(args[2])] if len(args) > 2 else args)))
