# Personal and team logs (PSP/TSP templates)
Copy this file per member (`psp_<name>.md`). Enter real data only.

## Time log
| Date | Task ID | Phase (plan/design/code/review/test/doc) | Start | Stop | Interruptions (min) | Delta min |
|---|---|---|---|---|---|---|
| TEAM | | | | | | |

## Defect log (format used by every member)
Fields: ID, date, found in phase, injected in phase, type (logic, interface, input check, data, security, doc, build), fix time, description.

Seed entries below come from the review of the baseline code (v0.9, as received). They were found by reading the code and fixed in v1.1.0. Reviewers must confirm or reject each one in their own log.
| ID | Found in | Injected in | Type | Description | Fixed in | Test |
|---|---|---|---|---|---|---|
| D1 | code review | code | logic / concurrency | `pay()` read the debt, then inserted in a second transaction; two payments at once could exceed the debt | services.py `pay` | test_two_payments_cannot_overpay (timing-dependent, see PI-2) |
| D2 | code review | code | input check | `update_product` / `delete_product` on an unknown id showed "Saved" | services.py `_write(on_missing=)` | test_update_and_delete_missing_product_are_errors |
| D3 | design review | design | configuration | Random secret key per start: users logged out on restart, sessions differ between workers | app.py warning, SECRET_KEY env | deployment/guide.md; manual |
| D4 | code review | code | security | CSRF token compared with `!=` | security.same_token | test_same_token |
| D5 | code review | code | security | Session kept after login (fixation) | app.py `session.clear()` | test_session_is_renewed_at_login |
| D6 | design review | design | operations | Backup not verified, no retention, no restore tool | backup.py, restore.py | test_deployment.py |
| D7 | code review | code | resource | File handle left open in file reading (found while salvaging; the same leak remains in the legacy script by design) | importer.py | run with `-W error::ResourceWarning` |
| D8 | code review | design | security | Default password `admin123` was the only option | ADMIN_PASSWORD, set_password.py, startup warning | test_password_change |
| D9 | design review | design | security | No limit on wrong passwords | security.LoginThrottle | test_login_is_throttled |
| D10 | code review | code | performance | One debt query per customer on every page load | `customers_with_debt()` | test_customers_with_debt_matches_debt |

## Plan summary (per increment)
| | Planned | Actual | To date |
|---|---|---|---|
| Size (LOC changed) | | | |
| Effort (hours) | | | |
| Defects injected / removed by phase | | | |
| Review time / coding time ratio (aim 0.5 or more) | | | |

## Team weekly record (TSP)
| Week | Tasks planned | Done | Hours est. | Hours actual | Defects open | Risks / actions |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
