# Course coverage matrix
Every required topic, where it is evidenced in the project, and what the team must still add. "In repo" means built and checked here; "TEAM" means it needs the members' own truthful data (names, times, meeting records) and cannot be written for you.

| Course area | Topic | Evidence in project | Status |
|---|---|---|---|
| **Process** | Software development process | docs/process/process.md s1-2 | In repo |
| | Process infrastructure | process.md s4 (tools, repo, tests, templates) | In repo |
| | Process improvement and implementation | process.md s4 improvement log PI-1..PI-4 | In repo; TEAM add retrospective notes |
| | Levels of process definition | process.md s3 | In repo |
| | Life cycle models and characteristics | process.md s1 comparison and choice | In repo |
| | Individual and team software process | process.md s5-6, process/psp_logs.md | Templates and seeded defects in repo; TEAM fill own logs, roles |
| **Design and architecture** | Role of design in OO process with UP | design/unified_process_design.md s1 | In repo |
| | OO design models refined for implementation | same, s2; diagrams/diagrams.md | In repo |
| | Evaluation of architectures for a medium-size system | design/architecture_evaluation.md (scoring, ATAM-style, growth scenario) | In repo; TEAM confirm in walkthrough |
| | Implementing the design in an OO language | same doc s3; source/ | In repo |
| **Code quality** | Refactoring on small projects | quality/refactoring_log.md (R1-R7, measures, candidates) | In repo |
| | Legacy code, working with legacy systems | quality/legacy_and_salvage.md; legacy/; tests/test_legacy.py | In repo (sample legacy script, replace with your own if any) |
| | Code salvaging | legacy_and_salvage.md s4; source/importer.py | In repo |
| **Robustness** | Error and exception handling | robustness/robustness.md s1-2; source/validation.py, app.py | In repo |
| | Robust methods, input checking | robustness.md s3 table with tests | In repo |
| | Fault tolerance | robustness.md s4; `_transaction`, backup, restore, health | In repo |
| **Reviews** | Personal design and code reviews | reviews/personal_design_review.md, personal_code_review.md, checklist.md | Seeded with real findings; TEAM redo and sign |
| | Peer reviews (inspections, walkthroughs) | reviews/inspection_record.md, walkthrough_record.md | Forms in repo; TEAM hold the meetings and record |
| **Configuration and release** | SCM and its processes | scm/scm_and_release.md s1 (items, baselines, branching, change control, audits) | In repo; TEAM do the git history |
| | Release management | same s2; CHANGELOG.md, VERSION, make_release.py | In repo |
| | Deployment processes | same s3; deployment/guide.md, wsgi.py, smoke_test.py | In repo; TEAM deploy and record URL |
| | Distribution and backup | same s4-5; backup.py, restore.py, tests/test_deployment.py | In repo |
| **Evolution** | Evolution processes and activities | evolution/evolution_and_maintenance.md s2-3 | In repo |
| | Basic concepts of evolution and maintenance | same s1, s5 | In repo |
| | Lehman's Laws | same s4 (all eight, with project evidence and limits) | In repo |

## How the project was checked
`python -m unittest discover -s tests` runs 41 tests (service rules, security, pages, legacy characterization, salvaged importer, backup/restore).
