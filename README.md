# Shop Inventory and Debt Management System (v1.1.0)
Members: (add names)

## Run (Python 3.10+)
```
cd source
pip install -r requirements.txt
python app.py        # open http://127.0.0.1:5000
```
Demo login: `admin` / `admin123` (local demo only). For real use set `ADMIN_PASSWORD` before the first start, or run `python ../deployment/set_password.py`, and set `SECRET_KEY` (see deployment/guide.md).

## Test
```
python -m unittest discover -s tests          # 41 tests
```

## Useful commands (from `source/`)
| Task | Command |
|---|---|
| Load sample products and customers | `python ../database/load_sample.py` |
| Import old ledger debts | `python importer.py ../legacy/sample_ledger.csv` (the sample deliberately contains bad lines, so it is refused and every bad line is listed; use a clean file to import) |
| Back up / restore | `python ../deployment/backup.py` / `python ../deployment/restore.py backups/<file>` |
| Build a release (from project folder) | `python deployment/make_release.py` |
| Health check | `python deployment/smoke_test.py http://127.0.0.1:5000` |

## Folder map
| Folder | Content | Course area |
|---|---|---|
| source/ | app, services (Shop facade), validation, security, importer, templates | Design, implementation, robustness |
| tests/ | unit, page, legacy, deployment tests | Quality, robustness |
| database/ | schema (self-upgrading), sample data | Configuration |
| legacy/ | sample legacy loader and ledger (pinned by tests) | Legacy, salvage |
| diagrams/ | use case, package, class, sequence, activity, state, ER, deployment | Design |
| reviews/ | checklist, personal reviews, inspection and walkthrough records | Reviews |
| deployment/ | guide, backup, restore, password, smoke test, release builder | Release, deployment, backup |
| docs/process, design, quality, robustness, scm, evolution | One document per course area | All |
| report/ | report draft | All |
| CHANGELOG.md, VERSION | Release record | Configuration, release |

Start with docs/00_course_coverage_matrix.md: it lists every required topic, where it is covered and what the team must still fill in with its own data.
