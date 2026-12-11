# Shop Inventory and Debt Management System (report draft, version 1.1.0)
Members and contributions: [TEAM: names, student IDs, and what each person really did; contributions must match the git history and the logs in docs/process]

## Abstract
A web application for small shops to track stock, sales and customer credit, replacing a paper ledger. It was built incrementally, then hardened through reviews, refactoring, legacy-data salvage, fault-tolerance work and a documented release and evolution process. Section 10 maps each course topic to its evidence (full table: docs/00_course_coverage_matrix.md).

## 1. Introduction and software process
Problem: paper records cause wrong balances and unnoticed low stock. User: shopkeeper. Scope: login, products, customers, cash and credit sales, repayments, import of old ledger debts. Out of scope: online payments, multiple branches.

- **Life cycle**: incremental delivery with a weekly iterative cycle and a retrospective; five increments; comparison of seven models and reasons for the choice in docs/process/process.md s1.
- **Levels of process definition**: organization (course), project (tailored process), team (TSP), individual (PSP): process.md s3.
- **Process infrastructure**: Git, issue IDs (CR-n, D-n), unit tests, templates, release script: process.md s4.
- **Process improvement and implementation**: PDCA retrospective; four implemented improvements PI-1..PI-4 with the data that triggered each.
- **Individual and team process**: PSP time and defect logs (templates and seeded defect log) in docs/process/psp_logs.md; TSP roles and weekly cycle in process.md s6. [TEAM: attach your own logs and role table with names.]

## 2. Requirements
Functional: FR1 log in; FR2 add, update, delete products; FR3 add customers; FR4 record sales and reduce stock; FR5 track debt and repayments; FR6 import opening debts from the old ledger (CR-001).
Non-functional: invalid input rejected; sale saved fully or not at all; passwords hashed; recoverable within one day of data; deployable in 15 minutes.
Traceability: FR1 `login()`; FR2 `add/update/delete_product()`; FR3 `add_customer()`; FR4 `sell()`; FR5 `debt()`, `pay()`, `customers_with_debt()`; FR6 `importer.import_ledger()`, `import_opening_debts()`. Test mapping: docs/design/unified_process_design.md s3. [TEAM: add elicitation notes: who you asked, when, what they said.]

## 3. Design (Unified Process, OO design)
Role of design in UP phases, use case to code thread, design models refined with types, visibility, derived data, error contracts and concurrency; principles applied; honest assessment (the `Shop` facade is growing): docs/design/unified_process_design.md. Diagrams (use cases, package, refined class, sequence with failure paths, activity, state, ER, deployment): diagrams/diagrams.md.

## 4. Architecture and its evaluation
Three candidates scored against a utility tree of ten quality scenarios: layered monolith 80, REST + SPA 75, REST + SPA + PostgreSQL 70 (re-weighted for a ten-branch growth scenario: 85, 82, 85, so the choice flips if that growth is real). ATAM-style sensitivity points, trade-offs, risks and fitness checks: docs/design/architecture_evaluation.md. Decision: layered monolith with SQLite.

## 5. Implementation (OO language) and robustness
Python and Flask; modules: app.py (routes), services.py (`Shop` facade), validation.py, security.py, importer.py. Mapping rules from design to code: unified_process_design.md s3.
Robustness (docs/robustness/robustness.md): error classes and policy; `ShopError` for user mistakes, one logged catch-all for unexpected errors; input checks at every entry with the tests that prove them; design by contract; fault tolerance table (rollback, locking and retry, verified backups, restore, health check, throttle, bad-import protection) with residual risks stated. [TEAM: add screenshots.]

## 6. Refactoring, legacy code and salvage
- Refactoring log R1-R7 with smells, named refactorings, safety nets, before/after and open candidates C1-C4: docs/quality/refactoring_log.md. Example result: 103 queries per home page for 100 customers became 3.
- Legacy: a sample legacy loader is pinned by characterization tests, its quirks catalogued (silent loss of "1,200", blank phones, swallowed errors), and the useful knowledge salvaged into `importer.py`: docs/quality/legacy_and_salvage.md. [TEAM: if you have a real inherited script, replace the sample.]

## 7. Testing and reviews
Automated: 41 tests (`python -m unittest discover -s tests`): service rules and boundaries (26 in test_shop.py including security and pages), legacy and importer (12), backup and restore (3). Evidence that the tests detect problems: run against the original `services.py`, the new tests fail on the original behaviour (for example unknown-id update, input bounds, health, friendly messages), except the payment-race test, which passed on the old code by timing luck; that defect (D1) is therefore justified by review argument as well as by the test (PI-2).
Reviews (reviews/): checklist, personal design review, personal code review (both seeded with ten real defects D1-D10 found by reading v0.9; two items stay open: D11 delete confirmation, C1 large facade), inspection record and walkthrough record forms. [TEAM: redo the personal reviews, hold at least one inspection and one walkthrough, and record the real data. Forms are not evidence until filled.]
System test: [TEAM: manual test script run on the deployed site with screenshots.]

## 8. Configuration, release, deployment, distribution, backup
docs/scm/scm_and_release.md: configuration items and baselines, branching and change control, audits, release process and checklist, deployment, distribution with checksum, backup targets (RPO 1 day, RTO 30 minutes). Tooling: VERSION, CHANGELOG.md, deployment/make_release.py, wsgi.py, smoke_test.py, backup.py, restore.py, set_password.py, deployment/guide.md. [TEAM: real git history with tags v0.9, v1.0.0, v1.1.0, live URL, restore drill result.]

## 9. Evolution and maintenance
docs/evolution/evolution_and_maintenance.md: types of maintenance with project examples, staged life model, evolution process and CR form, CR-001 (implemented, with impact analysis) and CR-002 sale returns (analysed, deferred), all eight Lehman's laws related to this project with the limits of one-release evidence.

## 10. Course coverage
See docs/00_course_coverage_matrix.md. Parts that need the team's own data are marked TEAM there and above.

## 11. Conclusion
Limitations: single user role, no sale returns, in-memory login throttle, one server and one database file. Future work: CR-002 returns after splitting `Shop` (C1, C2), receipts, roles, SMS reminders, delete confirmation (D11).
