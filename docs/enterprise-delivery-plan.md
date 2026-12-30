# Plan: every app delivered at enterprise level

Written on 29 December 2026. **Step 1 is built. Steps 2 to 5 are not.** What was checked, and
what was not, is in `backlog.md`.

The aim is the best factory we can make. Cost is not weighed for now: it is optimised later,
when the factory is mature.

## What you asked for

- Even a simple app, such as a to-do list, is thought through and documented like a serious
  product.
- The factory asks who will use it, and doesn't assume.
- It tests speed under load, clicks through the product in a real browser, and the product is
  signed off.
- The documents are Word files: solution design, architecture, database design, and data
  protection and security.

## Where the factory was before step 1

| | Today | Missing |
| --- | --- | --- |
| Questions | At most 10, about how the feature behaves. "How many people will use it?" is an optional box for a new product | Nothing about number of users, busiest hour, speed, uptime, growth or law |
| Documents | Brief, requirements, design, data model, threat model, test plan, release plan, handover, as text files | One readable set in Word, targets, journey pictures, a list of risks, document control |
| Speed | Full products: 25 users for 15 seconds on three addresses. One-page apps: none | A test sized from the answers, and a report |
| Browser | Playwright goes through full products. A one-page app starts with one test: the first page opens and everyone can use it | A journey in a real browser for every requirement |
| Sign-off | A UAT sign-off before production | Nothing that shows, in one place, what was tested and passed. No app has been released, so UAT was never used |

## The rule for small apps

Every app gets the same four documents with the same headings. The length follows the app: a
section that doesn't apply says so in one line, with the reason ("No database: tasks stay in
the browser"). So nothing is skipped without a word, and a to-do list isn't padded to the size
of a platform.

## Steps

Each step can be approved by itself. They are in the order to build them.

### 1. Ask before assuming

- The analyst must settle these for every new product: who uses it and how many, the busiest
  hour, growth, how fast, how much downtime is all right, what data about people, how long it
  is kept, which laws, which devices and browsers.
- What the request already says is not asked again.
- There is no limit on the number of questions, as you decided on 29 December: the analyst
  asks everything that helps to settle a decision. It may ask again when an answer opens a
  new point.
- The requirements get two new parts: **Targets** (a number and how it is measured) and
  **Assumptions** (everything nobody said). Gate 1 shows both, one thing at a time: first the
  few points that need your judgement, then the numbers, and last the small rules by theme.
- Done when: a to-do request brings these questions, and every target and assumption is on the
  Gate 1 screen.
- Check: the analyst's test cases, and one new case where the request says nothing about users.

### 2. Every requirement clicked through in a browser

- The test designer writes a browser journey for each requirement with a screen, at phone and
  computer size.
- The one-page starter gets the walks and pictures that full products have.
- A requirement with no journey, or a failing one, stops the change.
- Done when: the to-do app's own features are clicked through on every change.

### 3. Speed and load, sized from the answers

- The targets from step 1 set the number of users, the length and the limit, instead of the
  fixed 25 users and 15 seconds.
- A one-page app has no server, so it is timed on a slowed-down phone: opening, and each
  action with the largest amount of data.
- A report says what was measured against each target.
- A product with a test environment on AWS is also load tested there, at the full size from
  the answers. The test on GitHub's machines finds slow code, but only this shows how the live
  setup behaves. It needs the AWS account to be set up.
- Done when: an app that misses a target can't pass.

### 4. A sign-off report

- One page for each release: every requirement, its tests and results, the speed report, the
  security findings, what is still open, and who signed off.
- A program builds it from the run's records, not an AI, so it can't say more than happened.
- Production is refused without it and a person's UAT answer.
- Done when: the to-do app has been released to staging, tried by you and signed off.

### 5. The four documents in Word

- Built from what the agents already write, so the facts are written once. Each has document
  control (version, revision history, status, who prepared, reviewed and approved) and names
  the related documents.

| Document | What it holds |
| --- | --- |
| Solution design | Scope and what is left out, how each milestone is accepted, what is needed from whom and by when, the main questions answered in brief, apps and who uses them, integrations and what happens when one is down, scale, how the product is built and run, risks and decisions |
| Architecture | What drives the design, measurable targets and how each is measured, principles, the parts and how they talk, each service, main flows step by step, identity, security, deployment, resilience and recovery, monitoring, decisions and risks |
| Database design | Principles, every store and table with its columns, keys, indexes and personal data, the layout options compared, size and load, retention and erasure, backup and recovery, data risks |
| Data protection and security | What is at stake, who is responsible for which data, attackers and misuse cases, how data is kept apart, encryption and keys, who can see what, the laws that apply, what happens after a breach, what risk remains |

- Journeys, architecture and data relations are drawn as pictures.
- The architect and security reviewer get the headings they don't cover today.
- You download them from the product's page. Gate 2 shows them.
- Needs: a new package to write Word files, which you approve, as with any package.
- Done when: the to-do app has the four files and you say they are good enough.

## Limits on a run

A medium run used to stop at US$40 and 6 hours. Detailed work would hit that and stop half
way, so step 1 raised the limits: US$50 and 10 hours for a small run, US$400 and 60 hours
for a medium one, US$2,500 and 240 hours for a large one, and US$5,000 for all runs of a
day. Better prototypes raised the first two again, to US$150 and 24 hours, and US$600 and
90 hours. The guards against an agent going round in circles stay: 3 tries, and the same failure
twice stops the run.

## Proof that it worked

Run the to-do app from the start once steps 1 to 5 are built, and put its four documents and
its sign-off report next to a design set you consider good. You decide what is still short.

## Not in this plan

- A penetration test by people (`penetration-test.md`): someone has to be booked for it.
- Changes to apps already built. They get the new checks with their next change.
