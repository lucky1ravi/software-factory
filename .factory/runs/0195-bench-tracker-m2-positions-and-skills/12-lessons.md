# Lessons: Bench Tracker M2, positions and skills

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$26.13 | The limit is a ceiling far above the work. The Builder (US$8.86) and Verifier (US$6.45) were the largest parts |
| Working time of the agents | 1440 minutes | 399 minutes | Same. The Builder took 265 of the minutes |
| From the request until now | no limit | 0.3 days | |

## What came back
- Product Analyst: REQ-1 said "quick" and REQ-9 "several" without a number, and REQ-11 named `product-plan.md` as a source. Cause: vague words and a source that isn't allowed.
- Task Planner: T-003 held test files for checks that the task did not cover (REQ-10). Cause: tests were given to the task by file, not by the check they prove.
- Builder, T-004 and T-005: a hidden REQ-14.c test failed both times. It asks for a Cancel **button** and ends on the Positions list (`m2-req14-leaving.test.tsx`, `merged/T-004.patch`); the screen had a link, and at T-004 there was no list yet. The Builder could not see the test and had to guess. It was later put off to T-005 (`07-put-off.yaml`).
- Builder, T-006: the security scan refused a database query put together from text.
- Builder, T-005: a unit test from an earlier task expected `GET /api/positions` to be refused, so a person had to allow changing it (`00-answers.md`).
- Release Engineer: a person had the plan changed: "Servers" said "No change" although the app copies go from 2 to 1, and the way back had not been tried with new data (`comments/again-1.md`).
- Seen in several build logs (T-004, T-006, T-008, T-009, T-010): Mockito could not attach in the closed box, and an empty `package.json` above `app/` stopped the screen tests. Each Builder worked round it again; in T-009, 16 server tests stayed unchecked. No proposal below, as only three are allowed, but the box set-up is worth fixing.

## Proposed changes
### 1. Say every change a person must make to the servers
- Where: `skills/release-engineer/SKILL.md`
- Change: "Under Servers, state every setting that a person must change for this release, such as the number of app copies, also when no file in `infra/` changes, say what it means if the app then stops, and try the way back again with data that the new version has made."
- Because: the plan said "No change" while production had to go from 2 copies to 1, and a person had to send it back (`comments/again-1.md`).

### 2. Refusal tests must not block later tasks
- Where: `skills/builder/SKILL.md`
- Change: "A test that checks that unnamed addresses are refused uses an address that neither the design nor any task plans to add."
- Because: a test written early used `GET /api/positions`, which a later task had to open, and the run waited for a person's answer (`00-answers.md`, `tasks/T-005/09-build-log.md`).

### 3. Screen tests find controls by name, not by kind
- Where: `skills/test-designer/SKILL.md`
- Change: "A screen test finds a control that moves to another screen, such as Cancel or Back, by its name whether it is a button or a link, unless a requirement says which."
- Because: the hidden REQ-14.c test looked for a Cancel button where the screen had a link, and came back twice (`tasks/T-004/09-build-log.md`, `tasks/T-005/09-build-log.md`).
