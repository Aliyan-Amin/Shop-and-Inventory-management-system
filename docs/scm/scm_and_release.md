# Software configuration management, release, deployment, distribution and backup

## 1. SCM plan
### 1.1 Configuration items and identification
| Item class | Examples | Naming / version |
|---|---|---|
| Source | `source/*.py`, templates | Git path; whole product versioned by `VERSION` (MAJOR.MINOR.PATCH) |
| Database definition | `database/schema.sql` | Idempotent; version = product version |
| Tests | `tests/` | With source |
| Documents | `docs/`, `report/`, `reviews/`, `diagrams/` | With source |
| Deployment | `deployment/` | With source |
| Not controlled (generated or secret) | `*.db`, `*.log`, `backups/`, `.env`, `dist/` | `.gitignore` |

Version rules: PATCH = fixes only; MINOR = compatible features (schema may add tables); MAJOR = incompatible change (needs a migration note).

### 1.2 Baselines
| Baseline | Content | Tag |
|---|---|---|
| B0 | Code and documents as received | `v0.9` |
| B1 | After increment 4 (review defects fixed) | `v1.0.0` (TEAM: tag when you merge) |
| B2 | CR-001 and deployment tooling | `v1.1.0` (current VERSION) |

### 1.3 Branching and change control
```mermaid
gitGraph
  commit id: "v0.9 baseline" tag: "v0.9"
  branch fix-review-defects
  commit id: "D1 pay transaction"
  commit id: "D2 not found"
  checkout main
  merge fix-review-defects tag: "v1.0.0"
  branch feature-cr-001-import
  commit id: "importer + tests"
  commit id: "schema opening_debts"
  checkout main
  merge feature-cr-001-import tag: "v1.1.0"
```
Rules: `main` is always releasable. One branch per change request or defect (`feature/...`, `fix/...`). A pull request needs one reviewer who is not the author, a green test run and a CHANGELOG line. Releases are tags on `main`. Hotfix = branch from the release tag, merge to `main`.

Change control path: request (CR form in docs/evolution) -> impact analysis -> approval by team leader -> branch -> implement with tests -> review -> merge -> release. Emergency changes follow the same path but with the review after the merge, within one day.

### 1.4 Status accounting and audits
| Activity | How |
|---|---|
| Status accounting | `git log --oneline`, CHANGELOG, open CRs table |
| Functional audit | Traceability table: every requirement has a passing test |
| Physical audit before release | Release zip contains exactly the files in git, no `.db`, checksum recorded |
| Suggested commit message | `D2: report error when product id is missing` (ID first) |

Suggested first commands for the team:
```bash
git init && git add . && git commit -m "Baseline as received"   # do this on the ORIGINAL zip first
git tag v0.9
```
Then apply v1.1.0 on a branch so the history shows the before and after.

## 2. Release management
### 2.1 Release process
1. Freeze: only release-blocking fixes on `main`.
2. Update `VERSION` and `CHANGELOG.md` (Added / Fixed / Changed / Upgrade notes).
3. Run `python deployment/make_release.py`: it runs all tests, checks the changelog, builds `dist/ShopSystem-<version>.zip` and a SHA-256 file.
4. Tag: `git tag v<version> && git push --tags`.
5. Deploy to production (section 3), smoke test, record the result.
6. Announce to the shopkeeper: what changed, what to do, whom to call.

### 2.2 Release checklist (copy per release)
| Step | Done | Evidence |
|---|---|---|
| All tests green (`python -m unittest discover -s tests`) | [ ] | |
| Open defects reviewed; known issues listed in CHANGELOG | [ ] | |
| CHANGELOG and VERSION updated | [ ] | |
| Backup of production taken | [ ] | file name |
| Restore drill done on a copy | [ ] | date, time taken |
| Zip built, checksum stored | [ ] | sha256 |
| Deployed, smoke test passed | [ ] | URL, time |
| Rollback tested or last release zip kept | [ ] | |
| Tag pushed | [ ] | |

### 2.3 Release history
| Version | Type | Notes |
|---|---|---|
| 0.9 | baseline | as received |
| 1.1.0 | minor | defects D1-D10 fixed, CR-001, deployment tooling, no data migration needed beyond the new table |

## 3. Deployment process
| Aspect | Decision |
|---|---|
| Environments | development (laptop), production (free host) |
| Configuration | Environment variables, not code (deployment/guide.md) |
| Data location | Outside the code folder, so an upgrade cannot overwrite it |
| Database upgrade | Idempotent `schema.sql` on start; backup first; destructive changes would need a MAJOR version and a written migration |
| Steps | Backup -> upload -> reload -> smoke test (`/health`) -> one test sale |
| Rollback | Previous zip + restore, in guide.md |
| Verification | `deployment/smoke_test.py URL` returns 0 only if `/health` says ok |

## 4. Distribution
The release zip is the unit of distribution: it contains source, docs and scripts but never data or secrets. Give it with the SHA-256 value (`sha256sum -c ShopSystem-<v>.zip.sha256`) so the receiver can check it arrived unchanged. Keep the last two releases for rollback.

## 5. Backup and recovery
| Item | Value |
|---|---|
| What | The single database file (all business data) and the environment variable list (kept separately, not in git) |
| How | `backup.py`: SQLite online backup (safe while the app runs), integrity check on the copy |
| When | Daily by the host scheduler, and before every upgrade |
| Retention | Newest 14 (daily) plus the last pre-upgrade copy kept by hand |
| Where | Another disk or cloud folder; a backup on the same disk is not a backup |
| Restore | `restore.py <file>` after stopping the app; keeps the damaged file as `before-restore-*.db` |
| Targets | RPO 1 day, RTO 30 minutes |
| Proof | tests/test_deployment.py plus a manual restore drill per release recorded in the checklist |
