# Lessons: Bench Tracker M1, sign-in, users and change log

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$31.08 | Well inside the limit. Builder (US$9.56) and Verifier (US$8.32) were the largest parts |
| Working time of the agents | 1440 minutes | 311 minutes | Well inside the limit. Builder took 142 minutes, Test Designer 56 |
| From the request until now | no limit | 1.3 days | The facts don't split working from waiting time |

## What came back
- **Product Analyst:** REQ-23 said "several" without a number. Once also stopped by a usage limit.
- **Spec Critic:** quoted words that were not in the PRD. Once stopped by a usage limit.
- **Security Reviewer:** the team calls were missing from its "Ways in" table.
- **Test Designer:** its tables named tests that had not run.
- **Task Planner:** some checks were given to a task whose test file did not cover them.
- **Builder (T-005, T-006, T-007):** a hidden test for REQ-17.a kept failing. `07-put-off.yaml` moves those tests to T-007 and T-008, and `tasks/T-006/09-build-log.md` says the call they likely need is built in T-008. So the likely cause is a test given to a task too early.
- **Builder (T-006):** a query was put together from text.
- **Builder (T-008):** its question twice offered choices it could not carry out.
- **Verifier:** a usage limit (T-003) and a package download refused with HTTP 429 (T-004). One-time.
- **Release Engineer and Verifier:** one round.
- **A person had to step in** because files the Builder may not change, or existing tests, still expected the old behaviour: CI's first-admin setting (15:03), lines 60 to 77 of `e2e/journey.spec.ts` (15:10), `TeamTest` expecting 400 (19:13), `App.test.tsx` (20:48).
- **Found late (in this handover):** the code asks for the new password before the authenticator code (`SignInController.password` and `newPassword`). REQ-2 and the design's sign-in flow say code first. No test in `merged/` covers a temporary password together with a set-up authenticator. It is not fixed.
- **Found late (at release):** sessions are kept in memory while `infra/` gives production 2 copies, so `11-release-plan.md` had to drop to 1 copy and lose the database standby.

## Proposed changes
### 1. Test every stated order of steps
- Where: `skills/test-designer/SKILL.md`
- Change: "When a requirement or the design states an order of steps, write a test for the case in which all the steps apply at once, and check that each is refused until the one before it is done."
- Because: REQ-2 states the sign-in order, the code does another, and no test noticed (`02-prd.md`, `merged/T-003.patch`, `SignInController.java`).

### 2. Find what still expects the old behaviour before building starts
- Where: `skills/task-planner/SKILL.md`
- Change: "Before the first task, search the app's existing tests, browser tests and CI settings for every screen, call, status code and setting that the design changes or removes, list each file that will need a change, and put those the Builder may not or should not change to a person in one question."
- Because: a person was asked or had to act four separate times, and the browser checks for two screens were removed and not replaced (`00-answers.md`, `comments/again-1.md`, `11-release-plan.md`).

### 3. Check the design against the number of copies in production
- Where: `skills/architect/SKILL.md`
- Change: "Compare the number of copies that the app's infrastructure files run in production with where the app keeps sessions and other state; if it cannot run that many, say so in the design and ask."
- Because: it surfaced in the release plan, where production lost its second copy and database standby (`11-release-plan.md`, step 11).
