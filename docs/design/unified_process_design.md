# Design in the Unified Process, and from design model to code

Course topics covered here: the role of design in the object-oriented process with the Unified Process; OO design models refined to reflect implementation; implementing the design in an OO language.

## 1. Where design sits in the Unified Process
UP is use-case driven, architecture-centric and iterative. Design is not a phase; it is a discipline that is worked in every iteration, with more weight in Elaboration.

| UP phase | Goal | Design activity in this project | Evidence |
|---|---|---|---|
| Inception | Scope and risks | Use cases chosen, risks listed (data loss, overpaid debt, wrong stock) | report s1-2 |
| Elaboration | Stable architecture, risky use cases built first | Layered architecture chosen; "record credit sale" built first because it needs a transaction | architecture_evaluation.md |
| Construction | Build the rest in increments | Design classes per use case, then code and tests | this document |
| Transition | Deploy, fix, hand over | Deployment scripts, backup, smoke test | deployment/ |

Disciplines per iteration: requirements -> analysis -> design -> implementation -> test, with design driven by use cases and checked against the architecture.

### From use case to code (one thread, "Record a credit sale")
1. Use case: shopkeeper records a sale on credit to a named customer.
2. Analysis classes (what exists in the problem): Product, Customer, Sale, Payment, Shopkeeper.
3. Design classes (what exists in the program, with responsibilities and signatures): `Shop` (facade with one method per use case), `ShopError`, validators, `LoginThrottle`, `Importer` module.
4. Interaction (sequence): see diagrams/diagrams.md "Credit sale (design level)".
5. Implementation: `Shop.sell()`; test: `test_credit_sale_and_payment`, `test_failed_sale_rolls_back_stock`.

## 2. Design models refined for implementation
Analysis-level models say *what*. Before coding they were refined with implementation decisions:

| Refinement | Analysis model | Refined design model | Code |
|---|---|---|---|
| Types and visibility | `Sale(product, customer, qty)` | `sell(product_id: int, qty: int, customer_id: int or None, on_credit: bool) -> None`; `_connect`, `_transaction` private | services.py |
| Associations to storage | Sale -- Product (many to one) | Foreign key `sales.product_id`, `PRAGMA foreign_keys=ON` | schema.sql |
| Navigability | Customer knows its Sales | Only one direction needed; debt computed by query, not stored | `debt()` |
| Derived data | Customer.debt attribute | Not stored: `debt = credit sales + opening debt - payments`; avoids update anomalies | DEBT_SQL |
| Error contract | "Sale fails if no stock" | Raises `ShopError`; unexpected errors propagate and are logged | app.py `action` |
| Collections | "Customers" | Result rows (`sqlite3.Row`) passed to templates; no domain objects | `customers_with_debt()` |
| Concurrency | none | One write transaction at a time (`BEGIN IMMEDIATE`) | `_transaction` |
| Dependencies | Layers | templates -> app.py -> services.py -> SQLite; validators and security helpers have no dependencies | package diagram |

### Design principles applied (and where)
| Principle | Where | Note |
|---|---|---|
| Single responsibility | validation.py (checks), security.py (tokens, throttle), importer.py (CSV), services.py (rules) | R1, R5 in refactoring log |
| Facade | `Shop` hides SQL from routes | Routes never import sqlite3 |
| Information expert | `Shop` owns the debt rule | Template only displays `due` |
| Low coupling | app.py imports only `Shop`, `ShopError`, security helpers | |
| Pure fabrication | `validation`, `LoginThrottle` do not model the shop but keep other classes simple | |
| Design by contract | Preconditions in each service method (robustness.md) | |
| Open for extension | New action = one entry in the `actions` map + one service method | See CR-002 impact |

### Honest assessment of the design
`Shop` now has 13 public methods across users, products, customers, sales, debts and import. That is acceptable at 150 lines but is the next smell: when a change request touches it again, split into `Catalog`, `Ledger` and `Accounts` behind the same facade (recorded as a refactoring candidate in the evolution log). Python functions in `validation.py` are not classes: this is a deliberate choice, since stateless checks have no object identity.

## 3. Implementing the design in an OO language
Python (3.10+) with Flask. Mapping rules the team follows:
| Design element | Implementation rule |
|---|---|
| Class | One class per file when it has state (`Shop`, `LoginThrottle`); stateless helpers are module functions |
| Exception hierarchy | One base for expected errors: `ShopError(Exception)`; do not subclass until two handlers need different handling |
| Public vs private | Leading underscore = private (`_connect`, `_transaction`, `_write`) |
| Interface/contract | Docstring states what the method guarantees and raises |
| Inheritance | Not used for reuse; composition and functions preferred (no deep trees in a 400-line program) |
| Polymorphism | Dependency injection of the clock into `LoginThrottle(clock=...)` so tests control time |
| Constants | Named at top of module (`MAX_NUMBER`, `RETRIES`) |
| Encapsulation of SQL | Only `Shop` and `importer.py` (via `Shop`) reach the database |

### Traceability: design element -> code -> test
| Design element | Code | Tests |
|---|---|---|
| Use case Log in | `Shop.login`, app `login` | test_login_page_and_home, test_wrong_password, test_login_is_throttled |
| Manage products | `add_product`, `update_product`, `delete_product` | test_input_boundaries, test_update_and_delete_missing_product_are_errors |
| Add customer | `add_customer` | test_duplicates_give_friendly_errors |
| Record sale | `sell` | test_credit_sale_and_payment, test_failed_sale_rolls_back_stock |
| Record payment | `pay`, `debt` | test_two_payments_cannot_overpay, test_bad_requests_are_rejected |
| Import old ledger | `importer.import_ledger`, `import_opening_debts` | tests/test_legacy.py (SalvagedImporter) |
