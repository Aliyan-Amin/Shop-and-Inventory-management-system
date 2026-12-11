# Refactoring log

Course topic: refactoring concepts on small projects. Refactoring = changing structure without changing behaviour, in small steps, with tests green before and after. Bug fixes are logged separately (D-numbers in docs/process/psp_logs.md) because they change behaviour.

## Rules followed
1. Tests green before starting (baseline: 4 tests passed on the code as received).
2. One refactoring at a time; run tests after each.
3. Do not mix refactoring and new features in one commit (suggested commit prefix `refactor:`).
4. Smell first, then the named refactoring, then evidence.

## Log
| ID | Smell | Refactoring | Where | Safety net |
|---|---|---|---|---|
| R1 | Validation and the error type live inside the service class file; app and importer both need them (divergent change) | Extract Module, Move Function | `validation.py` (new), `services.py` re-exports `ShopError` so old imports still work | original 4 tests unchanged and green |
| R2 | Duplicated number parsing: `update_product` repeated what `positive` does, with a different range | Consolidate Duplicate Code, generalize `positive` into `whole_number(value, field, minimum)` | `validation.py`, `services.py` | test_input_boundaries |
| R3 | Duplicated connect / commit / rollback code in `_write` and `sell` | Extract Method: `_transaction(work)` | `services.py` | test_failed_sale_rolls_back_stock, all sale tests |
| R4 | N+1 queries: `home()` called `debt()` once per customer | Replace Loop with Query; Move Method into the service | `Shop.customers_with_debt`, `app.home` | test_customers_with_debt_matches_debt |
| R5 | Security logic (token compare, throttle) tangled in routes | Extract Class/Module | `security.py` | Security tests with injected clock |
| R6 | Debt formula written twice in two SQL strings | Extract Constant (`DEBT_SQL` used by `debt()`, `pay()` and `customers_with_debt()`) | `services.py` | debt/pay/import tests agree on the same numbers |
| R7 | Magic numbers and strings (`10_000_000`, retry count) | Replace Magic Number with Named Constant | `MAX_NUMBER`, `RETRIES`, `MAX_TEXT` | boundary tests |
| R8 | Silent success when nothing changed | (This is a bug fix, D2, not a refactoring) | | |

### Before / after: R3 and R4
Before (app.py, R4):
```python
customers = [dict(c, due=shop.debt(c["id"])) for c in shop.query("SELECT * FROM customers ORDER BY name")]
```
After:
```python
customers=shop.customers_with_debt()
```
Before (services.py, R3): `_write` and `sell` each did `with closing(self._connect()) as db, db:` with their own error handling. After: both call `self._transaction(work)` once, which also adds the lock retry in one place.

### Measures (v0.9 -> v1.1.0)
| Measure | Before | After |
|---|---|---|
| Source lines (all `source/*.py`) | 177 | 415 (includes new features: importer, security, wsgi) |
| Modules | 2 | 6 |
| Tests | 4 | 41 |
| DB queries on home page for 100 customers | 103 | 3 |

## Open refactoring candidates
| ID | Smell | Proposed refactoring | Trigger |
|---|---|---|---|
| C1 | `Shop` has 13 public methods (9 in v0.9) (large class) | Extract Class: Catalog, Ledger, Accounts behind the same facade | Next feature that touches `Shop` (CR-002) |
| C2 | `app.home` still holds SQL | Move queries to `Shop.recent_sales()`, `Shop.products()` | With C1 |
| C3 | `create_app` is a long function | Split into Flask blueprints | When a second page exists |
| C4 | Templates repeat form markup | Jinja macros | When a third form style appears |

## What we did not refactor, and why
The legacy script (legacy/ledger_loader_old.py) is untouched until characterization tests exist; see legacy_and_salvage.md. Refactoring without a safety net is rewriting.
