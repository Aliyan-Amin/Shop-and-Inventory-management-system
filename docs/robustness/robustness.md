# Robustness: error handling, exceptions, input checking, fault tolerance

## 1. Error classes and who handles them
| Class | Example | Handling policy |
|---|---|---|
| User error (expected) | quantity "abc", not enough stock, duplicate phone | `ShopError` with a message the shopkeeper can act on; shown on screen; not logged as an error |
| Environment fault (expected sometimes) | database locked, disk full, file unreadable | retry if transient (`RETRIES=3`), else a plain message ("busy, try again") and a log entry |
| Programming error (unexpected) | bug, `KeyError`, bad SQL | never shown to the user in detail; caught at one place (`app.action`), logged with stack trace, user sees "Could not save. Please try again."; fixed by a developer |
| Attack | forged form, password guessing | rejected early (CSRF check, throttle), logged as warnings |

## 2. Exception handling design
- One base class for expected failures: `ShopError(Exception)`; its message is user-safe by construction.
- **Raise early, catch late**: services raise; only `app.action` and the error handlers catch. Services do not print or flash.
- Translate low-level exceptions at the boundary: `sqlite3.IntegrityError` becomes a specific `ShopError` ("This product already exists"); other `OperationalError` values are *not* translated (test_other_database_errors_are_not_hidden) so real faults are not hidden.
- No bare `except:` and no `except Exception: pass`. The only broad `except Exception` logs with `logging.exception` and shows a generic message.
- Transactions: every write is all-or-nothing; any exception triggers rollback (`_transaction`).
- Finally/cleanup: connections are always closed (`contextlib.closing`).
- HTTP errors: 400 (bad or expired form), 404, 500 handled with plain messages; `/health` returns 503 on database failure.

## 3. Making methods robust: input checks at every entry
Rule: a method never trusts its caller, even when the caller is our own route. Checks live in `validation.py` and run before any database work.

| Entry | Checks | Failure message | Test |
|---|---|---|---|
| add_product(name, price, stock) | name non-empty, at most 80 chars; price whole number 1 to 10,000,000; stock whole number 0 to 10,000,000 | "Price must be a whole number" etc. | test_input_boundaries |
| update_product(id, price, stock) | same; id must exist | "Product not found" | test_update_and_delete_missing_product_are_errors |
| delete_product(id) | id must exist; no sales reference it | "...has sales, so it cannot be deleted" | test_product_with_sales_cannot_be_deleted |
| add_customer(name, phone) | both required; phone unique | "...already registered" | test_duplicates_give_friendly_errors |
| sell(product, qty, customer, credit) | qty 1 to 10,000,000; credit needs customer; stock at least qty (checked inside the UPDATE); customer exists | "Not enough stock, or product not found" | test_bad_requests_are_rejected, test_failed_sale_rolls_back_stock |
| pay(customer, amount) | amount 1 to 10,000,000; at most the debt, checked inside the same transaction | "Payment is more than the amount owed" | test_two_payments_cannot_overpay |
| import_ledger(file) | readable UTF-8 file, header, three columns, phone present and unique, balance 1 to 10,000,000; all or nothing | list of line numbers | tests/test_legacy.py |
| login(user, password) | throttle, constant-time hash check | "Wrong username or password" (same text for both cases) | test_wrong_password, test_login_is_throttled |
| change_password | at least 8 characters, user exists | | test_password_change |
| Any POST | CSRF token present and equal (constant time) | 400 | test_post_without_token_is_rejected |

### Design by contract (selected methods)
| Method | Precondition | Postcondition | Invariant |
|---|---|---|---|
| sell | qty valid; product exists; stock >= qty; credit => customer | stock decreased by qty and one sale row exists, or nothing changed | stock >= 0 (also a database CHECK) |
| pay | amount valid; amount <= current debt | one payment row; debt decreased by amount, or nothing changed | debt >= 0 |
| import_opening_debts | rows validated | every row saved, or none | at most one opening debt per customer |

Defence in depth: the same rules exist in code (friendly message) and in the database (`CHECK`, `UNIQUE`, `FOREIGN KEY`), so a bug in one layer cannot corrupt data.

## 4. Fault tolerance
| Fault | Detection | Tolerance / recovery | Residual risk | Evidence |
|---|---|---|---|---|
| Crash or power cut mid-sale | SQLite journal | Transaction rolled back on restart; no half sale | none known | test_failed_sale_rolls_back_stock |
| Two requests write at once | `database is locked` | `BEGIN IMMEDIATE` serializes; wait 5 s; retry 3 times; then "busy" message | long outage of the lock holder | test_locked_database_is_retried_then_reported |
| Race on a business rule (overpay) | review (D1) | Check and write in one locked transaction | none known | test_two_payments_cannot_overpay |
| Database file damaged or deleted | `/health` fails; `PRAGMA integrity_check` | Verified daily backup, `restore.py` keeps the damaged file | up to 1 day of data (RPO) | tests/test_deployment.py |
| Backup itself corrupt | integrity check right after backup | Bad copy deleted, exit code 1 | none | test_deployment.py |
| Bad restore file | health check before copy | Nothing changed | none | test_bad_inputs_change_nothing |
| Bad import file | line-by-line validation | Nothing saved, every bad line reported | none | tests/test_legacy.py |
| Password guessing | throttle | Username locked 60 s after 5 failures | per process memory only | test_login_is_throttled |
| Missing SECRET_KEY | start-up check | Warning logged; sessions end on restart | users must log in again | guide.md |
| Demo password left in place | start-up check | Warning in log | an operator can ignore it | startup warning |
| App down | `/health`, `smoke_test.py` | Host restarts; operator alerted by failing smoke test | no automatic failover | |

### Known limits (stated honestly)
Single database file and single server: no failover. The throttle does not survive restarts. No audit table. Disk-full is reported as a generic error. These are accepted for one shop and listed as risks in architecture_evaluation.md.

## 5. Checking robustness
- Boundary and invalid-input tests for every entry (41 tests in total).
- Garbage form values through the real routes (test_garbage_form_values_never_crash).
- Fault injection with `mock` (locked database, unexpected error): test_locked_database_is_retried_then_reported, test_unexpected_error_is_hidden_and_logged.
- Review checklist section "Robustness" (reviews/checklist.md).
