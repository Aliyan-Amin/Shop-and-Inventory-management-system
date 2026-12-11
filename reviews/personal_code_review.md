# Personal code review (PSP2)
Reviewer: TEAM: name   Date: TEAM   Files: source/*.py, templates, tests   Review rate (LOC/hour): TEAM (aim at most 200)

Method: compile and run tests first (review is for what tests cannot see). Read one file at a time with the Code, Robustness and Security checklists. Do not fix while reading; log, then fix, then re-run tests.

| # | File : function | Finding | Type | Defect ID | Status |
|---|---|---|---|---|---|
| 1 | services.py : pay | Debt read in one transaction, payment inserted in another | logic / concurrency | D1 | fixed, test |
| 2 | services.py : update_product, delete_product | No error when no row changed | input check | D2 | fixed, test |
| 3 | app.py : create_app | `secrets.token_hex` key per start | configuration | D3 | fixed (warning, env) |
| 4 | app.py : guard | `!=` on token | security | D4 | fixed, test |
| 5 | app.py : login | Session reused after login | security | D5 | fixed, test |
| 6 | backup.py | No integrity check, no retention | operations | D6 | fixed, tests |
| 7 | importer-style file read | Open file never closed | resource | D7 | fixed (-W error::ResourceWarning clean for source/) |
| 8 | services.py : __init__ | Fixed demo password | security | D8 | fixed |
| 9 | app.py : login | Unlimited attempts | security | D9 | fixed, test |
| 10 | app.py : home | N+1 queries | performance | D10 | fixed, test |
| 11 | templates/home.html | Delete has no confirmation | usability | D11 | **open**, accepted for v1.1.0 |
| 12 | services.py : Shop | 13 public methods | design smell | C1 | **open**, candidate |

Not found by review but by tests: none yet (record here when it happens; this is the number that shows review quality).

Reviewer must re-run the review personally and confirm each row: TEAM: signature.
