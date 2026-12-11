# Legacy code, working with legacy systems, code salvaging

> Note on the legacy sample: `legacy/ledger_loader_old.py` is a small sample legacy script written for this exercise to stand for the shopkeeper's old ledger-reading script. If your team has a real inherited script, replace it and redo the steps below with your own findings. The *code as received* (v0.9) is also treated as inherited code.

## 1. Concepts
| Term | Meaning here |
|---|---|
| Legacy code | Code that works and is valuable but has no tests, unclear intent, or a style nobody wants to touch ("code without tests", Feathers) |
| Legacy system | The old way of working that the new system must live with: the paper ledger and its exported CSV |
| Why it matters | The shopkeeper's real debts are in the old ledger; losing or corrupting them is worse than any new bug |
| Rewrite vs salvage vs wrap | See decision table |

### Decision table: what to do with the legacy loader
| Option | Cost | Risk | Verdict |
|---|---|---|---|
| Keep using as is | none | Silent wrong data (see quirks) | Rejected |
| Rewrite from scratch, no study | Medium | Lose behaviour users rely on | Rejected |
| **Salvage**: study, pin behaviour with tests, reuse what is sound, replace what is not | Low-medium | Low | **Chosen** |
| Wrap: call the old script from the new app | Low | Inherits all quirks | Rejected |

## 2. Process followed (the legacy change algorithm)
1. **Identify the change point**: the shop needs opening debts in the database, not a printed list. Change point: a new loader that writes to `Shop`.
2. **Find test points**: `load(path)` returns a list, so it can be tested without a database.
3. **Break dependencies**: none needed (it uses a module global `data`, which tests reset by calling `load`).
4. **Write characterization tests** (tests/test_legacy.py, class OldScriptCharacterization) that record what the code *does*, not what it should do.
5. **Make the change and refactor** under that safety net: build `importer.py`.
6. **Retire**: keep the old script and its tests until the importer has run on the real ledger once, then delete both in one commit.

## 3. What characterization found (behaviour of the old script on legacy/sample_ledger.csv)
| Input line | Old result | Problem | Salvaged importer |
|---|---|---|---|
| `Ali Khan,0300-1111111,1500` | ('ALI KHAN', ..., 1500) | name upper-cased (information lost) | `Ali Khan` kept |
| ` Sara ,0301-2222222, 700` | name keeps spaces | untrimmed, duplicates possible | trimmed |
| `Bilal,0302-3333333,1,200` | balance **1** | the 200 is silently lost (wrong data) | line rejected: 4 columns; a quoted "1,200" is read as 1200 |
| `Noor,,400` | blank phone accepted | phone is the customer key | rejected |
| `Zain,...,-250` | negative accepted | meaningless debt | rejected |
| `Hina,...,abc` | silently skipped by bare `except:` | data disappears with no message | reported with line number |
| file handle | never closed | resource leak (shows as ResourceWarning) | `Path.read_text` |
| total | 3251 includes wrong rows | wrong total | not applicable |

## 4. Code salvaging
What was reusable and what was not:
| Asset | Reuse? | Reason |
|---|---|---|
| File layout and header (name, phone, balance) | Reused | the ledger export already has it |
| Idea: read line by line, convert last column to integer | Reused | sound |
| Parsing with `split(",")` | Replaced by `csv` module | cannot handle quotes |
| Bare `except: pass` | Discarded | hides data loss |
| Global state `data` | Discarded | untestable |
| Output format | Replaced | needs to write to the database in one transaction |

Result: reused knowledge and test data, not code lines. That is normal in salvaging: the format knowledge and the sample file were worth more than the code.

## 5. Working with the other legacy: baseline v0.9
The system as received (4 tests, 177 lines) was handled the same way: run the existing tests first (green), read the code with a checklist (defects D1-D10, psp_logs.md), add a test for each defect that can be tested, then change code. Defects found by tests failing on old code: see the mutation check in the testing section of the report (new tests fail on the old services.py except the timing-dependent race test).

## 6. Rules for future legacy work
No edit without a test that pins current behaviour; no cleanup mixed with a behaviour change; keep the old and new side by side until the new one has run on real data; log every quirk found.
