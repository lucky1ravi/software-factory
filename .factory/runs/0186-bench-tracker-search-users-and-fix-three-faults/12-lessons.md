# Lessons: search users and fix three faults

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$8.66 | A small change: screens and sign-in order, no database or server change. The limit was far above the need |
| Working time of the agents | 1440 minutes | 136 minutes | Same. Test design was the longest (46 minutes) and builders next (43) |
| From the request until now | no limit | 0.1 days | |

## What came back
- Product analyst: REQ-7 named `product-plan.md` as a source, which a requirement can't come from.
- Prototype builder: the path "Find a user and deactivate her" failed at "click: Deactivate", because the list behind the open confirmation can't be reached (`04-prototype-notes.md`).
- Test designer: tests in `Req16TemporaryPasswordTest` were in neither `07-test-plan.md` nor `07-held-out.md`. It also hit a 5-hour usage limit (bad luck).
- Task planner: tasks were not sorted by what they depend on (T-001, T-003, T-002).
- Builder, after security review (T-003, 1 round): two second-factor requests at once could skip the new password, because `/recovery` read the pending sign-in again after using the code (`tasks/T-003/09-build-log.md`). The task's tests did not cover it.
- Found late and still open: the 360 px layout (REQ-5, REQ-6) was checked by nobody in the run. The browser can't start in the builder's box, and the screen tour photographs phones at 390 px only (`tasks/T-002/10-verification.yaml`).

## Proposed changes
### 1. Test a width requirement in a browser
- Where: `skills/test-designer/SKILL.md`
- Change: "When a requirement names a screen width, write a browser test in `e2e/` that opens each affected page at that width with the longest allowed values and fails if the page is wider than the screen; leave to a person only what a program can't judge."
- Because: 8 checks of REQ-5 and REQ-6 ended as "a person must look" or untested, and the release plan lists the 360 px check as not done (`10-verification.yaml`, `tasks/T-002/10-verification.yaml`, `11-release-plan.md`).

### 2. Don't re-read sign-in state after checking it
- Where: `skills/builder/SKILL.md`
- Change: "In sign-in and permission code, decide the next step from the same state the request was checked against, and don't read it from the session or database again after other work unless it is locked."
- Because: a parallel request could skip the new password; the security review found it after the build (`tasks/T-003/09-build-log.md`, `tasks/T-003/06-security-review.md`).

### 3. Mockito must run in the closed box
- Where: `.factory/standards.md`
- Change: "Java projects that use Mockito load it as a `-javaagent` in the test settings of the build, because it can't attach itself in the closed box."
- Because: in all three tasks the builder could not run some server tests as they were (`tasks/T-001/09-build-log.md`, `tasks/T-002/09-build-log.md`, `tasks/T-003/09-build-log.md`).
