# Lessons: ask why a customer cancels

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$13.00 | Well under the limit. Verifier (US$4.61) and Builder (US$2.33) cost most |
| Working time of the agents | 360 minutes | 132 minutes | Well under the limit. The Builder took 53 minutes |
| From the request until now | no limit | 0.2 days | Includes waiting for a person at the gates and questions |

## What came back
- Product Analyst: REQ-11 to REQ-13 named `industry.md` as their source, which a requirement can't come from. They were removed and became suggested rules.
- Task Planner: `CancellationBase.java` belonged to no task, T-002 had a test file that didn't test the listed check, and the Builder could not change `tests/ui_test.js`.
- Release Engineer (from a person): the rehearsal on a copy of the data and the way back had no exact commands (`comments/again-1.md`).
- Security Reviewer, T-002: stopped by a session limit. One-time, no change proposed.
- Still open at release: the `tests/ui_test.js` line under `first` in `08-tasks.yaml` was never made. The person was asked only about the other two lines (`00-answers.md`). The Verifier noted it in T-002 and T-004, but passed with no issues.
- Still open at release: the browser and API tests, the pages in a browser, and the new tables on PostgreSQL were never tried. "75 of 75 passed" covers Java tests only.

## Proposed changes
### 1. A missing "first" change is an issue
- Where: `skills/verifier/SKILL.md`
- Change: "If a change listed under `first` in `08-tasks.yaml` is not in `app/`, report it as an issue, even when it lies outside the task you are checking."
- Because: the old `ui_test.js` line was noted in `tasks/T-002/10-verification.yaml` and `10-verification.yaml` of T-004, but with `issues: []` it went on to release and is still not fixed.

### 2. Run the app's own end-to-end tests before release
- Where: `.factory/standards.md`
- Change: "Before release, the control program starts the app on a throwaway copy with PostgreSQL and runs all of the app's end-to-end tests, including API and browser tests; a test that can't run is named in the release plan."
- Because: only Java tests ran (`tasks/T-004/09-test-results.md`), so a browser check that should fail, untried pages and untried PostgreSQL tables were all left to a person (`11-release-plan.md`, "Before").

### 3. Background files are never a requirement's source
- Where: `skills/product-analyst/SKILL.md`
- Change: "Never name `industry.md` as the source of a requirement; write its duty as a suggested rule under a requirement that comes from the request or an answer."
- Because: REQ-11 to REQ-13 came back for this (`12-facts.md`, `02-prd.md` under "Changes").
