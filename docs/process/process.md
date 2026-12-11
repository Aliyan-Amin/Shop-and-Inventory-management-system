# Software process

Course topics covered here: software development process, process infrastructure, process improvement and implementation, levels of process definition, life cycle models and their characteristics, individual and team software process.

## 1. Life cycle models compared
| Model | Characteristics | Fits this project? |
|---|---|---|
| Waterfall | Phases run once, in order; documents are the milestones; change is expensive | No: requirements will be refined while the shopkeeper tries the screens |
| V-model | Waterfall with a test level paired to each phase | Partly: we keep the pairing (see table 2) but not the one-pass flow |
| Incremental | System built and delivered in slices; each slice is tested alone | **Yes**: one module per increment |
| Iterative / Unified Process | Repeated cycles through all disciplines; risk first; phases Inception, Elaboration, Construction, Transition | **Yes**: used inside each increment (see docs/design/unified_process_design.md) |
| Spiral | Each loop adds risk analysis; suited to large risky projects | Too heavy for three people |
| Agile (Scrum/XP) | Short sprints, working software, constant feedback, tests first | Borrowed: weekly sprint, backlog, retrospective, tests with every change |
| Prototyping | Throw-away models to clarify requirements | Used once: paper sketches of the home screen |

**Choice: incremental delivery, with a weekly iterative cycle and an agile retrospective.** Reasons: the work splits into independently testable modules; the user is one shopkeeper who can give quick feedback; the team is small; and a fixed deadline needs something that works after every increment.

### Increments
| Increment | Content | Done when | Release |
|---|---|---|---|
| 1 | Login, products (add/update/delete) | tests for FR1, FR2 pass | v0.9 (baseline received) |
| 2 | Customers, cash and credit sales | FR3, FR4 pass; sale rolls back on error | v0.9 |
| 3 | Debt and payments | FR5 pass; no overpayment | v0.9 |
| 4 | Hardening: robustness fixes, review defects D1-D7 | all defects closed with tests | v1.1.0 |
| 5 | Legacy data import (CR-001), deployment tooling | importer tests pass; restore drill done | v1.1.0 |

## 2. V-model pairing of work and checks
| Work product | Checked by | Where |
|---|---|---|
| Requirements (FR1-FR5, NFRs) | Acceptance scenarios, traceability table | report section 2 |
| Architecture | Scenario-based evaluation | docs/design/architecture_evaluation.md |
| Design (classes, sequences) | Personal design review, walkthrough | reviews/ |
| Code | Personal code review, inspection, unit tests | reviews/, tests/ |
| Integrated system | Page tests, smoke test after deploy | tests/test_shop.py, deployment/smoke_test.py |

## 3. Levels of process definition
| Level | Defined by | In this project |
|---|---|---|
| Organization (the standard process) | A company or the course: required activities and work products | Course outline: design, review, SCM, release, evolution must all be done and evidenced (docs/00_course_coverage_matrix.md) |
| Project (tailored process) | The team: which model, roles, tools, rules for this project | This document, the SCM plan, the review checklists |
| Team (TSP) | Roles, launch, weekly cycle, shared goals and measures | Section 6 |
| Individual (PSP) | One person's own estimating, logging, reviewing | Section 5 and docs/process/psp_logs.md |

Higher levels constrain lower ones; lower levels add detail. A change to the project process (for example a new review rule) is recorded in the improvement log (section 4).

## 4. Process infrastructure, improvement and implementation
### Infrastructure (what the process runs on)
| Need | Tool or artefact | Rule |
|---|---|---|
| Source and history | Git repository, `main` always releasable | docs/scm/scm_and_release.md |
| Tasks and change requests | Issue tracker (GitHub Issues or a table in docs/evolution) | Every change has an ID (CR-n, D-n) |
| Build and test | `python -m unittest discover -s tests` | Run before every commit; `make_release.py` refuses to build if red |
| Templates | review checklists, CR form, release checklist, PSP logs | Copy, never edit the master |
| Measures | defect log, time log, test count, LOC | Collected in docs/process/psp_logs.md |
| Environments | development, production | deployment/guide.md |

### Improvement (how the process gets better)
Cycle used: **Plan-Do-Check-Act** at the end of every increment (a 30-minute retrospective):
1. Plan: pick one measurable problem from the data. 2. Do: change the process (a rule, checklist item or tool). 3. Check: did the measure move next increment? 4. Act: keep, adjust or drop it.

### Improvement log (implemented, with evidence)
| ID | Problem found in the data | Process change implemented | How we will check it |
|---|---|---|---|
| PI-1 | D1 (race) and D2 (not-found) escaped because no checklist item asked "is the check inside the same transaction?" or "what if the id does not exist?" | Added both questions to reviews/checklist.md (Robustness section) | Defects of these kinds found in next review: expect 0 |
| PI-2 | D1 could not be reproduced reliably by one test (timing luck: the new test also passed on the old code) | Rule: a concurrency fix needs a review argument plus a test; the argument is written in the defect log | Defect log has the argument for every concurrency item |
| PI-3 | Backup existed but nobody had restored one | Release checklist now requires a restore drill each release | Drill result recorded in release notes |
| PI-4 | Review and test effort were not recorded, so estimates were guesses | Time log and defect log from PSP introduced (psp_logs.md) | After 3 increments compare estimated and actual hours |

### Implementing a process change (so it is used, not just written)
Announce in the retrospective, put the rule where the work happens (checklist or script, not a separate document), automate where possible (make_release.py enforces tests and changelog), assign an owner, and review the measure at the next retrospective.

## 5. Individual process (PSP)
Each member follows PSP practice at the level the course requires:
| PSP level | Practices | Used here |
|---|---|---|
| PSP0 | Own process script, time log, defect log, plan summary | Required from increment 4 |
| PSP1 | Size estimate (LOC or function count) and effort estimate from history | Estimate before each task; compare after |
| PSP2 | Personal design and code reviews with checklists, built from own defect history | reviews/personal_design_review.md and personal_code_review.md |
| PSP3 | Cyclic development for larger work | Not needed at this size |

Logs are personal records and must be the member's own truthful data: use the templates in `psp_logs.md`.

## 6. Team process (TSP)
### Roles (fill the names; one person may hold two roles in a three-person team)
| Role | Responsibility | Member |
|---|---|---|
| Team leader | Meetings, blockers, merge decisions | TEAM: name |
| Planning / development manager | Backlog, increment plan, estimates vs actual | TEAM: name |
| Quality / process manager | Review schedule, defect statistics, checklists, release checklist | TEAM: name |
| Support / configuration manager | Repository, branches, tags, backups, deployment | TEAM: name |

### Weekly cycle
Mon: plan (take tasks from backlog, estimate). Tue-Thu: build, personal review, tests, pull request. Fri: peer review or inspection, merge, 15-minute retrospective, update logs. Rules: no merge without a peer review and green tests; no one edits another's branch without asking.

### Team measures reported each week
Tasks planned vs done, hours estimated vs actual, defects found (by phase), test count, open defects.
