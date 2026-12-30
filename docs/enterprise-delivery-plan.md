# Plan: a factory that delivers enterprise products

First written on 29 December 2026, rewritten on 30 December after the first real reviews. It goes
gate by gate, and inside each gate agent by agent.

**State:** approved on 30 December 2026. A1 is built. A2 is built and being tested (pull request
256). C1 comes next, and its own plan is approved. D1 has a detailed plan and waits for your word. Every step still gets a short
plan of its own and your yes before it starts. What was checked, and what was not, is in
`backlog.md`.

Cost is not weighed for now. It is optimised later, when the factory is mature.

## In one minute

- **The goal:** ten points that a product has to prove before it may be called finished.
- **The backbone:** one proof list for each product, kept by a program from Gate 1 to the release.
- **A, to Gate 1:** what everybody expects of a product is written down once, and large products
  come in milestones.
- **B, to Gate 2:** a design for the real number of people, with a judge of its own.
- **C:** every product starts with much more: real screens, accounts, messages, payments.
- **D, to Gate 3:** every requirement clicked through, better tests, and a review of the code.
- **E, to Gate 4:** the finished product judged as a whole, loaded, attacked, released,
  documented.
- **F and G:** looked after when it runs, and a factory that a company may use.

## What "enterprise grade" means here

A product may be called finished only when all of this is **proved**, not only written down.

| # | The product… | Proved by | Shown at |
| --- | --- | --- | --- |
| 1 | does everything that was asked, for every kind of user | A journey in a real browser for each requirement with a screen, a test for each of the others | Gates 3, 4 |
| 2 | looks and works like software that people pay for | The Design Reviewer, on the prototype **and** on the finished product | Gates 1, 4 |
| 3 | stays fast with the real number of people and years of data | A load test sized from your answers, with signed-in people who read and write | Gate 4 |
| 4 | lets nobody see or change what isn't theirs | Threats closed by tests, attacks tried on the running product, a test by people before clients use it | Gates 2, 3, 4 |
| 5 | follows the law on personal data | Each duty has a screen, a job or a named person, and a test where a program can test it | Gates 1, 2, 4 |
| 6 | survives a failure: a server, a provider, a bad release, lost data | Failures caused on purpose, and a backup really restored | Gate 4 |
| 7 | says when something is wrong before a customer does | An alarm for each target, set off on purpose | Gate 4 |
| 8 | can be used by everyone, on a phone and a computer | Accessibility checks on every screen, and a person with a keyboard and a screen reader | Gates 1, 4 |
| 9 | can be changed for years by people who didn't build it | A review of the code, and documents that match it | Gates 3, 4 |
| 10 | can be run by its owner without a developer | The owner's screens, guides for users and for operators | Gates 1, 4 |

**The rule for small apps stays:** every app is measured against the whole list. What doesn't
apply is named in one line with its reason ("No sign-in: one person, on one device"). So nothing
is skipped without a word, and a small app isn't padded.

## What we learned, and why the old plan was not enough

The old plan had five steps: questions, browser journeys, speed, sign-off and Word files. They
test and describe the product better. They don't make a better product. Your reviews showed that:

| What you said | What was behind it | What it means for every agent |
| --- | --- | --- |
| "It looks infinite, how can I review this" | 55 assumptions in one list | A gate shows the few things that need a person first, one at a time |
| "Ask as many questions as you can" | A limit of ours cut the thinking short | No limit that makes an agent stop thinking |
| "Just a simple table", "no search, no pagination, no sorting" | Nobody had asked for it, so nobody built it | What everybody expects is written down **once**, and counts for every product |
| "No login for user personas", "just 1% of the requirement" | No check compared the whole result with the whole request | Every requirement is followed to the end, by a program |
| "Not a single thought in the design" | The agent never saw its own work, and nobody judged it | The agent looks again, and an independent agent judges as a demanding client |

The prototype agent was corrected with five things: a **standard**, **ready-made parts**, a
**second look**, an **independent judge**, and a **program that uses the result**. The first test
is good: the new judge found all seven of your points by itself.

**The same causes are still in the other agents.** Found in their instructions and in what new
apps start with, on 30 December:

- The architect is told that the best design is "the smallest one", to assume "a small company"
  when numbers are missing, and to ask at most 3 questions. It has US$4 for any size of product.
- The security reviewer may name at most 10 threats, for a to-do list and for a bank.
- The Builder is told to make "the smallest change", with US$3 for a task. Nobody reviews the code
  itself: the Verifier is told that style, names and other ways to write it are no issue.
- The load test calls three addresses **without signing in**, so it mostly measures how fast the
  app says "please sign in".
- The checks look at one task at a time. Nobody looks at the finished product as a whole.
- A new product starts with sign-in, two roles, a team page and a history. Request 254 also needs
  sign-up, an owner's area, plans, payments, coupons, refunds, receipts, email, SMS, WhatsApp,
  notifications, reminders at a set time and work without internet. Today each run would invent
  all of that again, with new faults each time.
- No product has ever been released. The setup for AWS, going back, the alarms and restoring a
  backup have never been tried for real.

## The backbone: one proof list for each product

This holds all the steps together. It is a plain program, not an AI, so nothing can be claimed
that didn't happen.

- Every requirement, every target, every duty from the law, every threat and every point of the
  product standard (A3) gets **one line**, from Gate 1 to the release.
- Each agent adds its part to the line: the screen, the design, the test, the task, the result.
- A gate can't open while a line that belongs to it is empty. "Doesn't apply" needs a reason, and
  you see it at the gate. "A person must check it" stays on the list until that person has.
- You see it as one sentence ("212 of 214 proved, 2 need you"), then those two. Never as a list of
  214.
- The sign-off report (E5) and the documents (E6) are made from it.

---

# Part A. From the request to Gate 1: the right product

## A1. Ask before assuming · Product Analyst (2) · built

The analyst settles nine topics for every new product (users, busiest hour, growth, speed,
downtime, data about people, how long it is kept, laws, devices), without a limit on questions.
Gate 1 shows targets and assumptions one at a time.

## A2. Prototypes that a client would accept · Prototype Builder (4), Design Reviewer (17) · in test

- `.factory/screens.md` is the standard, with ready-made parts, hundreds of made-up entries, a
  second look, a program that uses every page, and an independent judge with up to 4 rounds.
- **Done when:** from the requirements of request 254 the agent makes a prototype about as good as
  the sample that you were shown, without seeing it, and you say so. Also tried: an existing app,
  a website and a phone app.

## A3. The product standard · Product Analyst (2), Spec Critic (3)

`screens.md` says what every screen has. Nothing says what every **product** has. New file:
`.factory/product-standard.md`, with a number for each point, so that it can be followed.

| Area | What is expected without anyone asking |
| --- | --- |
| Accounts | Sign-up or invitation, confirmed email, forgotten password, second step for owners, list of open sessions, closing the account |
| Roles | Who may do what as one table, someone to hand over to, no single person who can lock everyone out |
| Owner's area | Figures, people, settings, what failed, what needs action. No developer needed for daily work |
| History | Who did what and when, for everything that touches money, access or personal data, with search and export |
| Messages | Each kind of message with its text, who gets it, how to switch it off, and what happens when it can't be sent |
| Money | Prices with tax, receipts, failed payments, refunds, cancelling, and the sum that must match the provider's |
| Data | Import, export, search, the largest amounts, what is deleted when, what is kept by law |
| Privacy | Notice, consent and its withdrawal, seeing, correcting and erasing one's data, a named contact |
| Other systems | What each one gives, and what people see when it is down |
| Help | First steps for a new user, empty pages, help texts, a way to reach support |
| Languages and places | Languages, time zones, dates, money |

- **Product Analyst:** goes through every area for every kind of user: first day, normal day, bad
  day, last day. Asks where a choice is needed, and writes "doesn't apply" with a reason
  otherwise. What costs money, collects more personal data or sends messages is still asked. The
  limit of 600 words for the brief goes.
- **Spec Critic:** two new questions. *What would a competitor's product have that this one
  lacks?* And *what can this user not do that they will need in the first month?* It suggests; you
  decide.
- **Industry packs:** the three packs are drafts that nobody has checked. A person who knows the
  field reads each one before the first product uses it. New packs come with the first product of
  a field, such as payments.
- **Done when:** a one-line request brings requirements in which every area is settled, the critic
  finds at least 9 of 10 gaps that were hidden in a test request on purpose, and the extras nobody
  asked for stay out.

## A4. Large products cut into milestones by themselves · Intake & Router (1), Product Planner (15)

Request 254 became 52 requirements in one run of size M. Nobody can review that well, and one
mistake in the design spoils all of it.

- **Intake & Router:** judges the size again after the questions, when it is really known. Today
  it is judged once, from the first line.
- **Product Planner:** above about 20 requirements it proposes milestones, each a product that
  somebody can use, with the shared things (accounts, roles, data, look) decided first for all.
  Its tests today only check that it finishes. It gets real ones: a good cut and three bad ones.
- The prototype shows the **whole** product. The milestones say what is built when.
- **Done when:** request 254 sent again as a test is cut into milestones that you agree with.

## Gate 1: what you decide

The prototype to click through, the few decisions, the numbers, and "doesn't apply" with reasons.
New: **what is missing compared with the standard**, and a first range for what it costs to run.

---

# Part B. The design, to Gate 2: built to last

## B1. A design that carries the product · Architect (5)

- **Sized from the targets,** not from "the smallest" or "a small company". Still nothing without
  a reason: each part names the target or requirement that needs it. Too much is a fault as well.
- **As many questions as it needs,** like the analyst, and limits that fit the size of product.
- **New headings,** each short and each on the proof list:
  - what happens when each part or provider fails, and what people see then
  - how much data in one and in three years, and the calls that get slow first
  - work in the background: retries, no double sending, what is left over after a crash
  - how data is kept apart between companies and people
  - how long it may be down and how much may be lost, and how the design reaches that
  - what is measured, which alarm belongs to which target
  - how data is moved in from an older system, and how it gets out
- **Choices are compared** where they are expensive to change later, with the reason against each.
- **A second look,** as for prototypes: it plays the five most important journeys and the three
  worst failures through its own design, and corrects it.
- **Pictures:** the parts, the main flows and the data, drawn by a program from its text.

## B2. Security and privacy as a design task · Security Reviewer (6)

- No limit of 10 threats. The serious ones first, the rest folded away.
- **A table of rights:** every role against every call. A program turns it into tests that try
  each forbidden combination. This is among the most common holes in business software.
- **Privacy:** which data, why, where, how long, who sees it, which provider in which country, and
  what happens after a leak. Each duty of the pack gets a line on the proof list.
- Money, files, links in emails and calls from other systems get their own lists of attacks.

## B3. A judge for the design · Architecture Reviewer (18) · new

Today only security is judged. A design that is slow, fragile or too large passes to Gate 2.

- The new agent reads the design as an experienced architect who has to run it. It looks for what
  breaks first at the target size, what can't be undone, and what isn't needed.
- **Done when:** in six designs with faults put in on purpose (a list read whole into memory, a
  message sent twice, a change of data that stops the old version, a provider without a plan for
  failure, a missing index, a part too many) it finds at least five, and passes a good one.

## Gate 2: what you decide

Faults and choices in everyday words: what can happen, to whom, how likely, and whether it can
wait. The few that need you come first, picked as at Gate 1. Today the words are the agents' own,
such as "the release role can register a task definition".

---

# Part C. What every product starts with

Agents build well what they can copy from. This part saves the most faults and the most time.

## C1. The screens of real apps · starter kits, Builder (9), Verifier (10) · next, approved

The parts of the prototypes as real parts of the product: the frame with side menu, search,
notifications and account menu, tables with search, filters, sorting and pages **in the
database**, detail pages with tabs, key figures and charts, forms, side panels, empty and failed
states, light and dark. The prototype and the product then look the same because they use the same
parts.

- **The prototype is the least a product must have, not the whole.** A fixed list of situations
  (no connection, a refused entry, two people at once, signed out in the middle…) says what people
  see and what happens to their work. The parts solve the general ones, the design settles the
  others for each page, and a program causes failures on purpose in a real browser.
- **Existing apps don't change by themselves.** They can take the better handling of errors
  without a new look, and a change keeps the look that the app has. A new look for a whole app is a
  request of its own. Apps with parts or tools of their own keep them and follow the same rules.
- **Done when:** the finished screens of a test product get the same marks from the Design
  Reviewer as its prototype, and a list of 100,000 entries opens within the speed target.

## C2. The business parts

Each is ready, tested and secure, and is **left out** unless the product needs it.

| Part | What it holds |
| --- | --- |
| Accounts for the public | Sign-up, confirmed email, sessions on several devices, closing an account. Today only an admin can add people |
| Owner's area | A sign-in of its own, people, blocking, settings, what failed |
| Roles and rights | More than today's two, from the table of rights (B2) |
| Work in the background | At a set time, once only, with retries and a list of what failed |
| Messages | Email, notifications, SMS and WhatsApp behind one switch for each person, with a limit and a record |
| Plans and payments | Plans, limits, coupons, renewals, failed payments, refunds, receipts, and matching with the provider |
| Files | Upload with a virus check, size limits, private links. The web firewall now refuses more than 8 KB |
| Import and export | Large files in the background, with a report of faulty lines |
| Privacy | Consent, see and erase one's data, deleting after a set time |
| Languages | Texts apart from code, time zones, money |
| Work without internet | Keeping changes, sending them later, and what happens when two people changed the same |

- Order: what request 254 needs first (accounts, owner's area, background work, messages, plans
  and payments).
- Each provider (payment, SMS, WhatsApp) sits behind a plug with a stand-in, so everything can be
  tested without an account. You choose the providers.

## C3. Ready to be run

- Sign-ins survive a release. Today they are kept in one copy's memory and end with every restart.
- Measurements for each call, each job and each provider. One number follows a request through all
  logs. Today there are logs, and three alarms: errors, a copy that is down, a full disk.
- More copies start by themselves under load.
- Backups kept as long as the target says, also outside the first region where it asks for that.
  Today: 7 days, in one region.
- The product's own web address with encryption all the way.
- Automatic checks for code quality, and for packages that become unsafe **after** the release.

## C4. Apps that no kit fits · Project Starter (16), Gate 0

It gets the same list (C1 to C3) and says for each point what its project has, and what a person
must add. Without that, "Something else" is offered for small tools only, and says so.

---

# Part D. The build, to Gate 3: every change right

## D1. Every requirement clicked through in a browser · Test Designer (7) · planned, waits for you

This was step 2 of the old plan. The journeys are written before the code, run at computer and
phone size after every change, and a missing or failing one stops it. A wrong journey can be
corrected by its writer, never by the Builder.

- **Done when:** the to-do app's own features are clicked through on every change, and each of 12
  faults put in on purpose is caught.

## D2. Tests for what usually goes wrong · Test Designer (7)

- Every forbidden combination of the table of rights (B2).
- Two people at the same moment, a double click, the same call twice, a provider that is slow or
  down, the end of a month, another time zone, very long names, the largest amount of data.
- Money: sums over many made-up orders must match to the last coin.
- **How good are the tests?** A program breaks the code in many small ways. Tests that don't
  notice go back. That says more than counting tested lines.
- Limits by size: a real run needed 100 turns and 58 minutes, and one try may use 80 and 45.

## D3. Tasks that fit the design · Task Planner (8)

- First the shared things, then one full slice for a user after the other, so that something works
  after each task.
- Each task names its lines of the proof list, the screens from the prototype and the ready-made
  parts to use. A line that no task has stops the plan.

## D4. Code that others can live with · Builder (9), new Code Reviewer (19)

- **Builder:** "the smallest change that is really right" stays for fixes. For new features the
  yardstick is the approved design and prototype, complete, with its failures and empty states.
  Larger limits, a second look at its own screens as pictures, and ready-made parts first.
- **Code Reviewer:** reads each change as the colleague who has to change it next year: wrong
  place, doubled code, slow calls to the database in a loop, errors that vanish, missing logs, a
  package too many. Up to 3 rounds. It doesn't judge taste.
- **Done when:** of 12 such faults put into real changes it finds at least 10, and has at most one
  false alarm in four clean ones.

## D5. Judged on the running app · Verifier (10), Security Reviewer (6)

- The Verifier gets pictures and results from the running app, not only code, and compares each
  screen with its prototype. A walk that it doubts is run again.
- What it "noticed" can't be waved through any more: each point gets fixed, or accepted by you.

## Gate 3: what you decide

Today you approve every task, 9 to 11 in each of the larger runs so far. That is too much to do
well. Once D1 to D5 work, a task that passed everything and touches no sign-in, payment or personal data
is merged by itself, and you see it in the daily report. You decide on the risky ones, and on the
finished milestone, with pictures of before and after.

---

# Part E. The whole product, to Gate 4: ready for customers

## E1. The finished product, looked at as a whole · Design Reviewer (17), Verifier (10) · new

After the last task and before the release. Nobody does this today.

- The Design Reviewer judges the **real** product with the marks it gave the prototype.
- All journeys of all milestones run on one installation with years of made-up data.
- Update test: the version before, with data in it, becomes this version, while people use it.
- What is weak goes back as a task. **Done when:** a product with six faults between its tasks
  (two menus, a word used for two things, a page that nothing leads to…) doesn't pass.

## E2. Speed and load, sized from the answers

This was step 3 of the old plan.

- Signed-in people who read **and** write, as many as the busiest hour, with the data of two
  years. Then twice as many, to see what breaks first. Then the target load for hours, to find
  leaks.
- A one-page app is timed on a slowed-down phone.
- With a test environment on AWS also there, at full size.
- **Done when:** an app that misses a target can't pass, and a report says what was measured.

## E3. Attacked on purpose · Security Reviewer (6)

- A scanner that really attacks, signed in as each role, on a throwaway installation. Today's only
  looks, and doesn't attack.
- The agent tries each threat of the design on the running product.
- Before the first client: the test by people in `penetration-test.md`. Its findings become
  requests.

## E4. A release that was practised · Release Engineer (11)

- **First of all, one real product on AWS.** Until then every line about running is theory. It
  needs an account and your yes to the monthly cost (about US$71 for staging by our own estimate).
- Practised on staging, by a program, for each release: going back, restoring a backup into a new
  database, one copy failing, a provider failing, each alarm. With the time it took, against the
  targets.
- New features can be switched on for a few people first, and off without a release.
- Data is changed in steps, so that the old version keeps working.

## E5. The sign-off report

This was step 4 of the old plan. One page for each release, made from the proof list: requirements
with results, speed, security, privacy, recovery, what is open, what was accepted by whom, and who
signed. Production is refused without it and a person's UAT answer. UAT comes with a script: who
tries what, with which account, and what should happen.

## E6. The documents

This was step 5 of the old plan. Made from what the agents already write, so facts are written
once, with document control (version, history, prepared, reviewed, approved).

| Document | For | What it holds |
| --- | --- | --- |
| Solution design | Client, management | Scope and what is left out, milestones and how they are accepted, who uses what, integrations, scale, risks and decisions |
| Architecture | Engineers | Targets and how each is measured, the parts and flows, identity, deployment, failure and recovery, monitoring, decisions |
| Database design | Engineers | Every table and column, keys, indexes, personal data, size, how long it is kept, backup |
| Data protection and security | Client's security team | What is at stake, attackers, how data is kept apart, keys, rights, laws, what happens after a leak, what risk remains |
| User guide | Every kind of user | The main tasks with pictures from the real product, made anew with each release |
| Operator's handbook | Whoever runs it | Alarms and what to do for each, release, going back, restoring, keys, contacts |
| API description | Other teams | Every call with an example, only if others call it |

- The factory can write Word files already, without pictures and without a package. Pictures of
  the design and the screens are added.
- A program compares them with the code: a table or a call that isn't in the document stops the
  release.
- **Done when:** you put them next to a set that you consider good, and accept them.

## Gate 4: what you decide

The sign-off report on one page, a link to staging, the UAT script, and what is still open in
everyday words. A person you name signs. For risky products, two.

---

# Part F. After the release: it stays good

## F1. Looked after · Operate & Maintain (13)

- Signals come by themselves: alarms, errors, slow calls, failed payments and messages, unsafe
  packages, certificates and budgets. Today a person pastes them in.
- S1 and S2 reach a person at once, with the page of the handbook that fits. Afterwards: a short
  report on what happened and what prevents it.
- Each month for each product: were the targets kept, what did it cost, what grew.
- Feedback from users becomes requests, sorted, for you to choose from.

## F2. Handed over, and learned from · Handover & Learning (12)

- Updates the documents of E6 instead of writing separate ones, and checks them against the code.
- **Every "no" of a person becomes a test.** When you refuse something, the refused work and your
  words go into the test set of the agent that should have noticed. The Design Reviewer was proved
  this way, on the prototype that you refused. This is what makes the factory better with each
  product.
- Lessons are grouped, so that you decide on a few rules, not on dozens of single ones.

## F3. Measured · Auditor (14)

Each week, for each agent: how often a person refused its work, faults found after its step, and
rounds needed. The agent with the most faults that slipped through is improved next. So the order
of work comes from facts.

---

# Part G. The factory itself

A company also asks whether the factory is safe to use.

- **Private by default.** Every new app is public since 29 December, and client work is not. That
  should be a clear choice with every request, and the factory's records follow it.
- **People:** company sign-in, roles for each product and gate, two people for risky decisions, a
  history of who decided what. The settings for two people exist and are off.
- **Accounts:** company accounts for GitHub, Claude and AWS instead of personal ones, and a key of
  its own for each app.
- **Size:** a real index of requests and one search across everything. Today the server holds
  every run in memory.
- **Safe changes:** a changed instruction runs its agent's tests before it reaches real requests.
  That is built and switched off.
- **Real use by others:** one person who doesn't know the factory takes a request through all
  gates, and we watch where they stop.

---

# The order to build it

By gate, except where something later is needed first. Each step has its own short plan, your yes,
its own tests with the real Claude, and your judgement of the result.

| Order | Step | Why now |
| --- | --- | --- |
| 1 | **A2** prototypes | In test. You see the result before the merge |
| 2 | **C1** screens of real apps | Approved. Without it a good prototype becomes a plain app |
| 3 | **A3** product standard, **A4** milestones, and the **proof list** | Everything after it hangs on them |
| 4 | **D1** browser journeys | The plan is ready. Fills the first real column of the proof list |
| 5 | **B1, B2, B3** design, and Gate 2 in everyday words | Before a large product is designed |
| 6 | **C2** business parts for request 254, **C3** ready to be run | Then request 254 can be built from sound parts |
| 7 | **D2 to D5** tests, tasks, code review, Gate 3 | Before request 254 is built |
| 8 | **E1, E2, E3** the whole product | With request 254 as the first real case |
| 9 | **E4** AWS and practised release, **E5** sign-off | The first real release of the factory |
| 10 | **E6** documents, **F1 to F3** after the release | When there is something real to describe and to run |
| 11 | The rest of **C2**, **C4** and **G** | G moves up before the team or a client uses the factory |

F2's rule, "every no becomes a test", starts at once and needs no step of its own.

**Request 254 waits at Gate 1.** My suggestion: after step 1, send it back once, so that you get
the new prototype. Then let it wait at Gate 1 until step 3, which adds what the standard finds
missing and cuts it into milestones. Build it after step 7: then it is the first product made with
all of this. If you want to see it sooner, build it after step 2. It gets the rest with later
changes.

# How we know that it worked

Not by our own word. After step 10:

1. **Three products from start to end:** the to-do product with plans and payments (request 254),
   a change to an existing one (Bench Tracker), and a new kind that no agent was tuned on.
2. **All ten points** of the table at the top are proved for each, on the proof list.
3. **Faults put in on purpose** at every stage: at least 9 of 10 are caught before Gate 4.
4. **Somebody else judges:** a person who builds such products for a living gets product, code and
   documents without being told who made them, and says what they would refuse.
5. **You** put it next to a product that you consider good. You have the last word.

Until all five hold, we say "on the way to enterprise grade", not "enterprise grade". Even then,
no factory can promise a product without faults, and some points always need people: the law, the
attack test, and the final yes.

# What only you can give

| What | Needed for | From when |
| --- | --- | --- |
| An AWS account, and a yes to the monthly cost | E4, half of E2 | Step 9, better earlier: it takes time |
| Providers for payments, SMS and WhatsApp | C2 | Step 6. Stand-ins work until then |
| A web address (domain) | C3, E4 | Step 9 |
| Someone who knows the law on personal data | A3, E6 | Before real users |
| People for an attack test | E3 | Before the first client |
| Company accounts for GitHub, Claude and AWS | G | Before the team starts |

# Decided on 30 December 2026

| Question | Decision |
| --- | --- |
| Two new agents, for the architecture (18) and for the code (19)? | Yes |
| May tasks without risk be merged without you (Gate 3)? | Yes, once D1 to D5 work. Sign-in, payments and personal data always come to you |
| When is request 254 built? | After step 7, approved with the plan |
| The order of the steps | As above, approved with the plan. A client with a date would move G and E4 up |

# Limits on a run

US$150 and 24 hours for a small run, US$600 and 90 hours for a medium one, US$2,500 and 240 hours
for a large one, US$5,000 for all runs of a day. The limits **for one try** of an agent are the
ones that still cut work short. Each step sets them for its agents from measured runs. The guards
against going round in circles stay: 3 tries, and the same failure twice stops the run.

# Where the steps of the old plan went

| Old | New |
| --- | --- |
| 1. Ask before assuming | A1 |
| 2. Every requirement clicked through | D1 |
| 3. Speed and load | E2 |
| 4. A sign-off report | E5 |
| 5. The four documents in Word | E6, now seven |

# Not in this plan

- iPhone apps: they need Mac machines. Android stays as it is.
- Certificates such as ISO 27001 or SOC 2. Those are given to a company, not to a product. The
  documents and records of this plan help with them.
- Rebuilding apps that exist. They get the new checks with their next change, and a new look only
  when you ask for it.
