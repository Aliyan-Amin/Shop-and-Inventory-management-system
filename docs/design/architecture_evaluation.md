# Architecture and its evaluation

Course topic: evaluation of architectures for a medium-size system. The method is a lightweight form of ATAM (Architecture Tradeoff Analysis Method) with the weighted scoring used in the course. Scores are the team's judgement and must be confirmed in the design walkthrough (reviews/walkthrough_record.md). A real medium-size system would be evaluated by the same steps; section 6 repeats them for a growth scenario (ten branches) so the method is shown at that scale.

## 1. Business drivers
One shopkeeper, one shop, often poor connectivity, no IT staff, low budget (free hosting), data must not be lost, three student developers, fixed deadline.

## 2. Candidate architectures
| ID | Description |
|---|---|
| A | **Layered monolith**: server-rendered pages (Flask templates) -> routes -> `Shop` facade -> SQLite (chosen) |
| B | REST API (Flask) + separate single-page front end + SQLite |
| C | REST API + separate front end + PostgreSQL server, for multi-branch use |

## 3. Quality attribute utility tree (importance H/M/L from the shopkeeper's view, difficulty of meeting it)
| Attribute | Scenario | Importance | Difficulty |
|---|---|---|---|
| Data integrity | A credit sale fails half-way (power cut): stock and sales must stay consistent | H | M |
| Data integrity | Two payments arrive together: debt must never go negative | H | M |
| Security | Wrong password tried 100 times: account is slowed, attempt logged | M | L |
| Recoverability | Disk lost: restore to at most 1 day old within 30 minutes | H | M |
| Usability | New shopkeeper records a sale in under 30 seconds with no training | H | M |
| Modifiability | Add "sale returns" in under 2 person-days without touching unrelated code | M | M |
| Deployability | Release to the free host in under 15 minutes by one person | M | L |
| Performance | Home page under 1 second with 5,000 customers and 50,000 sales | L | M |
| Portability | Run on Windows laptop and on Linux host | M | L |
| Scalability | Ten branches share one database | L now | H |

## 4. Scoring (0 poor to 5 excellent; weight = importance H=3, M=2, L=1)
| Attribute (weight) | A Monolith | B API + SPA | C API + SPA + PostgreSQL |
|---|---|---|---|
| Data integrity (3) | 5 (SQLite ACID, one writer) | 5 | 5 |
| Recoverability (3) | 5 (copy one file) | 5 | 3 (dump/restore, server to run) |
| Usability (3) | 4 (plain forms) | 4 | 4 |
| Security (2) | 4 (one app, cookie session) | 3 (tokens, CORS, two surfaces) | 3 |
| Modifiability (2) | 3 (facade grows) | 4 (clear API contract) | 4 |
| Deployability (2) | 5 (one service) | 3 (two parts) | 2 (three parts) |
| Portability (2) | 5 | 4 | 3 |
| Performance (1) | 3 | 3 | 5 |
| Scalability (1) | 1 | 2 | 5 |
| **Weighted total** | **= 15+15+12+8+6+10+10+3+1 = 80** | **15+15+12+6+8+6+8+3+2 = 75** | **15+9+12+6+8+4+6+5+5 = 70** |

Arithmetic check: A 80, B 75, C 70 (maximum 5 x 19 = 95). A wins by a small margin, driven by deployability, recoverability and simplicity; it loses on scalability, which has low importance today.

## 5. ATAM-style analysis of the chosen architecture A
| Item | Finding |
|---|---|
| Sensitivity point | The write transaction scope in `Shop._transaction` determines both integrity and throughput. Changing it affects D1-type races |
| Sensitivity point | `DEBT_SQL` is the single definition of the debt rule; every screen depends on it |
| Trade-off | SQLite single writer gives simple integrity but blocks concurrent writers (handled by wait and retry, `RETRIES=3`) |
| Trade-off | Server-rendered pages are simple but cannot give a mobile app without an API |
| Risk R1 | `Shop` is becoming a large facade (13 public methods, up from 9): modifiability degrades with each feature. Mitigation: split on next change request |
| Risk R2 | Throttle state is in memory: resets on restart and is per process. Mitigation: acceptable for one shop; move to the database if multiple workers are used |
| Risk R3 | No role separation: any user can do everything. Mitigation: documented limitation |
| Non-risk | Atomic sale and stock update (single transaction, tested) |
| Non-risk | Backup and restore (verified copies, tested drill) |

### Fitness checks that keep the architecture honest
| Rule | How it is checked |
|---|---|
| Only `services.py` imports `sqlite3` among the web code | Code review checklist item; `grep -n "import sqlite3" source/` shows services.py only (plus importer through Shop) |
| Routes contain no SQL except read-only list queries | Review checklist; open item: move the two list queries into `Shop` |
| Every write is inside `_transaction` | Review checklist; all writes go through `_write`/`_transaction` |

Open finding: `app.home` still contains two read queries. They are read-only so they cannot corrupt data, but they bypass the facade; recorded as a refactoring candidate.

## 6. The same method at medium-system scale (growth scenario)
If the shop becomes ten branches (about 100 users, 500,000 sales a year), scalability rises to weight 3 and performance to 2. Totals become A = 85, B = 82, C = 85. The tie between A and C shows the decision flips: a server database (C) is justified only when multi-branch use is real. The design keeps that door open because all SQL is behind `Shop`, so replacing SQLite means changing one class.

## 7. Decision record
| Decision | Layered monolith with SQLite |
|---|---|
| Status | Accepted, review again when a second branch is requested |
| Consequences | Simple operation and recovery; later move to API + server database needs `Shop` split and an API layer |
