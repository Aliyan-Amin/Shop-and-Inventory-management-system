# Deployment guide (example: PythonAnywhere; any host that runs Flask works the same way)

## Environments
| | Development | Production |
|---|---|---|
| Start | `python app.py` | WSGI file imports `application` from `source/wsgi.py` |
| Database | `source/shop.db` (throw-away) | `/home/<you>/data/shop.db` (outside the code folder) |
| Secrets | defaults, demo password | environment variables below |

## Configuration (environment variables)
| Name | Required in production | Meaning |
|---|---|---|
| SECRET_KEY | yes | long random text; sessions end on restart if missing |
| SHOP_DB | yes | full path of the database file |
| ADMIN_PASSWORD | first start only | password given to the new `admin` account |
| HTTPS_ONLY | yes on https | `1` marks cookies Secure |
| SHOP_LOG | no | log file path (default `shop.log`) |

Create a key: `python -c "import secrets; print(secrets.token_hex(32))"`

## First deployment
1. Unzip the release (`dist/ShopSystem-<version>.zip`); check its `.sha256`.
2. `pip install --user -r source/requirements.txt`
3. Set the variables above in the WSGI file (before the import) and point the web app at `source/wsgi.py`.
4. Reload. Run `python deployment/smoke_test.py https://your-site/` then log in and make one test sale.
5. If you used the demo password: `cd source && python ../deployment/set_password.py`.
6. Load old ledger data once (optional): `cd source && python importer.py ../legacy/sample_ledger.csv`.
7. Schedule `python ../deployment/backup.py shop.db /home/<you>/backups 14` daily.
8. Record the live URL and the version in the report.

## Upgrade (every later release)
1. `python deployment/backup.py` (never upgrade without a fresh backup).
2. Upload the new release over the code folder. The database is not in it, so data is untouched.
3. Reload. The schema upgrades itself (`CREATE ... IF NOT EXISTS`).
4. Smoke test. If it fails go to Rollback.

## Rollback
1. Put the previous release's files back (keep the last two zips).
2. If data was damaged: stop the app, `python ../deployment/restore.py <backup>`, start the app.
3. Smoke test; write an incident note (what failed, what was restored, what is lost since the backup).

## Backup and recovery targets
Daily backup, 14 kept, each verified by `PRAGMA integrity_check`. Worst-case data loss about 1 day (RPO). Restore takes minutes (RTO). Do one restore drill per release and record it.
