# Plan: run a product like a team, milestone by milestone

Written on 28 December 2026. **Steps 1 to 5 were approved the same day. Step 6 isn't.**

## What you asked for

- At the start, see how many milestones there are and what each one covers.
- Run every milestone from the app.
- When one is complete, be asked to start the next.
- Keep the product's documents up to date, so later work knows what earlier work did.
- Work like a team: members build on each other, and more than one milestone can be in hand.

A **milestone** here is what the product plan calls a module: one piece you can try on its own.
A release is a group of milestones.

## How the team works

Agents remember nothing between jobs. What the team "knows" is what is written down and given
to the next agent. So the shared documents come before any parallel work.

| Team member | In the factory |
| --- | --- |
| Product owner | New. Sums up a finished milestone and proposes changes to the plan |
| Project manager | New, and a plain program, not an AI. Knows what is ready or blocked and why |
| Analyst, designer, architect, tech lead, developers, testers, release owner | The agents there are today |

## Today

Already there: a product plan with milestones and releases, a list of milestones with a Start
button, approvals and questions in the app, and building several tasks of one milestone at once
(never tried with the real Claude).

Missing: scope you can read before starting, shared documents, being asked to go on, and
working on two milestones.

## Steps

### 1. See the scope before you start

- The product plan gives each milestone: what is in, what is out, how you know it is done, and
  what it depends on.
- The plan's approval screen and the milestone list show these, with what earlier milestones cost.
- Done when: you can read all milestones and their scope on one screen before approving.
- Claude: one planning run to try it. Bench Tracker's old plan keeps showing its requests.

### 2. Shared product documents

- Kept in the product's own project, under `docs/product/`: what exists, the data, the
  decisions, and one page for each milestone with what was built, what changed from the plan and
  which faults are open.
- The last step of a milestone updates them. Every agent of a later milestone gets them.
- The pages for Bench Tracker M1 and M2 are put together from the saved records.
- Built first: the factory puts this together from its own records and gives it to every later
  agent. The copy under `docs/product/` in the product's own project is **not built yet**.
- Done when: M3's analyst and architect are given the pages of M1 and M2.
- Claude: a little more at the end of each milestone, and more reading in later ones.

### 3. Follow progress, and be asked to go on

- The milestone list shows the stage (requirements, design, build, release), who is working, and
  why something waits.
- A finished milestone shows under "Waiting for you": what was built, open faults, and
  **Start next milestone**. You still read the request before it is sent.
- Done when: you can take a product from one milestone to the next without looking for anything.
- Claude: none. The program makes it from the records.

### 4. A product owner

- After a milestone, it compares what was built with the plan and proposes changes to later
  milestones. Nothing changes until you approve.
- Claude: one short run for each milestone.
- Built as a second job for the planner: **Review the plan first** on Today fills in the request.
  You send it, so no run starts by itself.

### 5. Work one milestone ahead

- While one milestone is built, the next may do its requirements and design, once the current
  design is approved.
- It waits before writing tests and tasks until the current one is merged. Then its design is
  checked against what was really built.
- At most two milestones at a time.
- Claude: the same work sooner, so your limit is used faster. Some design work may be redone.
- Built: **Design early** on the module list. The later module waits before its tests. When the
  earlier one is done or stopped, the architect checks the design and you approve it again.

### 6. Milestones side by side (decide later)

Only for milestones that don't depend on each other. Both may change the same database and the
same screens, so this needs rules for who merges first. Decide after step 5 has been used.

## For you to decide

| Question | My suggestion |
| --- | --- |
| Is "milestone" the same as the plan's "module"? | Yes |
| May the product documents be public, like the projects they are in? | Yes, while all data is made up. Not for client work |
| How often do you approve? A milestone now needs the scope, the design, **each task** (9 or 10 so far) and the release | Keep it for now. Look again after step 3, because this is what will slow you most |
| Which steps now? | 1 to 3. They give most of the team feel and need little Claude |
