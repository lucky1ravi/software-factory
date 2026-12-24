# Lessons: Loan Calculator (run 0092)

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$15.20 | Within the limit. The Builder was the largest part (US$5.17, 26 sessions, 6 came back) |
| Working time of the agents | 360 minutes | 140 minutes | Within the limit. The Builder took 66 of them |
| From the request until now | no limit | 0.3 days | `12-facts.md` shows many answers, approvals and retries by the person; it does not say how long each waited |

## What came back
- Builder, T-004, six times: a hidden REQ-5.b test failed. It also covered the car and personal loan, which T-005 builds (`07-put-off.yaml`, `acceptance/heldout/req-5-everywhere.test.ts`). The person was asked three times which calculator the test used (`00-answers.md`, 15:24 to 15:33), could not know, and asked for two more tries. One comment asked the Builder to go on without testing (`comments/again-2.md`).
- Builder and Verifier, T-001: the blue tab icon. It lay outside what the Builder might change at first. The person was asked about it five times (14:29 to 14:46) and had answered "keep it blue and accept the finding" before. A later order allowed the file and the icon was changed, against that last answer (`tasks/T-001/09-build-log.md`).
- Product Analyst: REQ-1 quoted its own suggestion as the source although the person had answered in their own words.
- Architect: the target "Files that open" had no number.
- Test Designer: tests were named in the table of the test plan that did not run.
- Task Planner: T-007 had a test file for REQ-12.a without that check.
- Prototype: the person sent gate 1 back because of the blue theme (`comments/gate-1-1.md`).
- One round between Release Engineer and Verifier; `12-facts.md` gives no reason.
- Found late and still open: no screen was seen in a real browser and no file opened in a real viewer (`11-release-plan.md`). The focus ring on the current tab can't be seen (`tasks/T-004/10-verification.yaml`); the approved prototype has the same style.
- Also seen: the Builder's copy held the hidden tests, and a plain test run ran them (`tasks/T-004/09-build-log.md`, `tasks/T-006/09-build-log.md`). The Builders wrote that they did not open them.

## Proposed changes
### 1. A hidden test waits for everything it touches
- Where: `skills/task-planner/SKILL.md`
- Change: "Give each hidden test to the first task after which everything it opens or uses exists, and not to the first task that names its check."
- Because: the REQ-5.b test for the car and personal loan was judged at T-004, which came back six times until it was moved to T-005 (`12-facts.md`, `07-put-off.yaml`, `00-answers.md`).

### 2. An accepted finding stays accepted
- Where: `skills/verifier/SKILL.md`
- Change: "When a person has answered that a finding is accepted, list it as accepted with their words, and do not fail the task for it or ask about it again."
- Because: the person chose "Keep it blue for T-001 and accept the finding" at 14:46 after several questions, and the order then came back for the icon (`00-answers.md`, `tasks/T-001/09-build-log.md`).

### 3. Screens are seen in a browser before release
- Where: `.factory/standards.md`
- Change: "Every web app is built and checked where a browser is installed, and before release a Playwright test in `e2e/` opens each screen at 360 and 1366 pixels and fails on sideways scrolling."
- Because: REQ-13.a, REQ-13.b and the browser journey were never run; the test designer could not change `e2e/` and no Builder had a browser (`07-test-plan.md`, `tasks/T-007/09-build-log.md`, `11-release-plan.md`).
