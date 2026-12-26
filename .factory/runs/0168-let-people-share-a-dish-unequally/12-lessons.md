# Lessons: unequal shares of a dish

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$8.04 | A small change in one folder of one page; the ceiling was far above it |
| Working time of the agents | 360 minutes | 68 minutes | The same |
| From the request until now | no limit | 1.0 days | Includes waits for a person's answer and approvals, and two usage limits |

## What came back
- **Architect (once):** the target "Bills from before" had no number and no way to test it.
- **Task Planner (three times, then a person had to say what to do):** `frontend/src/acceptance/helpers.tsx` belonged to no task; once it was in T-001, an old comment in it naming REQ-9.a from the first build was read as a check of this run. lucky1ravi settled it (`comments/again-1.md`).
- **Builder, T-001 (once):** a hidden test named for REQ-3.b also expected "Asha ×2, Ravi ×1" in the dish list, which is REQ-5 and was built in T-002. The builder found no fault and changed no code; the test was then put off to T-002 (`07-put-off.yaml`, `merged/T-002.patch`).
- **T-002 (once):** keyboard focus was lost after "Save dish" when a row changed layout (`tasks/T-002/09-build-log.md`).
- **Verifier and Release Engineer:** each stopped on a usage limit. Not a fault of the work. There was also one round between them; the facts don't say why.
- **Found late, still open:** the design asked for Playwright tests of the 360 px layout, but the Builder may not change `e2e/` and Chromium can't start in the build sandbox. The test ended up as unrun lines in `08-tasks.yaml` for a person to add before release. It is not in `app/e2e/journey.spec.ts` as I read it, and I saw no record of the phone check either, although the release plan says not to release if that test fails.

## Proposed changes
### 1. A test checks only its own requirement
- Where: `skills/test-designer/SKILL.md`
- Change: "A test asserts only what the requirement in its name asks for; what another requirement puts on the screen is asserted in a test named for that requirement, so that a task can pass its tests before later tasks are built."
- Because: a hidden REQ-3.b test read the dish list of REQ-5 and sent T-001 back though nothing was wrong (`tasks/T-001/09-build-log.md`, `07-put-off.yaml`).

### 2. Shared test helpers go to the first task that uses them
- Where: `skills/task-planner/SKILL.md`
- Change: "Give every test helper file to the first task whose tests import it, and remove from its comments any requirement number from an earlier run."
- Because: the plan came back three times over `helpers.tsx` and a person had to step in (`12-facts.md`, `comments/again-1.md`).

### 3. A browser test the design asks for is part of a task
- Where: `.factory/standards.md`
- Change: "A browser test in `e2e/` that a design asks for is written by a named task that may change `e2e/` and is run before the change is merged; it is never left as a manual step before release."
- Because: the 360 px test was left as unrun code for a person (`08-tasks.yaml`, `11-release-plan.md`) and is missing from the merged code.
