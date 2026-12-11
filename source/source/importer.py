"""Salvaged from legacy/ledger_loader_old.py: read the old ledger CSV and load opening debts.

Kept from the legacy script: the file layout (name, phone, balance) and header row.
Changed on purpose (each is pinned by a test in tests/test_legacy.py):
  - bad lines are reported with their line number instead of silently skipped
  - names are trimmed, not upper-cased
  - a missing phone or a negative/non-numeric balance is an error
  - "1,200" is read as 1200 only when quoted; an unquoted extra comma is an error, not "1"
  - nothing is saved unless every line is valid (all or nothing)
"""
import csv
import io
from pathlib import Path

from validation import ShopError, required, whole_number

EXPECTED_HEADER = ["name", "phone", "balance"]


def parse_ledger(text):
    """Return (rows, errors). rows = [(name, phone, amount)], errors = ["line 3: ..."]."""
    rows, errors, seen = [], [], set()
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if [h.strip().lower() for h in header or []] != EXPECTED_HEADER:
        return [], ["line 1: header must be name,phone,balance"]
    for number, parts in enumerate(reader, start=2):
        if not any(p.strip() for p in parts):
            continue  # blank line
        if len(parts) != 3:
            errors.append(f"line {number}: expected 3 columns, found {len(parts)}")
            continue
        try:
            name = required(parts[0], "Name")
            phone = required(parts[1], "Phone")
            balance = parts[2].replace(",", "").strip()
            if balance == "0":
                continue  # nothing owed
            amount = whole_number(balance, "Balance")
        except ShopError as error:
            errors.append(f"line {number}: {error}")
            continue
        if phone in seen:
            errors.append(f"line {number}: phone {phone} appears twice")
            continue
        seen.add(phone)
        rows.append((name, phone, amount))
    return rows, errors


def import_ledger(shop, path):
    """Load a ledger file. Raises ShopError listing every bad line, saving nothing if any exist."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise ShopError(f"Cannot read {path}: {error}")
    rows, errors = parse_ledger(text)
    if errors:
        raise ShopError("; ".join(errors))
    shop.import_opening_debts(rows)
    return len(rows)


if __name__ == "__main__":  # python importer.py ../legacy/sample_ledger.csv
    import sys
    from services import Shop
    try:
        print(f"Imported {import_ledger(Shop('shop.db'), sys.argv[1])} opening balances")
    except (ShopError, IndexError) as error:
        raise SystemExit(f"Nothing imported. {error or 'usage: python importer.py ledger.csv'}")
