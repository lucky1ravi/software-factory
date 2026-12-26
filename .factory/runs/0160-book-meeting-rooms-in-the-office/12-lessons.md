# Lessons: Book meeting rooms in the office

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$250.00 | US$29.51 | Well under the limit. Builder (US$9.20) and verifier (US$8.99) were the largest parts |
| Working time of the agents | 1440 minutes | 307 minutes | Well under. Builder took 181 minutes |
| From the request until now | no limit | 1.4 days | The facts give no breakdown. Usage limits stopped agents four times and people were asked several times |

## What came back
- Architect: `05-architecture.md` named Flyway and btree_gist as new without a decision record.
- Task planner: the tests listed for T-003 did not cover the checks they claimed (REQ-1.b, REQ-1.c and more).
- Builder, T-001: the tests didn't run on the second machine. The facts don't say why.
- Verifier, T-002 (twice): the app couldn't be set up because the test run asked for `TotpTest`, which did not exist. T-002 removed the two-step code feature.
- Builder, T-003: a password was written into `e2e/tour-data.mjs`. The merged code makes a random one.
- People had to correct: the design said nothing existed, but `app/` was a starter with its own sign-in (`00-answers.md`, 10:46). A person also had to edit two `e2e` files that the builder could not (12:28).
- Found late: the browser journey is still skipped, and `.env.example`, `compose.yaml` and `infra/README.md` still describe the starter (`11-release-plan.md`).
- Usage limits (task planner, verifier, builder, security reviewer): not a matter of our rules.

## Proposed changes
### 1. Design from the starter that is there
- Where: `skills/architect/SKILL.md`
- Change: "Before you design, also for a new app, read `app/` and list what it already does, and say for each feature whether it stays, changes or goes; if the request doesn't settle it, ask."
- Because: the design said nothing existed, and a person had to decide about sign-in features after the design was written (`00-answers.md`).

### 2. Removing a feature includes its settings and texts
- Where: `skills/task-planner/SKILL.md`
- Change: "A task that removes a feature or setting also lists every file that names it, including test commands, `.env.example`, `compose.yaml` and `infra/`, and either changes it or says who will."
- Because: T-002 stopped twice on a test name that no longer existed (`12-facts.md`), and three files still ask for or describe removed settings (`11-release-plan.md`).

### 3. A skipped browser test gets a replacement task
- Where: `skills/task-planner/SKILL.md`
- Change: "When a task skips or removes a browser test, plan a task in the same run that writes its replacement for the new screens."
- Because: the release has no browser journey or accessibility check through Room Booking (`11-release-plan.md`, "Before").
