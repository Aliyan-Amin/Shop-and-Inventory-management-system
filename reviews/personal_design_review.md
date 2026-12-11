# Personal design review (PSP2)
Reviewer: TEAM: name   Date: TEAM   Design reviewed: docs/design/*, diagrams/diagrams.md   Time spent (min): TEAM

Method: read the design once for completeness, once against the use cases, once against the checklist (reviews/checklist.md, Design and Robustness sections). Record every defect before fixing it.

| # | Check | Result | Defect ID |
|---|---|---|---|
| 1 | Each use case has a design method and a test | pass: traceability table in unified_process_design.md | |
| 2 | Layers respected | one exception: `app.home` read queries | C2 (refactoring candidate) |
| 3 | Derived data not duplicated | pass: debt computed | |
| 4 | Failure modes considered | fail in v0.9: no concurrency rule for payments; no recovery plan | D1, D6 |
| 5 | Configuration and secrets | fail in v0.9: random key per start, default password | D3, D8 |
| 6 | Abuse cases | fail in v0.9: no password-guess limit | D9 |

Pre-review notes: the findings above were produced by a reading of the v0.9 design and code and are fixed in v1.1.0. The reviewer must repeat the review personally and sign here that each finding is confirmed or rejected: TEAM: signature.

Summary: defects found TEAM (pre-seeded: 6), design review time vs design time ratio TEAM.
