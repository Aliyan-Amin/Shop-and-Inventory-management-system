# Changelog
Format: Keep a Changelog. Versions: MAJOR.MINOR.PATCH (see docs/scm/scm_and_release.md).

## 1.1.0
Added
- CR-001: import opening debts from the old paper-ledger CSV (`source/importer.py`, table `opening_debts`).
- `/health` endpoint, `wsgi.py`, `deployment/` restore, set_password, smoke_test, make_release scripts.
- Login throttling, `ADMIN_PASSWORD` and `SECRET_KEY` from the environment.
Fixed
- D1: payment check and insert were not in one transaction (two payments could overpay a debt).
- D2: updating or deleting a product that does not exist reported "Saved".
- D3: temporary secret key logged out users on every restart (now warned about; set SECRET_KEY).
- D4: CSRF token compared in non-constant time.   D5: session not renewed at login.
- D6: backup was never verified or pruned.   D7: importer-style file read leaked a file handle.
Changed (refactoring, no behaviour change)
- R1-R6, see docs/quality/refactoring_log.md.
Upgrade: back up first (`deployment/backup.py`), deploy, restart. The schema upgrades itself on start.

## 1.0.0
- Baseline as received (v0.9 code + sample docs), tagged as the first release candidate.
