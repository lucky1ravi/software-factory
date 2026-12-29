# Lessons: Bench Tracker shows today's room bookings (Room Booking's side)

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$12.04 | Small change, two build tasks, no builder session came back for a failed check. The Verifier (US$3.16, 6 sessions) was the largest share |
| Working time of the agents | 360 minutes | 146 minutes | Same. Test Designer (36 minutes) and Builder (35 minutes) took the most |
| From the request until now | no limit | 0.2 days | Includes waiting for answers and approvals |

## What came back
- Product Analyst: REQ-7 and REQ-14 named `industry.md` as a source, which a requirement can't come from.
- Prototype Builder: two Bench Tracker screens were too wide on a phone.
- Test Designer: the requirements Bench Tracker meets (REQ-10, REQ-11 and others) had neither a test nor a reason under "Not tested".
- Builder, T-001: stopped by a usage limit and then by a refused login. One-time, outside the work.
- Release Engineer: one round with the Verifier. A person asked for the two refusal checks on production before the real key, and for the throwaway key to be removed from `.env` (`comments/again-1.md`).
- Still open at the end: `.env.example` has no line for the new setting. It was only a `before_release` step (`08-tasks.yaml`), and the Release Engineer may not change the file.

## Proposed changes
### 1. Check on production what you check on staging
- Where: `skills/release-engineer/SKILL.md`
- Change: "Plan every check that access or a call is refused for production as well as staging, before the real secret is set, and remove every throwaway secret written to a file in a step that also runs when a check fails."
- Because: a person had to ask for both (`comments/again-1.md`); the plan now has them as step 11 and the last point of step 1.

### 2. A new setting gets its example line in the build
- Where: `skills/task-planner/SKILL.md`
- Change: "When a task adds a setting, put the app's example settings file (such as `.env.example`) in that task's files with the empty line to add; if no agent may change that file, ask the person at the plan's approval to add it."
- Because: the line was left as a `before_release` step that nobody in the run could do, and it is still missing (`08-tasks.yaml`, `11-release-plan.md`, T-002's verification).

### 3. Name the other app's requirements under "Not tested"
- Where: `skills/test-designer/SKILL.md`
- Change: "In a request that changes several apps, before you hand over, list every requirement and every part of one that another app meets under \"Not tested\", each with that app's name."
- Because: the test plan came back for REQ-10, REQ-11 and others with no test and no reason (`12-facts.md`).
