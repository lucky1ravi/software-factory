# Lessons: Bench Tracker shows today's room bookings

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | US$40.00 | US$20.27 | Well inside the limit |
| Working time of the agents | 360 minutes | 307 minutes | Inside, but the Test Designer alone took 130 minutes and came back 3 times |
| From the request until now | no limit | 0.4 days | |

## What came back
- Product Analyst: REQ-7 and REQ-14 named `industry.md` as their source, which isn't allowed.
- Prototype Builder: screens too wide on a phone.
- Test Designer, twice: checks had neither a test nor a reason under "Not tested". The list doesn't say which app each belongs to.
- Test Designer: an unhandled "window is not defined" gave different results on the same code. The app stayed running after each test (`launch.ts` in `merged/`).
- Task Planner: four shared test files belonged to no task.
- Builder, T-001: usage limit, then an expired login. One-time, no proposal.
- One round between Builder and Verifier (cards switched at 768 px, not the prototype's 700 px) and one between Release Engineer and Verifier.
- Found late: `code-map.md` listed no calls under `/api/apps/`, so a person had to say they exist and how the key is sent. It said only one copy works, and a person had to settle that too.
- Found late: `code-map.md` said the "You can't open this page" text mentions only admin pages. `NotAllowed.tsx` doesn't. It was carried into `12-facts.md` as a known fault. Two worries about deactivated users were also carried there although `ActiveAccountFilter` already covers them; T-001 had established this.
- Found late: `.env.example` in Room Booking lacks the new key's line; `12-facts.md` shows the Release Engineer may not change that file.

## Proposed changes
### 1. Describe calls between apps and screen messages from the code
- Where: `skills/handover-learning/SKILL.md`
- Change: "In the description of the app, list its calls between apps and the number of copies it runs with, and quote a screen message only after reading it in the code."
- Because: `code-map.md` left out `/api/apps/` and misdescribed the refusal text, which caused questions to a person (`00-answers.md`) and a fault that doesn't exist (`12-facts.md`).

### 2. A new setting brings its example line
- Where: `skills/task-planner/SKILL.md`
- Change: "When a change adds a setting, give one task the app's `.env.example` and put that file in its list of files."
- Because: the key's line is missing from Room Booking's `.env.example`, and nobody later in the run could add it (`12-facts.md`).

### 3. Retire a known fault once the code shows it is covered
- Where: `skills/verifier/SKILL.md`
- Change: "When the code shows that a gap named by the design or a security review is already covered, say so in your noticed list, naming the file."
- Because: the worry about deactivated users on the other copy stayed in `12-facts.md`, although `08-tasks.yaml` and `ActiveAccountFilter.java` show it is covered.
