# Software evolution and maintenance

Course topics covered here: evolution processes and activities, basic concepts of evolution and maintenance, Lehman's Laws.

## 1. Concepts
| Concept | Definition | Here |
|---|---|---|
| Software evolution | The continued change of a system in use so that it stays useful | v0.9 -> v1.0 -> v1.1 |
| Maintenance | Modifying software after delivery | Everything after the first release |
| Corrective | Fix faults | D1, D2, D4, D5, D7 |
| Adaptive | Fit a changed environment | wsgi.py, environment-based configuration, hosting |
| Perfective | New or improved features and performance | CR-001 import, D10 query speed, throttle |
| Preventive | Improve structure to ease future change | R1-R7 refactoring, tests, restore tooling |

Staged model of a system's life (Rajlich and Bennett): initial development -> **evolution** (this project now) -> servicing (only fixes) -> phase-out -> close-down. Moving from evolution to servicing is a decision, taken when changes become too costly relative to value (watch Lehman II and VII below).

## 2. Evolution process and activities
```mermaid
flowchart LR
 A[Change request raised] --> B[Triage and impact analysis]
 B --> C{Approve?}
 C -- no --> Z[Close with reason]
 C -- yes --> D[Plan: branch, estimate, tests first]
 D --> E[Implement and refactor]
 E --> F[Review and test, including regression]
 F --> G[Update docs, CHANGELOG, version]
 G --> H[Release, deploy, smoke test]
 H --> I[Monitor and learn: logs, feedback, retrospective]
```
Activities: change request handling, impact analysis, program comprehension (read tests first), regression testing, re-documentation, release. Each links to the SCM process (docs/scm).

### Change request form
| Field | Content |
|---|---|
| ID, date, requester | |
| Type | corrective / adaptive / perfective / preventive |
| Description and reason | |
| Priority | |
| Impact analysis | files, tests, data, docs, users, risk |
| Estimate and decision | |
| Result | version, test evidence |

## 3. Change requests handled
### CR-001 (implemented, v1.1.0): import old ledger debts
| Field | Content |
|---|---|
| Type | Perfective (and adaptive: migrates data from the old system) |
| Request | The shopkeeper has debts on paper and cannot start without them in the system |
| Impact analysis | **Data**: new table `opening_debts` (compatible: `CREATE IF NOT EXISTS`). **Code**: new `importer.py`; `services.py` (`DEBT_SQL`, `import_opening_debts`); no route change. **Tests**: new tests/test_legacy.py; existing debt tests unaffected (opening debt zero by default). **Docs**: schema, report, guide. **Risk**: wrong debts; mitigated by all-or-nothing import and error report. **Users**: none have to retrain |
| Ripple check | Every place that computes debt: `debt()`, `pay()`, `customers_with_debt()`; all use `DEBT_SQL` (R6), so one change covered all three |
| Decision | Approved |
| Result | 12 new tests in tests/test_legacy.py (3 characterization, 9 importer), all 41 tests green; deployment guide step 6 |

### CR-002 (analysed, not implemented): sale returns
| Field | Content |
|---|---|
| Type | Perfective |
| Impact analysis | **Data**: a `returns` table or negative sales (choose in design). **Code**: new `Shop.return_sale()`, adjusts stock and debt, so `DEBT_SQL` and stock logic change; one new action and form. **Tests**: partial returns, return of a credit sale after payments (debt must not go below 0 -> may create a refund), double return. **Risk**: High, because it touches the two most important rules (debt and stock) |
| Estimate | Medium |
| Preconditions (preventive work first) | Split `Shop` (C1) and move queries out of routes (C2) so the change stays local |
| Decision | Deferred to next release |

### Change log of kinds of maintenance in v1.1.0
See CHANGELOG (Added / Fixed / Changed) and docs/quality/refactoring_log.md for the items behind each kind.

## 4. Lehman's Laws and this project
Lehman's laws describe how large, long-lived "E-type" systems (used in the real world) behave. One shop system over one semester is small, so the evidence below is mostly *indications* and *predictions*, not proof. Numbers are from this repository.

| # | Law | What it says | Evidence or expectation here | Action |
|---|---|---|---|---|
| I | Continuing change | A system in use must keep being adapted or it becomes less useful | Shopkeeper needed old ledger data (CR-001) within the first release; sale returns already requested (CR-002) | Keep a CR backlog |
| II | Increasing complexity | Complexity rises unless work is done to reduce it | `Shop` grew from 9 to 13 public methods and source from 177 to 415 lines in one release | Refactoring is scheduled work (R1-R7, C1-C4), not leftover time |
| III | Self-regulation | Growth follows a statistical pattern, not a free choice | Not yet observable: one release is too few data points. Prediction: size per increment stays roughly stable because review and tests limit batch size | Record size per increment in psp_logs.md and look at the trend |
| IV | Conservation of organizational stability | Average work rate stays roughly constant | Fixed team and weekly hours (see TSP roles): more features do not buy more hours | Plan with measured velocity |
| V | Conservation of familiarity | Release content must stay small enough for everyone to understand | v1.1.0 was reviewed by reading the diff; very large releases would not be | Small increments, one change per branch |
| VI | Continuing growth | Functionality must grow to keep users satisfied | Backlog: returns, receipts, roles, SMS reminders (report s9) | Prioritize with the shopkeeper |
| VII | Declining quality | Quality appears to fall unless rigorously maintained and adapted | Counter-measures in place: 41 tests, checklists, changelog; risk R1 (large facade) is exactly where decline would start | Track defects per release |
| VIII | Feedback system | Evolution is a multi-loop feedback system | Loops: user feedback -> CR; defects -> checklist (PI-1..4); retrospective -> process | Keep the improvement log |

Implications used in planning: reserve effort for preventive maintenance in every increment (rule: about one task in five is refactoring or documentation); expect each release to cost more than the last unless complexity is reduced; do not promise features that need `Shop` changes before C1 is done.

## 5. Maintenance support in the project
| Need | Provided by |
|---|---|
| Understand code | Tests as examples, docs/design, diagrams |
| Find impact | Traceability tables, single definitions (DEBT_SQL, validation) |
| Avoid regressions | 41 automated tests; characterization tests for legacy |
| Operate safely | Backup, restore, health check, logging, smoke test |
| Decide when to stop | Evolution to servicing criteria: change cost over 2x average for three releases, or user base gone |
