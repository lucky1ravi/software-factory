# Lessons: Split a restaurant bill among friends (run 0157)

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$12.81 | One static page. Verifier (US$3.02) and Builder (US$2.37) cost most |
| Working time of the agents | 360 minutes | 99 minutes | Five small tasks; no Builder session came back |
| From the request until now | no limit | 0.2 days | Gates and questions were answered the same day |

## What came back
- Prototype Builder: step 18 of the path "Split a new bill" (see ₹402.50) didn't work. The files here don't show the cause.
- Architect: 05-cost-estimate.md had a sum wrong by a factor of ten (4 × 0.004 given as 0.002).
- Architect: a target had no number and no way to test it.
- Test Designer: 07-test-plan.md named a held-out test file that the Builder could read.
- Task Planner: several tasks listed test files that test a check the task didn't have.
- Verifier, T-005: stopped by a usage limit. One-time, no proposal.
- One round between Release Engineer and Verifier (12-facts.md). The files here don't say what it was about.
- A person had to decide: the design said delivery runs on a push to `main` with no GitHub environment, but the app already released by hand through `staging` and `production` with UAT (00-answers.md, 09:40). The design's Parts table says hosting and delivery "Doesn't exist". The person kept the existing release, and the design was not updated (11-release-plan.md, "Afterwards").
- Found late: the strict browser policy was in no task. web.tf was changed only at the end (merged/gate-4.patch), and the `preview` line is still missing from `frontend/vite.config.ts`.
- Found late: T-001's "done when" asked for the e2e accessibility check, which could not be run (packages not installed). No build log or verification here shows it was run later.

## Proposed changes
### 1. Read the existing delivery before designing it
- Where: `skills/architect/SKILL.md`
- Change: "Before you design hosting or delivery, also for a new app, read the app's `infra/` and `.github/workflows/`, describe what is already there under 'Today', and keep it unless a requirement forces a change, which you then name."
- Because: The design planned a new way of delivery although a release through environments with UAT already existed, and a person had to choose between them (00-answers.md, second answer; 05-architecture.md, "Parts").

### 2. File changes belong in tasks
- Where: `skills/task-planner/SKILL.md`
- Change: "A change to a file in the repository goes into a task with its files and a 'done when'; put it under `before_release` only if no Builder is allowed to change that file, and say so there."
- Because: The policy lines for `infra/web.tf` and `frontend/vite.config.ts` were only under `before_release` (08-tasks.yaml); the second is still missing after gate 4, so the browser tests don't run under the live policy.

### 3. The browser check must be able to run
- Where: `.factory/standards.md`
- Change: "The machine that tests an app also installs the packages in `e2e/` and runs Playwright for every task that changes a screen; if it can't, the test results say that it did not run."
- Because: "The e2e accessibility check still passes" was a "done when" of T-001 (08-tasks.yaml), but it was not run (tasks/T-001/09-build-log.md), and the release went on without a record of it.
