# Review checklist (design, code, inspection, walkthrough)
Use with the record forms in this folder. Add a question whenever a defect escapes (process improvement PI-1).

## Design
- [ ] Every use case maps to a method and a test (traceability table in docs/design)
- [ ] Layers respected: templates -> routes -> `Shop` -> database; no SQL in routes (except read-only lists)
- [ ] Derived data is computed, not stored twice
- [ ] Error contract stated for each method (what it raises)
- [ ] Failure behaviour considered: power cut, two users, bad input, missing record

## Code
- [ ] Inputs checked before use (type, range, length, required)
- [ ] Errors handled and logged; no bare `except`, no silent `pass`
- [ ] Names are clear; functions do one thing; no duplicated logic
- [ ] Tests pass and a test exists for the change
- [ ] No secrets or passwords in code or logs

## Robustness (added by PI-1)
- [ ] Is every check-then-write inside **one** transaction?
- [ ] What happens when the id or record does not exist? (update, delete, pay)
- [ ] Are resources (files, connections) closed on every path?
- [ ] Are user-visible messages free of technical detail?

## Security
- [ ] State-changing routes need login and CSRF token
- [ ] Tokens and passwords compared in constant time or hashed
- [ ] Session renewed at login; cookies HttpOnly and SameSite

## Configuration and release
- [ ] CHANGELOG and VERSION updated; no database or log files committed
- [ ] Schema change is idempotent and a backup was taken first
