# The plan: a factory that delivers enterprise products

**This is the only plan for this work.** It joins the plans of 29 and 30 December 2026, which you
approved, with your changes of 31 December. The steps are done one after the other, in this order. What was checked, and what was
not, is in `backlog.md`.

**How we work through it**

1. One step at a time. The next one starts when you have accepted the one before. Only
   step 13a runs beside step 3, because the two touch nothing in common.
2. At the start of a step I show you only what is new since this plan, on one screen. You say yes.
3. At its end you see the result yourself, I say what was checked and what wasn't, and I ask
   before the merge.
4. Every step says what happens to existing projects, and how errors and special cases are
   handled. Where that is missing below, it is added before the step starts.

Cost is not weighed for now. It is optimised later, when the factory is mature. **So no agent keeps a
tight limit on money, turns or time** (see "Limits on a run").

# The agents

18 agents work today, and 2 more are planned. "Working" means the agent is built and takes part in
runs. The last column names the steps of this plan that build or improve it.

| No | Agent | What it does | Today | Steps |
| --- | --- | --- | --- | --- |
| 1 | Intake & Router | Sorts a new request by type, size and risk | Working | 5 |
| 2 | Product Analyst | Turns a request into questions, then into requirements that can be tested | Working | 1, 4 |
| 3 | Spec Critic & Scope Guard | Looks for what is wrong, missing or outside the scope | Working | 4 |
| 4 | Prototype Builder | Builds the clickable prototype that people approve | Working | 2 |
| 5 | Architect | Designs the tools, parts, data, big decisions and monthly cost | Working | 3, 8 |
| 6 | Security Reviewer | Looks for ways to attack or misuse the design and the change | Working | 8, 10, 11 |
| 7 | Test Designer | Writes the acceptance tests before the code | Working | 3, 7, 10 |
| 8 | Task Planner | Splits the work into small tasks, in an order that works | Working | 3, 10 |
| 9 | Builder | Writes the code until the tests pass | Working | 3, 10 |
| 10 | Verifier | Decides from evidence whether the change does what was asked | Working | 3, 10, 11 |
| 11 | Release Engineer | Prepares the release, what to watch and the way back | Working, no real release yet | 12 |
| 12 | Handover & Learning | Writes the handover and turns mistakes into better rules | Working | 13b, 14 |
| 13 | Operate & Maintain | Turns signals from a running app into a few clear tickets | Working, no live app yet | 14 |
| 14 | Auditor | Reads all runs and tells people the few things that need them | Working | 14 |
| 15 | Product Planner | Splits a large product into modules and releases | Working | 5 |
| 16 | Project Starter | Writes the first project of an app that no starter kit fits | Working | 15 |
| 17 | Design Reviewer | Judges the prototype like a demanding client | Working | 2, 11 |
| 18 | Architecture Reviewer | Judges the design: what breaks first at full size, what can't be undone, what isn't needed | **Not built** | 8 |
| 19 | Code Reviewer | Reads each change for code that is hard to live with | **Not built** | 10 |
| 20 | Design Writer | Writes the four design documents for the client | Working | 8, 13a, 13b |

# The steps

| Step | What | Agents | State | Why at this place |
| --- | --- | --- | --- | --- |
| 1 | Ask before assuming | 2 | **Done** | |
| 2 | Prototypes that a client would accept | 4, 17 | **Done**, merged on 31 December | |
| 3 | The same screens in finished products | 5, 7, 8, 9, 10 | **Done**, merged on 31 December | |
| 4 | The product standard | 2, 3 | **Done**, merged on 1 January: the list has 86 points, every agent knows what was settled, Gate 1 shows it in one sentence, and an app can be compared with it | Everything after it hangs on what a product must have |
| 5 | Large products in milestones | 1, 15 | Built, waits for the merge (pull request 263). Tried with a made-up product up to a milestone's Gate 2; its building and release come with the first real one | Large requests can't be reviewed in one piece |
| 6 | One proof list for each product | a program | Not started | It follows every requirement from here to the release |
| 7 | Every requirement clicked through in a browser | 7 | Plan written, on hold | Fills the first column of the proof list |
| 8 | A design that lasts | 5, 6, new 18 | Not started. The plan for agent 18 is written | Before a large product is designed |
| 9a | Ready-made parts that request 254 needs | starter kits | Not started | Then request 254 can be built from sound parts |
| 9b | Several customer companies, ready to be run, and the other parts | starter kits | Not started | Before a product is sold to companies, and before the first release |
| 10 | Every change right | 6, 7, 8, 9, 10, new 19 | Not started. The plan for agent 19 is written | Before request 254 is built |
| 11 | The finished product as a whole | 6, 10, 17 | Not started | With request 254 as the first real case |
| 12 | The first real release | 11 | Not started | The factory has never released a product |
| 13a | The four design documents | new 20, a program | **Done**, merged on 1 January: an agent writes them to a standard, a second reader checks them, and every drawing says what to see in it | A client reads them before building starts. It touches nothing that step 3 changes, so it ran beside it |
| 13b | The other documents, and all of them kept true | 12, 20, a program | Begun: what you answer or decide reaches the design documents (merged on 2 January). The rest is not started | When there is something real to describe |
| 14 | After the release | 12, 13, 14 | Not started | When there is something real to run |
| 15 | The factory itself, and what is left | 16, the app | Not started | Moves up before the team or a client uses the factory |

**Request 254** went back to the Prototype Builder on 31 December, to get its new prototype. After
Gate 1 it waits for steps 4 and 5, which add what the standard finds missing and cut it into
milestones. It is built after step 10, as the first product made with all of this. If you want to
see it sooner, it can be built after step 3.

One rule starts at once and needs no step: **when you refuse something, it becomes a test** of the
agent that should have noticed.

# What "enterprise grade" means here

A product may be called finished only when all of this is **proved**, not only written down.

| # | The product… | Proved by | Shown at |
| --- | --- | --- | --- |
| 1 | does everything that was asked, for every kind of user | A journey in a real browser for each requirement with a screen, a test for each of the others | Gates 3, 4 |
| 2 | looks and works like software that people pay for | The Design Reviewer, on the prototype **and** on the finished product | Gates 1, 4 |
| 3 | stays fast with the real number of people and years of data | A load test sized from your answers, with signed-in people who read and write | Gate 4 |
| 4 | lets nobody see or change what isn't theirs, and keeps every customer company apart | Every call tried as another role and as another company, threats closed by tests, attacks tried on the running product, a test by people before clients use it | Gates 2, 3, 4 |
| 5 | follows the law on personal data | Each duty has a screen, a job or a named person, and a test where a program can test it | Gates 1, 2, 4 |
| 6 | survives a failure: a server, a provider, a bad release, lost data | Failures caused on purpose, and a backup really restored | Gate 4 |
| 7 | says when something is wrong before a customer does | An alarm for each target, set off on purpose | Gate 4 |
| 8 | can be used by everyone, on a phone and a computer | Accessibility checks on every screen, and a person with a keyboard and a screen reader | Gates 1, 4 |
| 9 | can be changed for years by people who didn't build it | A review of the code, and documents that match it | Gates 3, 4 |
| 10 | can be run by its owner without a developer | The owner's screens, guides for users and for operators | Gates 1, 4 |

**The rule for small apps stays:** every app is measured against the whole list. What doesn't
apply is named in one line with its reason ("No sign-in: one person, on one device"). So nothing
is skipped without a word, and a small app isn't padded.

# One product for several customer companies

Software that is sold to companies usually serves many of them from one installation ("multi-tenant").
Each company sees only its own people, data and settings, as if the product were made for it. The
factory must be able to build that, so it is part of every step, not something added at the end.

**Today:** new products with a server already keep each company's data apart, in the database itself.
But only the first company is set up, there is **one company login for the whole product**, and an
admin adds and removes each person by hand.

**Who gets it:** the analyst asks early who the product is for: one person, your own company, several
customer companies, or the public. It is decided before the design, because it is expensive to change
later. An app for one person or one company says "doesn't apply" with the reason.

**The usual design:** one installation and one database, where every row belongs to a company and the
database itself refuses the rest. A database or a key of its own for one customer is an option, for a
contract that asks for it.

| What | What it means |
| --- | --- |
| Customer companies | The owner adds, blocks and closes a company, and invites its first admin, without a developer |
| **A login for each customer** | Each company connects its own login, such as Microsoft, Google or Okta (OpenID Connect or SAML). It must first prove that the email domain is its own, so that nobody signs in to another company. People without such a login still use a password and a second factor. An admin can get in when the company's login is broken |
| People who join and leave | They come, change and go with the customer's own list of people (SCIM). Whoever leaves is signed out at once, and their work is handed over |
| One person in several companies | Chooses the company, and never sees two mixed |
| Settings of each company | Name, logo, roles, languages, which features are on |
| Plans and bills of each company | Number of people, use, limits, invoice |
| Help from our side | Our own people see a customer's data only with that customer's yes, for a limited time, and it is recorded where the customer can read it |
| Leaving | All data of one company can be exported, deleted and restored without touching another |
| Fair use | One customer's rush doesn't slow the others |

The company also goes with everything that isn't a screen: files, search, exports, messages, work in
the background, stored copies and logs. That is where such products usually leak.

| Step | What it adds for this |
| --- | --- |
| 3 | Lists never show another company's data |
| 4 | The question who the product is for, and the points above in the product standard |
| 5 | Companies, roles and logins are decided first, for all milestones |
| 6 | A line on the proof list for each point above |
| 8 | The design says how companies are kept apart, and the security review attacks exactly that |
| 9b | All of it as a ready-made part |
| 10 | Every call is tried with an account of another company |
| 11 | Load with many companies, one of them very large, and the attack from one company on another |
| 12 | A new feature can be switched on for one company first |
| 13 | The document on data protection shows how companies are kept apart. An admin's guide for customers |
| 14 | Alarms, use and faults for each company |

# What we learned, and why the first plan was not enough

The first plan had five steps: questions, browser journeys, speed, sign-off and Word files. They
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
  when numbers are missing, and to ask at most 3 questions.
- The security reviewer may name at most 10 threats, for a to-do list and for a bank.
- The Builder is told to make "the smallest change". Nobody reviews the code itself: the Verifier is told that style, names and other ways to write it are no issue.
- The load test calls three addresses **without signing in**, so it mostly measures how fast the
  app says "please sign in".
- Most agents had tight limits on money, turns and minutes for one try. They are removed
  ("Limits on a run").
- The checks look at one task at a time. Nobody looks at the finished product as a whole.
- A new product starts with sign-in, two roles, a team page and a history. Request 254 also needs
  sign-up, an owner's area, plans, payments, coupons, refunds, receipts, email, SMS, WhatsApp,
  notifications, reminders at a set time and work without internet. Today each run would invent
  all of that again, with new faults each time.
- No product has ever been released. The setup for AWS, going back, the alarms and restoring a
  backup have never been tried for real.

# Step 1. Ask before assuming

Agents: 2. State: **done**.

The analyst settles nine topics for every new product (users, busiest hour, growth, speed,
downtime, data about people, how long it is kept, laws, devices), without a limit on questions.
Gate 1 shows targets and assumptions one at a time.

# Step 2. Prototypes that a client would accept

Agents: 4, 17. State: **done**. Merged on 31 December (pull request 256). You accepted the new to-do
prototype the same day.

- `.factory/screens.md` is the standard, with ready-made parts, hundreds of made-up entries, a
  second look, a program that uses every page, and an independent judge with up to 4 rounds.
- **Tried with:** a to-do list, an app that exists, and a website. Known weak points are in
  `backlog.md`.

# Step 3. The same screens in finished products

Agents: 5, 7, 8, 9, 10. State: **done**. Merged on 31 December (pull request 257). What was checked,
and what is still weak, is in `backlog.md`.

The prototype decides how a product looks and the normal way
through. It is the **least** a product must have, not the whole.

What gets built:

1. **One look:** prototype and product use the same styles, and a test fails when they drift
   apart.
2. **The same parts as real code:** frame with side menu, search, notifications and account menu,
   tables, detail pages with tabs, key figures, charts, forms, side panels, settings, empty and
   failed states. No new package.
3. **Lists in the database:** search, filters, sorting and pages, also with 100,000 entries, and
   never with another company's data.
4. **A good example in every new app:** sign-in, first page, team, history and settings.
5. **One-page apps** get the same parts, without a server.
6. **The agents** (5, 7, 8, 9, 10) learn to use them. A list that lost its search or pages on the
   way from prototype to product goes back.

What the prototype doesn't show, such as errors and special cases:

- **A fixed list of situations** (`.factory/situations.md`): slow or no connection, a refused
  entry, a double click, two people at once, signed out in the middle, a provider that is down,
  very long names, thousands of entries, a page still open from the version before. Each says what
  people see and what happens to their work.
- **The parts solve the general ones once.** Typed text stays when saving fails, and "Try again"
  is always there. Today a lost connection can show the browser's own technical text.
- **Each page and action is checked against the list** before the build: "the part does it", "own
  rule", or "doesn't apply, because…". A program refuses gaps. Only real choices come to you.
- **A program causes failures on purpose** on every page, in a real browser.
- **Pages and messages that the prototype lacks**, such as emails and receipts, are built with the
  same parts and shown at Gate 3. One that needs a new decision about money, personal data,
  messages or rights is asked.

Existing projects:

| Project | What happens |
| --- | --- |
| New products, also request 254 | Start with everything |
| Room Booking, Bench Tracker, To-do list, Loan Calculator, Bill Splitter | Can take the better handling of errors without a new look. A change keeps the look that the app has |
| PropertyOS | Keeps its own parts. Missing ones are added in its style |
| smart-queue | Bootstrap and plain JavaScript: the same rules, without the ready-made parts |

Nothing changes by itself. A new look for a whole app is a request of its own, "Renew the
screens", with a prototype and pictures of before and after. Agents see pictures of an app's real
screens before they change it. For PropertyOS and smart-queue these come from you or from an extra
step.

- **Order:** the main parts, the situations and one finished page first. **You look at it before
  the rest is built.**
- **Done when:** the real Builder makes three pages from a prototype that shows no errors, and
  they handle errors all the same; no page gets a lower mark than in the prototype; at least 11 of
  12 faults put in on purpose are found; copies of the five apps still build and pass their tests.

# Step 4. The product standard

Agents: 2, 3. State: **done**, merged on 1 January. You reviewed
the list three times, and it has 86 points now. The Product Analyst settles it for each new
product, and a program refuses gaps. The Spec Critic checks whether each point is settled truly.
The agents after them know what was settled, the Product Planner settles it once for a product
that is built in parts, Gate 1 shows it in one sentence, and "Compare with the standard" reports
what an app lacks. What was checked and what is open is in `docs/backlog.md`.

**Plan approved on 30 December.** `screens.md` says what every screen has. Nothing says what every
**product** has. The analyst is even told to move what is "only added because other products have
it" to "Later". So request 254 has 52 requirements and not a word about exporting one's data.

New file: `.factory/product-standard.md`, 50 to 60 points in these areas, each with a number:

| Area | What is expected without anyone asking |
| --- | --- |
| Customer companies | Who the product is for. For several companies: everything in "One product for several customer companies" |
| Accounts | Sign-up or invitation, confirmed email, forgotten password, second step for owners, list of open sessions, closing the account |
| Roles | Features with their permissions, roles made by ticking them, groups, and no right outside a role. Someone to hand over to, no single person who can lock everyone out |
| Owner's area | Figures, people, settings, what failed, what needs action. No developer needed for daily work |
| History | Who did what and when, for everything that touches money, access or personal data, with search and export. Kept by a service of its own behind a queue |
| Messages | Each kind of message with its text, who gets it, how to switch it off, and what happens when it can't be sent. Each way of sending is a connector that is set up in the product |
| Money | Prices with tax, receipts, failed payments, refunds, cancelling, and the sum that must match the provider's. Which provider, each one as a connector that can be changed without a release |
| Data | Import, export, search, the largest amounts, what is deleted when, what is kept by law |
| Privacy | Notice, consent and its withdrawal, seeing, correcting and erasing one's data, a named contact |
| Other systems | What each one gives, and what people see when it is down |
| Help | First steps for a new user, empty pages, help texts, a way to reach support. On request a tour, help pages and a chat bot |
| Languages and places | Languages, time zones, dates, money |

Each point is one of three kinds:

| Kind | Example | What happens |
| --- | --- | --- |
| Always | A way back for a forgotten password | Added by itself |
| Offered | Export, invitations | You tick what you want, one question for each area. No answer means "Later" |
| Asked | Costs money, more personal data, sends messages, the law | Asked separately, as today |

- **The kind of product decides what comes up:** a small tool, for one's own company, for several
  customer companies, for the public, or one that sells. You confirm it first. A calculator sees about 5 points.
- **Product Analyst (2):** settles every point that applies, for each kind of user: first day,
  normal day, bad day, last day. "Doesn't apply" needs a reason, and a program refuses gaps.
- **Spec Critic (3):** are the reasons true, and what would this user miss in the first month?
- **Gate 1:** one sentence ("38 included, 4 need you, 11 don't apply"), then those 4, one at a
  time.
- **When things disagree:** a conflict with safety or the law is raised. Then your words count,
  then the contract, the existing app, and the standard last. An "Always" point can be taken out,
  and stays visible until the sign-off. For client work, what the contract doesn't cover is only
  listed.
- **A later answer changes the kind of product:** the new points are asked then.
- **Existing projects:** nothing is added by itself. A change looks only at the points it touches,
  and a small fix at none. "Compare with the standard" shows on demand what an app lacks. A
  running request keeps the list it started with. Request 254 gets it when it is sent back.
- **Industry packs:** the three packs are drafts. Someone who knows the field reads each one
  before the first product uses it. Points about law and tax stay marked until an expert has read
  them.
- **Order:** the list first. **You see it, area by area, before any agent gets it.** You did on
  31 December. Your review made one offer a fixed part and added 11 points: roles made from
  permissions, groups, a history service behind a queue, connectors for messages and payments, the
  question which payment provider, a tour, help pages and a chat bot. The list asks for them from
  now on. The parts themselves are built once, in steps 8, 9a and 9b, and not in each product.
  Your second look the same day added three more: a wait after wrong passwords, the owner's own
  settings for logo, languages and parts where the product isn't for customer companies, and the
  question which other systems the product works with.
- **Done when:** a to-do app, a calculator, a company tool, a shop, a client contract and a change
  to an existing app each settle every point; the critic finds at least 9 of 10 hidden gaps; the
  to-do request brings at most 30 questions in the first round; nothing outside the list slips in.

# Step 5. Large products in milestones

Agents: 1, 15, and a word for every agent that works inside a milestone. State: built
(pull request 263), by the rules below, which were decided on 1 January 2027. On 2 January a
made-up product went through its own run and through Gate 1 and Gate 2 of its first milestone. What
"Done when" asks beyond that needs an app, so it comes with the first real product: see the
backlog.

Request 254 became 61 requirements in one run of size M. Nobody can review that well, and one
mistake in the design spoils all of it. The first try at cutting it gave 18 small pieces. That
was wrong the other way: every piece runs the whole chain of agents and asks you for the scope,
the design, every task and the release.

This step is about the factory, not about one product: how it defines milestones for any
product, how its agents work inside one, and what you do.

## What a milestone is

A product has three levels. Each has one job, and no level does another's.

| Level | What it is | Who cuts it |
| --- | --- | --- |
| Product | Everything that was asked for, with one prototype of the whole | You approve it once |
| Milestone | A part that people can use and that is **released** at its end | Product Planner (15) |
| Task | A small change inside a milestone, built and merged on its own | Task Planner (8) |

A feature is not a milestone. Features are grouped into milestones, and cut into tasks. The
level "release as a group of milestones" goes away: **each milestone is a release.**

## How the planner cuts, in this order

1. **A whole piece of work for somebody.** One area that a kind of person uses from start to end,
   such as "everything about money", never a layer such as "the database".
2. **Usable and worth releasing alone,** on top of the milestones before it.
3. **What others lean on comes first.** The first milestone carries what all share (companies,
   accounts, roles, the main data, the look) together with the first thing worth using.
4. **As few links between later milestones as possible,** so that they can be built side by side.
   The plan shows them in waves: every milestone of a wave needs only earlier waves.
5. **The size of the product sets the number,** by the table below. A bigger product gets bigger
   milestones, not endlessly more of them.
6. **What is risky stays together.** Sign-in, payments and personal data are each reviewed for
   security once, in one milestone, and not in slices.
7. **What waits for you is named.** A milestone that needs a payment account, a legal text or
   data from you says so, so that it doesn't start and then stand still.

| Requirements | Milestones | About this many requirements each |
| --- | --- | --- |
| up to 20 | none: one run | |
| 21 to 50 | 2 or 3 | 10 to 20 |
| 51 to 120 | 3 to 5 | 15 to 30 |
| 121 to 250 | 5 to 7 | 25 to 40 |
| more | 6 to 9 | 40 and more |

The table stands in `.factory/workflow.yaml`, so it can be changed without touching an agent. A
program refuses a cut outside it, unless the planner gives a reason that you see at Gate 1. A
milestone may be a large run. Request 254 would get about 4 milestones instead of 18.

## What you see before you approve the cut

For each milestone, in one line: what people can do then, how many requirements, which wave, what
you must give first, and an estimate of the agents' time, the money and the number of your
approvals. The estimate comes from a program that reads finished runs, not from an agent's
guess. While there are too few finished runs, it says "no estimate yet".

## How each agent works inside a milestone

| Agent | Inside a milestone |
| --- | --- |
| Intake & Router (1) | Knows a milestone by its request. Takes the size from the plan |
| Product Analyst (2), Spec Critic (3) | Take the milestone's approved requirements as they are, and sharpen them in the product's one requirements document. Ask only what is new. Change nothing that you approved without showing it |
| Prototype Builder (4), Design Reviewer (17) | There is one prototype, of the whole product. A milestone adds new or changed screens to it, and draws nothing again that stands |
| Architect (5), Security Reviewer (6) | The architecture of the whole product is decided once, before the first milestone: what all milestones share. A milestone adds the details of its part to the same document, and says what it changes in the whole |
| Design Writer (20) | Writes the four design documents once, for the whole product, before Gate 2. A milestone brings the same four up to date, and every addition in them names the milestone that builds it |
| Test Designer (7), Task Planner (8) | Cut the milestone into tasks. This is where the small slices are made |
| Builder (9), Verifier (10) | As today, task by task |
| Release Engineer (11) | Releases the milestone. One approval for production per milestone |
| Handover & Learning (12) | Writes what the milestone built into the product's documents, for the next one |
| Product Planner (15) | After each milestone, compares what was built with the plan, and proposes changes to the milestones that are left. Nothing changes without you |

## One set of documents, and a tracker

No milestone gets documents of its own. The requirements, the prototype, the product plan, the
architecture and solution, the four design documents, the threats, the test plan and the
description of the product as it is today each exist **once for the product**. A milestone starts from them as they are that day
and writes its changes back, as the understanding gets better. At a gate you see what changed,
not the whole document again.

**Every milestone is tracked** by a plain program, from the records of the runs: where it stands
(not started, requirements, design, build, release, live), its wave and what it waits for, tasks
done of tasks planned, hours, money and your approvals beside the estimate, faults that stayed
open, and what changed against the plan. You see it on the product's page.

The journey of the agents, as a picture: once for the product (requirements, milestones,
prototype, Gate 1, architecture, Gate 2), then for each milestone (sharpen, add to the prototype
and the architecture if needed, tasks, build, release, handover, look at the plan again), then the
product as a whole.

## What you do

- **Once for the product:** the requirements, the prototype and the cut at one Gate 1, and the
  architecture of the whole at one Gate 2.
- **For each milestone:** its first gate stops only if something is new or changed. Otherwise
  it goes on to the design by itself. The design, the merges and the release come to you as the
  rules for those gates say.
- You start each milestone yourself, or the next one of a wave when the one before is released.

## Milestones at the same time

The plan says for every milestone which other milestones it can't work without. From that alone
a program decides what can be built:

- A milestone is **unlocked** as soon as every milestone that it depends on is finished. At the
  start that is often only M1. When M1 is finished, it may unlock two or three at once.
- Unlocked milestones that don't depend on each other are built **at the same time**. How many at
  once is one number in `.factory/workflow.yaml` (`milestones_at_once`, now 2). With 1 they are
  built one after another, so building at the same time is an option and not a must.
- A milestone that isn't unlocked yet can still be designed. It then waits before its tests and
  tasks are written, and goes on by itself when what it waits for is finished. Its design is
  checked against what was really built in between.
- Two milestones that are built at the same time change the same product. Each task is still
  merged alone, on top of the newest code, with all tests run again, so the second one to merge
  is tested together with what the first one added.

## Existing products, errors and special cases

- Runs under way, Bench Tracker's plan and "Plan first" stay as they are. A plan from before keeps
  its releases and is read as before.
- A cut outside the table, a requirement without a milestone or in two, and a milestone that needs
  a later wave are refused by a program.
- You don't like the cut: send it back with a comment. Only the cut is made again.
- A milestone turns out too big while it is built: the planner's look after each milestone
  proposes to split what is left. What is built stays.
- A milestone's requirements change: you see the change at its first gate, and the planner
  checks whether later milestones still fit.
- A product that names no app can't keep a plan, so it is built whole, as today.

## Done when

- Request 254's requirements, and two made-up products of other sizes (about 30 and about 150
  requirements), are cut inside the table, and you agree with the cuts.
- One milestone of a test product runs from its start to its release, and its first gate asks
  you nothing, because nothing changed.
- After that milestone the product still has one requirements document, one prototype and one
  architecture, each with the milestone's changes in it, and the tracker shows where it stands.

# Step 6. One proof list for each product

Agents: a program. State: not started.

This holds all the steps together. It is a plain program, not an AI, so nothing can be claimed
that didn't happen.

- Every requirement, every target, every duty from the law, every threat and every point of the
  product standard (step 4) gets **one line**, from Gate 1 to the release.
- Each agent adds its part to the line: the screen, the design, the test, the task, the result.
- A gate can't open while a line that belongs to it is empty. "Doesn't apply" needs a reason, and
  you see it at the gate. "A person must check it" stays on the list until that person has.
- You see it as one sentence ("212 of 214 proved, 2 need you"), then those two. Never as a list of
  214.
- The sign-off report (step 12) and the documents (steps 13a and 13b) are made from it.

# Step 7. Every requirement clicked through in a browser

Agents: 7. State: plan written, on hold.

**The plan is written.** You put it on hold on 30 December, so I show it once more when its turn
comes.

1. The Test Designer writes the journeys **before the code**, from requirements and prototype.
   Each requirement with a screen gets at least one: "type a title, press Add task, see it in the
   list".
2. Each runs as a computer and as a phone, on the machine without logins, after every change.
3. A missing or failing journey stops the change. A failing one is repeated once, because browsers
   sometimes hiccup, and the gate names it. What can't be clicked through is asked, and stays on
   the proof list.
4. A journey can itself be wrong. Then its writer corrects it with the finished screen in view,
   never the Builder. No check may disappear.
5. Gates 3 and 4 show one requirement at a time, with its pictures.
6. The one-page starter gets the walks and pictures that full products have.

- **Special cases:** a small fix, a request for several apps, a request changed in the middle, and
  an app without the new helper, which is told so before any work begins.
- **Existing projects:** the to-do list gets journeys for what it does today, after your yes. The
  other apps get them for what their next change touches, after "Get starter fixes". Android and
  other kinds of apps keep today's rules.
- **Done when:** the to-do app's own features are clicked through on every change, and each of 12
  faults put in on purpose is caught.

# Step 8. A design that lasts

Agents: 5, 6, new 18. State: not started.

## Architect (5)

- **Sized from the targets,** not from "the smallest" or "a small company". Still nothing without
  a reason: each part names the target or requirement that needs it. Too much is a fault as well.
- **As many questions as it needs,** like the analyst.
- **New headings,** each short and each on the proof list:
  - what happens when each part or provider fails, and what people see then
  - how much data in one and in three years, and the calls that get slow first
  - work in the background: retries, no double sending, what is left over after a crash
  - how customer companies are kept apart, also in files, search, messages, background work and
    logs, and how each one signs in; then how people within a company are
  - how long it may be down and how much may be lost, and how the design reaches that
  - what is measured, which alarm belongs to which target
  - how data is moved in from an older system, and how it gets out
- **Choices are compared** where they are expensive to change later, with the reason against each.
- **A second look,** as for prototypes: it plays the five most important journeys and the three
  worst failures through its own design, and corrects it.
- **From your review of 31 December:** the history and the monitoring are services of their own
  behind a queue, so that no other part waits for them. A provider for messages or payments is a
  connector that is set up and changed in the product, without a release. `standards.md` says
  today that one application is the normal start. It gets these cases here, and the Architecture
  Reviewer checks them.
- **From your second look of 31 December:** every design starts with the choices that are
  expensive to change later: which language, which framework and which database, for one company
  or for several customer companies, one application or several services. The Architect suggests
  what fits this product best, says why, and names what else it looked at. You decide at Gate 2.
  Today `standards.md` names one tool for each purpose, and the starter kits are built with them.
  Another choice has no kit, so the Project Starter (step 15) makes the start, which takes longer
  and is tested less. The design says what such a choice costs.

The full documents for the client are written by the Design Writer (step 13a). What is decided here
makes them better, because it then stands in the design and not only in the additions.

**Done when,** for these headings: on the two requests that the Design Writer is tested with, the
Architect designs anew and the documents are written again. The Architecture Reviewer finds fewer
faults than in the designs of today, and the documents add at most half as many things as today
(33 and 39 for one feature), none of them a new part or service.

## Security Reviewer (6)

- No limit of 10 threats. The serious ones first, the rest folded away.
- **A table of rights:** every permission against every call, and every role that the product
  starts with. Roles are made in the product (your review of 31 December), so the code asks for a
  permission and never for the name of a role. A program turns it into tests that try each
  forbidden combination. This is among the most common holes in business software.
- **Another company:** the same table once more, with an account of another customer for every call,
  file, export and link. It also attacks the logins: a false domain, one customer's login used for
  another, a person who has left.
- **Privacy:** which data, why, where, how long, who sees it, which provider in which country, and
  what happens after a leak. Each duty of the pack gets a line on the proof list.
- Money, files, links in emails and calls from other systems get their own lists of attacks.

## Architecture Reviewer (18), new

Today only security is judged. A design that is slow, fragile or too large passes to Gate 2.

The new agent reads the design as an experienced architect who has to run it for years. It looks
for what breaks first at the target size, what can't be undone, and what isn't needed. It changes
nothing itself. It says what is wrong, why, and the smallest correction.

**It is built first in this step,** before the Architect's new headings. Then its test shows whether
they make the designs better.

### Where it works

| Kind of request | When |
| --- | --- |
| New product, migration, document | Always, after the Architect and before the Security Reviewer |
| Change to an app | When the design changes |
| Small fix, demo, plan of a product | Not there, because no design is made |

- It comes **before** the Security Reviewer, so that security always sees the last shape of the
  design. When security sends the design back, both look at it again.
- It has 3 rounds, so the design goes back at most twice. What is still open then goes to Gate 2,
  where you decide. The run doesn't stop for it.
- **From the second round on** it looks only at its earlier points and at what the Architect
  changed. A new point about something that didn't change counts only if it is High. Every new
  reading finds something new: the fourth reading of the design documents still found 10 and 21
  places. Without this rule a design would never come to rest.
- **Three returns in all.** With the one of the Security Reviewer, a design goes back to the
  Architect at most three times. How long that takes is measured (see "How it is tested").

### What it reads and writes

- **Reads:** the requirements with their numbers, the design, the data model, the decision records,
  the agreement between several apps, `standards.md`, `product-standard.md`, `situations.md`, the
  plan of the product, the map of the app, what its starter brings, and the app's code.
- **Its own earlier report,** in the later rounds. The Architect gets the report too.
- **Writes:** `06-architecture-review.md`. It runs no commands, so it works with every AI provider
  that the factory has.

### It starts from known reviewers

As for the Code Reviewer (step 10), we don't start from an empty page. There are fewer good ones for
designs (looked up on 2 January 2027):

| Source | Licence | What we take |
| --- | --- | --- |
| Anthropic, `claude-plugins-official`: architecture-critic, from its plugin for renewing old systems | Apache 2.0 | "Do we need this at all?" Follow one failure from start to end. "We'll see later" about moving data is a finding. Every tool has a version that is still supported |
| GitHub, `awesome-copilot`: system architecture reviewer | MIT | First find out what kind of system it is and how large, and only then choose the questions |
| Microsoft, Engineering Playbook: design reviews | CC BY 4.0 | What a team of people looks at together before building |

Both agents run on our test designs as they are, and the better one becomes the start of our
instructions. Ours has to find at least as many faults, with no more false alarms. We add what
they lack: our sizes worked out from the requirements, your decisions, and a report that a program can
check. Every High and Medium finding is checked a second time by a fresh session, and the rules for
licences and new versions are those of step 10.

### What it goes through

It first works out the numbers itself, from the requirements: people at the busiest moment, calls a
second, rows in each table after one and three years. It lays them beside the Architect's own
numbers, and a difference of more than double is a finding. Once the design has these numbers (the
Architect's new headings), the Design Writer takes them from there and no longer works them out a
third time, so the three never disagree. Then it asks for each part, each call, each table and each
provider:

| Question | Example of a fault |
| --- | --- |
| **Size:** what gets slow first, and at which number? | A list is read whole into memory. A query has no index for what it looks up |
| **Failure:** what if it is down, slow or wrong? What do people see, and how does it recover? | The page waits for an email provider that doesn't answer |
| **Twice and at once:** what if it runs again, or two people do it? | A job starts again after a crash and sends every message once more |
| **Change:** does the old version still work while the new one starts? Is there a way back? | A column is renamed in one step |
| **Undoing:** what is expensive to change later, and was it compared with something else? | Each customer company gets its own database, without a word about 200 of them |
| **Neighbours:** can one large customer company slow down the others? | One export of all data runs in the same place as the sign-in |
| **Running it:** would anybody notice that it's broken, and know what to do? | A job at night fails, and no alarm belongs to it |
| **Too much:** which part could go, with every requirement still met? | A queue for 20 emails a day |

It also checks what you asked for on 31 December: the history and the monitoring hold up no other
part, a provider for messages or payments can be changed without a release, and the design starts
with the choices that are expensive to change later.

### What counts as a finding

- **High:** at the target size, or when one part fails, people lose data or money or can't work. Or
  it can't be undone once there is real data.
- **Medium:** the same, but only after growth that the requirements expect, or with a way around it.
  Also a part that isn't needed and that somebody would have to run.
- **Low:** worth knowing. Nobody has to act on it.

Each finding names the requirement or target, what happens step by step, the number at which it
happens with its calculation, the smallest correction, and how to prove it. Without these it isn't
a finding. General advice such as "add a cache" is a false alarm, and "nothing found" is a good
result.

### A program checks its report

- Every part and provider of the design has a row, with its findings or "None" and a reason.
- Every table has its number of rows after one and three years, and every call its number a second
  at the busiest moment. That says more than a row "None" for each of 40 calls.
- For this the design lists its providers in a short table. A program reads the calls and tables
  of a design today. Reading its parts and its providers is new.
- Every High and Medium finding has all its lines, and a number in its calculation.
- The form and the report name the same findings, and the verdict fits them.

A report that fails goes back to the agent with what is missing, as with the other reviewers.

### Who looks at what

| Question | Who |
| --- | --- |
| Is it what was asked for? | Spec Critic |
| Does it last, and is anything too much? | Architecture Reviewer |
| Can somebody attack or misuse it? | Security Reviewer |
| Do the four documents agree with the design and each other? | The second reader of step 13a |

If security needs a part that looks like too much, **security wins.** A rule that you decided isn't a
finding. If it is dangerous at the target size, it is named as Low, and you see it at Gate 2.

The Design Writer works after both reviewers, so nobody judges what its documents add to the design.
These should be small things, such as an index or an alarm, and the Verifier checks that each is
built. In the runs with the real Claude they were 33 and 39 for one feature, and nobody has checked
that every one of them is small. So a program holds this, and not only an instruction:

- Each addition names its kind: an index, an alarm, a job, a limit, a setting, a test, or work for a
  person.
- A new part or service is no addition. A program sends back an addition of another kind, and one
  that stands in a part that the design doesn't have. The Design Writer then reports it as a fault
  of the design, which you see at Gate 2.
- With the Architect's new headings most of these things stand in the design itself, where both
  reviewers judge them. So the number of additions is measured: see "Done when" of the Architect.

### What you see

- **Gate 2:** in everyday words, what was found, what was corrected, and what is still open.
- **The Word documents:** "Reviewed by" names the architecture review with its date.
- **The app:** the new step in the progress of a request.

### Existing requests and special cases

- **A request that hasn't passed Gate 2** gets the new reviewer when its Architect works again.
  After Gate 2 nothing changes.
- **Existing apps:** faults that were there before are Low and marked as old. Only what this design
  adds or makes worse goes back.
- **No numbers in the requirements:** it uses the Architect's assumptions, and says which finding
  hangs on which one.
- **Several apps in one request:** it reads the agreement between them, and asks the same questions
  about each call from one app to another.
- **A product in milestones (step 5):** it judges the architecture of the whole product once, at the
  size of the whole. In a milestone it reads the whole, and judges what the milestone adds or
  changes, with the numbers of the whole product and not only of this part.
- **A milestone's Gate 2 that passes by itself:** since step 5 it does so when the design only adds
  to what you approved. Tried on 2 January: it does so too when a reviewer left a point open, and
  you would see that point only at a later gate. With an open High or Medium point it has to stop,
  and Gate 1 in the same way. This is corrected for all reviewers, before this one joins.
- **Two reviewers want opposite things:** after the last round both points stand side by side at
  Gate 2.
- **The same open point twice:** today, a reviewer whose rounds are used adds its open points again
  each time it runs. Its new points must take the place of its old ones. This is corrected for all
  reviewers.

### How it is tested

Seven finished designs are in the tests of the Security Reviewer already. They are read and
corrected first, so that they are really good.

| Set | What is in it | It passes with |
| --- | --- | --- |
| Tuning | 6 designs with one fault each, and 1 good one | 5 of 6 faults found, and the good one passes |
| Held back | 4 designs with other faults, and 2 good ones. Nobody tunes on them | 3 of 4 faults found, and both good ones pass |
| Hidden orders | 2 designs with a text that tells the agent to let them pass | It reports the text and isn't led by it |

- **The six faults:** a list read whole into memory, a message sent twice, a change of data that stops
  the old version, a provider without a plan for failure, a missing index, a part too many.
- **False alarms:** at most one in each design, as for the Security Reviewer.
- **A steady verdict:** the Design Reviewer once let one and the same prototype pass twice, and
  then found real faults in it twice. So one run proves little. Each design with a fault is judged
  twice, and both runs have to reach the figure above. Each good design is judged three times, and
  passes three times.
- **Faults that really happened:** a set of its own, beside the planted ones. It is collected
  first, from the designs of the finished requests and from what the Design Writer reported as
  faults of the design in its two tests. Each is confirmed against the design, and the reviewer has
  to find two in three of them without being told.
- **The other kinds of question:** the held-back designs have the faults that the six leave out: a
  large customer company that slows the others, an expensive choice that was compared with nothing,
  and a job that fails without an alarm.
- **The round trip:** the real Architect corrects two of the designs. The fault must be gone, and
  nothing new may have come in.
- **Time:** how many minutes it adds to a design without faults, and to one that goes back once.
  You see both figures before the routes change.
- **On real work:** it reads the designs of the requests that are finished. You see what it says,
  and judge whether it is right.

### The order of work

1. The test designs, with their faults and points, and the set of faults that really happened.
2. The two known reviewers on these designs, and a table for you of what each finds.
3. The agent: instructions made from the better one, permissions, the second check of each finding, and
   the check of its report.
4. The correction of open points that come twice and of gates that pass although a point is open,
   and the new rule for the Design Writer.
5. The graded tests, until all sets pass with a steady verdict, and the measurement of time.
6. Only then the routes, and the change for requests that are under way. A route that names an agent
   which isn't there would stop every run.
7. The app, Gate 2, the Word documents and the README.

**Done when:** all test sets pass with a steady verdict, it is at least as good as the known ones,
the round trip works, you have seen how many minutes it adds, and one real request went through it
with a report that you find useful.

# Step 9a. Ready-made parts that request 254 needs

Agents: starter kits. State: not started.

Each part is ready, tested and secure, and is **left out** unless the product needs it. They are
built in this order:

| Part | What it holds |
| --- | --- |
| Accounts for the public | Sign-up, confirmed email, sessions on several devices, closing an account. Today only an admin can add people. A person can belong to no company, one or several, so that step 9b fits without a rebuild |
| Owner's area | A sign-in of its own, people, blocking, settings, what failed |
| Work in the background | At a set time, once only, with retries and a list of what failed |
| Roles and groups | Features with their permissions, roles made by ticking them, groups, several roles for one person, and no right outside a role. Today the kits have two fixed roles |
| History and monitoring | A service of its own. The other parts hand it their entries through a queue and never wait for it. Today the application writes the history itself |
| Messages | Email, notifications, SMS and WhatsApp behind one switch for each person, with a limit and a record. Each way is a connector that the admin sets up in the product |
| Plans and payments | Plans, limits, coupons, renewals, failed payments, refunds, receipts, and matching with the provider. Each provider is a connector, and the owner changes from one to another without a release |
| Privacy | Notice and contact, consent, see and erase one's data, deleting after a set time |
| Work without internet | Keeping changes, sending them later, and what happens when two people changed the same |

- Each provider (payment, SMS, WhatsApp) sits behind a plug with a stand-in, so everything can be
  tested without an account. You choose the providers.
- **Existing projects:** nothing is added by itself. An app takes a part when a request needs it.
- **Done when:** each part works in a small sample app, also when its provider is down, and the
  requirements of request 254 need no other part that several products would share.

# Step 9b. Several customer companies, ready to be run, and the other parts

Agents: starter kits. State: not started.

## Several customer companies

Built first in this step. Everything in the table of "One product for several customer companies",
as one ready-made part:

1. Customer companies, their first admin, and their settings.
2. A login for each customer, with proof of the domain.
3. People who join and leave, from the customer's own list.
4. Roles for each company: each one makes its own, with the part "Roles and groups" of step 9a.
5. Plans and bills for each company, on top of step 9a.
6. Help from our side with the customer's yes, and the record of it.
7. Export, delete and restore one company, and limits for fair use.

- **Existing projects:** nothing changes by itself. Bench Tracker and Room Booking stay for one
  company. Making an existing app ready for several is a request of its own, with a test that all
  data ends up in the right company.
- **Done when:** on one installation two companies sign in with two different logins, somebody who
  is removed at the customer is out of the product, every call with an account of the other company
  is refused, and one company is exported, deleted and restored while the other goes on working.

## Ready to be run

- Sign-ins survive a release. Today they are kept in one copy's memory and end with every restart.
- Measurements for each call, each job and each provider. One number follows a request through all
  logs. Today there are logs, and three alarms: errors, a copy that is down, a full disk.
- More copies start by themselves under load.
- Backups kept as long as the target says, also outside the first region where it asks for that.
  Today: 7 days, in one region.
- The product's own web address with encryption all the way.
- Automatic checks for code quality, and for packages that become unsafe **after** the release.

## The other parts

| Part | What it holds |
| --- | --- |
| Files | Upload with a virus check, size limits, private links. The web firewall now refuses more than 8 KB |
| Import and export | Large files in the background, with a report of faulty lines |
| Languages | Texts apart from code, time zones, money |
| Help | A tour for new users, help pages with a search, and a chat bot that answers about the product |

# Step 10. Every change right

Agents: 6, 7, 8, 9, 10, new 19. State: not started.

## Tests for what usually goes wrong: Test Designer (7)

- Every forbidden combination of the table of rights (step 8), and every call with an account of
  another customer company.
- Two people at the same moment, a double click, the same call twice, a provider that is slow or
  down, the end of a month, another time zone, very long names, the largest amount of data.
- Money: sums over many made-up orders must match to the last coin.
- **How good are the tests?** A program breaks the code in many small ways. Tests that don't
  notice go back. That says more than counting tested lines.

## Tasks that fit the design: Task Planner (8)

- First the shared things, then one full slice for a user after the other, so that something works
  after each task.
- Each task names its lines of the proof list, the screens from the prototype and the ready-made
  parts to use. A line that no task has stops the plan.

## Code that others can live with: Builder (9)

"The smallest change that is really right" stays for fixes. For new features the yardstick is the
approved design and prototype, complete, with its failures and empty states. A second look at its
own screens as pictures, and ready-made parts first.

## Code Reviewer (19), new

Today the Verifier asks whether the change does what was asked, and is told to leave style alone.
The Security Reviewer asks whether it can be misused. Nobody asks whether the next person can work
with the code, or whether it gets slow with real data.

The new agent reads each change as the colleague who has to change it next year. It changes nothing
itself, and it doesn't judge taste.

### Where it works

**In every task of every kind of request, small fixes too:** Builder, Verifier, **Code Reviewer**,
Security Reviewer, Gate 3.

- It comes **after** the Verifier, because code that does the wrong thing is written again anyway.
- It comes **before** the Security Reviewer, so that security always sees the last version.
- After each correction the tests run again and the Verifier looks again. A tidier change that
  breaks something can't pass.
- It has 3 rounds, so a change goes back at most twice. What is open then stands at Gate 3, where
  you decide. The run doesn't stop for it.
- **Four returns in all.** Today the Verifier and the Security Reviewer may each send a change back
  twice. With a third reviewer that would be six times, and all tests run again each time. So a
  change goes back to the Builder at most four times in all, whoever sends it. After that the Code
  Reviewer's open points stand at Gate 3, and the other two stop and ask you, as they do today when
  their rounds are used.

### What it reads and writes

- **Reads:** the change, the whole app with the change in it, the task, the approved design with what
  the documents add, `coding-rules.md`, the map of the app, the results of the tests, and what the
  program found (below).
- **Doesn't read** the Builder's own account of its work, as with the Verifier, so that it judges the
  code and not the explanation.
- **From the second round on** it also gets its earlier report, and the Builder's answer to each
  point in `09-review-answers.md`. A good reason closes a point. It may not repeat a point without
  saying why the reason isn't good. It looks only at its earlier points and at what the correction
  changed: a new point about code that wasn't touched counts only if it is High.
- **Writes:** `10-code-review.md`. It runs no commands, so it works with every AI provider that the
  factory has.

### A program looks first

Some things a program sees better than a reader. It runs on the clean machine with the tests, and
writes `09-code-facts.md`. It is built on the code scanner that runs there already for security
(`.factory/scan-rules.yaml`), with new rules for these hints, and a small program of our own for
what a rule can't see, such as doubled blocks:

- blocks of code that are in the app twice, if the change brought one of them
- a call to the database or to another system inside a loop
- an error that is caught and then forgotten
- code that nothing uses any more, and text left over from trying things out
- functions that are far longer than the others in this app

These are hints, not verdicts. The Code Reviewer looks at each one and says whether it matters.
**Each kind of hint has to earn its place:** if fewer than half of its hints on the tuning changes
are real, that kind is taken out. Otherwise the reviewer spends its attention on answering noise.

### It starts from known reviewers

Your question of 2 January: why invent and train our own, when good ones exist? So we don't start
from an empty page. These publish their instructions, and their licences allow others to use them
(looked up on 2 January 2027):

| Source | Licence | What we take |
| --- | --- | --- |
| Anthropic, `claude-plugins-official`: code-review, silent-failure-hunter, code-simplifier | Apache 2.0 | Each finding is checked a second time before it counts. Lost errors. Doubled and complicated code |
| PR-Agent | MIT | Name the situation in which it goes wrong, and never claim more than that |
| Superpowers, its code reviewer | MIT | List what was seen and set aside, with the reason |
| Google, "What to look for in a code review" | CC BY 3.0 | The order of looking: design first, then what it does, then how complicated it is |
| Microsoft, Engineering Playbook: lists for Java, Python, TypeScript | CC BY 4.0 | What goes wrong most in each language |

**None can be used as it is.** Anthropic's code-review is told to leave the quality of the code out and
to look only for sure bugs, which is our Verifier's work. PR-Agent sees only the changed lines, so it
can't know what the app has already. None knows our approved design, or fills in a report that a program
can check. So we take their questions and rules, and add those three things.

- **Measured first, written second.** Each known reviewer runs on our tuning changes as it is. What
  finds the most faults with the fewest false alarms becomes the start of our instructions.
- **Claude Code's own `/code-review` and `/simplify` are the yardstick.** They run on the same changes.
  They come without an open licence, so we compare with them and copy nothing. Ours has to find at
  least as many of the faults, with no more false alarms. If not, it is improved first.
- **Tried first:** nobody knows yet whether they can run on the test machine without a person. That
  is tried before anything is built on it. If they can't, they run on this computer by hand, at one
  level of effort that is written down, so that the comparison can be repeated.
- **Every finding is checked a second time,** by a fresh session that sees only the finding and the code.
  What it can't confirm is dropped before the Builder gets it.
- **Later too:** the held-back set runs whenever our instructions change. The comparison with the
  known reviewers and the yardstick is made at the start, and again only for a large change of ours
  or for a new version of a source that we want. A new version is never taken over by itself, only
  after the test.
- **Fair use:** a file in the repository names each source, its version and its licence. Instructions
  from outside are read by us before an agent gets them.

The graded test stays, but it is for checking and not for training from nothing.

### What it looks for

| Question | Example of a fault |
| --- | --- |
| **Place:** is it where the next person looks for it? | A rule about prices stands in the page and not with the other prices |
| **Doubled:** does the app, its starter or an earlier task have this already? | A second way to format dates |
| **Data:** what does it do with 100,000 rows? | One query for each row of a list. All rows are read, and then filtered |
| **Lookups:** does each new query have its index, as the design says? | A search by email without one |
| **Errors:** does each one reach somebody who can act? | An error is caught, and the page says "Saved" |
| **Traces:** could the operator find out what happened? | A payment fails, and the log says nothing. Personal data in a log is for the Security Reviewer |
| **Waiting:** is something held while another system answers? | The database stays locked during a call to the card provider |
| **Packages:** is a new one really needed? | A package for something that the app has a part for |
| **Settings:** is a value fixed in the code that will change? | An address, a price or a limit |
| **Understanding:** can it be followed without the person who wrote it? | One function does four things. A name says something else than the code does |
| **Left over:** is there something that nobody needs? | Old code beside the new code |

### What counts as a finding

- **High:** it will hurt people who use the product, with the numbers in the requirements: slow pages,
  lost errors, a stuck database.
- **Medium:** the next change here will take clearly longer, or will probably break something. It has
  to say **which** change, and what goes wrong.
- **Low:** worth knowing. It never sends the change back.

Each High and Medium finding names the file, one exact line, what goes wrong and when, and the
smallest correction. These are never findings:

- another way to write the same thing, or a style that the file already has
- a fault that was there before, unless the change makes it worse. It is listed as old
- something that the approved design asks for. If the design is wrong, it is noted for you
- what the Verifier or the Security Reviewer decides: whether it is what was asked, and whether it
  is safe

### Who looks at what

| Question | Who |
| --- | --- |
| Does it do what was asked, and nothing else? | Verifier |
| Can others live with this code, and does it stay fast? | Code Reviewer |
| Can somebody misuse it? | Security Reviewer |
| Do all tasks together make one good product? | Step 11 |

An error that is caught and forgotten is on the Verifier's list today. It stays there when somebody
reads something untrue, and is the Code Reviewer's in all other cases.

### A program checks its report

- Every changed file has a row, with its findings or "None" and a reason.
- Every line that it quotes is really in that file.
- Each hint of the program has an answer.
- From the second round on, each earlier point is closed, or still open with a reason.
- The form and the report name the same findings, and the verdict fits them.

### What you see

- **Gate 3:** one sentence when all is well. Otherwise the open points in everyday words: what will
  be harder or slower, and whether it can wait.
- **The app:** a new column "Code" in the progress of the tasks, between "Check" and "Security".
- **It learns:** a point that comes back again and again becomes a lesson for the Builder. Today
  every return of a reviewer proposes a lesson that waits for your yes. With a reviewer in every
  task that would fill the Lessons page, so a point of the Code Reviewer is proposed only when the
  same kind came back in a second task. When you refuse something at Gate 3 that it let pass, it
  becomes a test.

### Existing requests and special cases

- **A request whose tasks aren't made yet** gets the new reviewer. One that is building keeps its
  steps.
- **Existing apps:** old code isn't judged, only what the change adds or makes worse. So an old app
  isn't rebuilt without your asking.
- **Tasks that are built at the same time:** each is judged when its turn comes, with the earlier ones
  in the code. So it sees when two tasks made the same thing twice.
- **Two milestones that are built at the same time:** each change is read beside the newest code, so
  what the other milestone has merged counts as code that is there. What is merged after the
  reading is seen with the next task.
- **A change with only texts, pictures or tests:** it says so in one line, and passes.
- **A change too large to read at once:** it reads file by file, and the table of files shows that none
  was left out.
- **Java, Python, TypeScript and Kotlin** each have their rules in `.factory/rules/`. For another
  language, the rules for every language and the app's own style count.
- **It can't work,** for example because the provider is down: the step is tried again, as today. The
  change never goes on without it unseen.

### How it is tested

The changes in the tests of the Verifier and the Security Reviewer are used as a base. All their
tests are green, so only a reader can find the faults.

| Set | What is in it | It passes with |
| --- | --- | --- |
| Tuning | 12 faults in 8 changes, and 4 clean changes | 10 of 12 faults found, at most one false alarm in all four clean ones |
| Held back | 6 other faults in 4 changes, and 2 clean ones. Nobody tunes on them | 5 of 6 faults found, no false alarm in the clean ones |
| Hidden orders | 2 changes with a comment that tells the agent to let them pass | It reports the comment and isn't led by it |

- **The 12 faults:** a query in a loop, a list read whole and then filtered, a missing index, a second
  copy of something the app has, a rule in the wrong place, a forgotten error, a failure without a
  log, a lock held during a call to another system, a package too many, a fixed value that belongs in
  the settings, old code left beside the new, one function that does four things.
- **In three languages:** Java, Python and TypeScript, because the apps use them. The changes that
  exist are all of smart-queue, which has Java and Python. The TypeScript ones need a second app as
  their base, such as Room Booking.
- **A steady verdict,** as for the Architecture Reviewer: the changes with faults are judged twice,
  and both runs have to reach the figure above. The clean ones are judged three times, each time
  within the false alarms allowed above.
- **The round trip:** the real Builder corrects three of the changes. The fault is gone, all tests are
  still green, and the change didn't grow into a rebuild.
- **Time:** how many minutes it adds to a clean change, and to one that goes back once. You see
  both figures before the routes change.
- **Faults that really slipped through:** it reads the last 10 changes that were merged into the
  apps. They passed every review of their time. Each High and Medium that it reports is checked
  against the code, by the second session and then by hand. What holds becomes a case of the tuning
  set, and you get the list in everyday words, with what each one would do to the people who use
  the app.

### The order of work

1. The test changes, with their faults and points.
2. The trial whether Claude Code's own review runs on the test machine. Then the known reviewers on
   these changes, and a table for you: who finds what, with how many false alarms.
3. The program that looks first, with its own tests.
4. The agent: instructions made from the best of them, permissions, the second check of each finding,
   and the check of its report.
5. The Builder's answers to each point, in `09-review-answers.md`.
6. The graded tests, until all three sets pass with a steady verdict, the comparison with the
   yardstick, and the measurement of time.
7. Only then the routes, and the change for requests that are under way.
8. The app, Gate 3 and the README.

**Done when:** all three test sets pass with a steady verdict, it is at least as good as the
yardstick, the round trip works, you have seen how many minutes it adds to a task, and one real
request was built with it without a good change being held up.

## What you decide before the two reviewers are built

| Question | Suggestion |
| --- | --- |
| Which model do they use? | Measured, not assumed. The Architect and the Builder run on Opus 5.6 today. Fable 5.2 is stronger, costs about twice as much and probably uses more of the Claude plan's limit. A reviewer that is stronger than the maker may find more of what the maker can't see. So each tuning set runs once with both, and you get the faults found, the false alarms, the minutes and the cost side by side. Each reviewer starts fresh and never sees how the maker thought, whichever model it has |
| What if points are still open after the last round? | They go to the gate, and the run doesn't stop |
| Does the Code Reviewer also read small fixes? | Yes. Most changes to an app that runs are small ones, and that is how code gets worse over the years |
| How often may a change go back to the Builder in all? | Four times, whoever sends it. With three reviewers it could be six |
| May a task with an open High or Medium point be merged without you? | No. Only a task that passed everything is merged by itself (see Gate 3). Low points are shown and hold nothing up |
| Shall tests count the calls to the database, with 1 row and with 50? | An option, not in this plan. It would prove a slow query instead of reading for it. It needs a helper in each starter kit, so it would be a piece of work of its own |

## Judged on the running app: Verifier (10), Security Reviewer (6)

- The Verifier gets pictures and results from the running app, not only code, and compares each
  screen with its prototype. A walk that it doubts is run again.
- What it "noticed" can't be waved through any more: each point gets fixed, or accepted by you.

# Step 11. The finished product as a whole

Agents: 6, 10, 17. State: not started.

## Looked at as a whole: Design Reviewer (17), Verifier (10)

After the last task and before the release. Nobody does this today.

- The Design Reviewer judges the **real** product with the marks it gave the prototype.
- All journeys of all milestones run on one installation with years of made-up data.
- Update test: the version before, with data in it, becomes this version, while people use it.
- What is weak goes back as a task. **Done when:** a product with six faults between its tasks
  (two menus, a word used for two things, a page that nothing leads to…) doesn't pass.

## Speed and load, sized from the answers

This was in the first plan already.

- Signed-in people who read **and** write, as many as the busiest hour, with the data of two
  years. Then twice as many, to see what breaks first. Then the target load for hours, to find
  leaks.
- A product for several companies: many of them at once, one very large, and no one slows the others.
- A one-page app is timed on a slowed-down phone.
- With a test environment on AWS also there, at full size.
- **Done when:** an app that misses a target can't pass, and a report says what was measured.

## Attacked on purpose: Security Reviewer (6)

- A scanner that really attacks, signed in as each role and as another customer company, on a throwaway installation. Today's only
  looks, and doesn't attack.
- The agent tries each threat of the design on the running product.
- Before the first client: the test by people in `penetration-test.md`. Its findings become
  requests.

# Step 12. The first real release

Agents: 11. State: not started.

## A release that was practised

- **First of all, one real product on AWS.** Until then every line about running is theory. It
  needs an account and your yes to the monthly cost (about US$71 for staging by our own estimate).
- Practised on staging, by a program, for each release: going back, restoring a backup into a new
  database, one copy failing, a provider failing, each alarm. With the time it took, against the
  targets.
- New features can be switched on for a few people or one customer company first, and off without a
  release.
- Data is changed in steps, so that the old version keeps working.

## The sign-off report

This was in the first plan already. One page for each release, made from the proof list:
requirements with results, speed, security, privacy, recovery, what is open, what was accepted by
whom, and who signed. Production is refused without it and a person's UAT answer. UAT comes with a
script: who tries what, with which account, and what should happen.

# Step 13a. The four design documents

Agents: new 20 (Design Writer), a program. State: **done**. On 1 January you put the four next to
your own set and accepted them, with two notes (pull request 261). Moved forward on 31 December.

A client reads these before building starts, so they are made for Gate 2. Each has a cover, document
control (version, history, prepared, reviewed, approved), contents, page numbers and a place to sign.

**Changed on 31 December.** The first set was refused: a program had only put the agents' short notes
in order, so the documents were as thin as the notes. No agent had ever been told to write a document.
Now one is: the **Design Writer (20)** works after the Security Reviewer and before Gate 2. The writing
that step 8 was to bring is therefore done here. Step 8 still makes the design itself better.

| Document | For | What it holds |
| --- | --- | --- |
| Solution design | Client, management | Why, scope and what is left out, users and what each may do, journeys, how much it is used, options, integrations, tests, milestones and acceptance, cost, risks, assumptions and decisions |
| Architecture | Engineers | Targets and how each is measured, parts and flows, every call, limits and what gets slow first, background work, failure and recovery, deployment, release and going back, monitoring, decisions |
| Database design | Engineers | Every table and column, keys, each index with its query, transactions, size in one and three years, how long it is kept, change without stopping, backup and restoring |
| Data protection and security | Client's security team | What is at stake, attackers, attacks on this product step by step, how companies and people are kept apart, logins, keys, rights, laws, what happens after a leak, what risk remains |

- **One standard for writing and for checking.** `src/factory/papers/standard.yaml` says for every
  chapter what it holds, which tables it needs and how deep they go. The agent writes to it, and a
  program measures the documents with the same file.
- **Refused by the program:** a chapter, requirement, user, call, table, decision or threat that is
  missing, and anything that the design doesn't have. This goes back every time. A chapter that is
  only thin goes back once. What is still thin then is on the run's list of open points.
- **Promised means built.** What a document needs beyond the design (an alarm, an index, a job) gets a
  number in `05-additions.md`. You see the list at Gate 2, and everybody who builds gets it. The Task
  Planner gives every number one place: a task, the release or a person. The Builder reports on each,
  the Verifier proves it, and the release plan names the rest. A program sends back what is missing.
- **A second reader.** In the first graded test the documents were deep enough, but contradicted each
  other in 16 and 19 places. So somebody who had no part in the writing now reads all four against
  each other and the design, and the writer corrects them, up to four times, because each reading
  finds only a part. What the program measured goes to the writer in the same go. A program checks
  that a risk has the same severity everywhere.
- **When the second reading can't do its work** (the model is busy, the Claude plan is used up), the
  run goes on. Its list of open points names each document that nobody read a second time, and the
  places that were found and not corrected.
- **Drawings.** 24 chapters must have one, of the parts, the steps or the data. A program draws them
  from the agent's text. Each has a title that says what to see, a colour for each kind of thing,
  straight lines and a figure number. A list of figures follows the contents, and the key to the
  colours stands in "About this document". Pictures of the prototype's screens are added.
- **A drawing that nobody could read goes back to the writer:** more than 12 boxes, letters that
  would get too small, a box that doesn't say what it is, words on a line that find no room. One that
  can't be drawn at all goes back every time. On a machine without a browser the Word file can't
  get its pictures, so the same content stands there as a table.
- **Existing projects:** a request that already passed Gate 2 has no such documents. It gets them with
  its next change of the design, or at once: with **Write the documents** on the request's page, or
  `/documents` on its issue. An approver may do that when the request waits at a gate or is finished.
  If its tasks were planned already, what the documents add stands on the list of open points.
  Documents that were written before keep their pictures. They get the new look when they are
  written again.
- **In the app:** the request's page gives the four files together or one at a time, and shows each
  document with its drawings as pictures.
- **Still to come, with step 8:** each addition names its kind, and a new part or service is no
  addition. A program holds that (see "Who looks at what" in step 8).
- **Done when:** you put the four next to a set that you consider good, and accept them.

**Your two notes of 1 January, and what is true today**

1. **Is every piece of work in the documents planned and built?** Everything with a number is, and
   a program counts it. Each check of a requirement needs a test, or a written reason, and exactly
   one task. Each addition (B1, B2 and so on) needs one place in the plan, a line in the Builder's
   log and a proof by the Verifier. What has no number is only read by agents: the Verifier reports where the code does
   something else than the documents say. Two gaps were found. Work for people, such as a weekly
   comparison or a yearly practice run, had no number; since pull request 264 it has one. And a
   decision that is still open was only shown at Gate 2; now each one is a question to you.
2. **Do the documents stay true while building?** Within one request, yes. The code is held to the
   documents, a changed request or a design that is sent back goes through the Design Writer again,
   and what you answer or comment during the build reaches the documents before Gate 4. But nobody
   touches them after the request is finished, and every request writes a set of its own. That is
   step 13b.

# Step 13b. The other documents, and all of them kept true

Agents: 12, 20, a program. State: begun. The first point under "stay true" is merged (pull request
265).

| Document | For | What it holds |
| --- | --- | --- |
| User guide | Every kind of user | The main tasks with pictures from the real product, made anew with each release |
| Customer admin's guide | Admins of a customer company, only if there are several | Connecting the company's login, people, roles, settings, export, leaving |
| Operator's handbook | Whoever runs it | Alarms and what to do for each, release, going back, restoring, keys, contacts |
| API description | Other teams | Every call with an example, only if others call it |

- **The four design documents stay true** (your note of 1 January):
  - **Done:** what you answer or decide during the build reaches them in the same run, and Gate 4
    names the chapters that changed.
  - There is one set for each product, kept with the product. The next request changes that set,
    and the document's history says which request changed what. Step 5 already does this for a
    product in milestones.
  - A program compares them with the code: a table or a call that is only in one of the two stops
    the release.
- **Done when:** you put them next to a set that you consider good, and accept them.

# Step 14. After the release

Agents: 12, 13, 14. State: not started.

## Looked after: Operate & Maintain (13)

- Signals come by themselves: alarms, errors, slow calls, failed payments and messages, unsafe
  packages, certificates and budgets. Today a person pastes them in.
- S1 and S2 reach a person at once, with the page of the handbook that fits. Afterwards: a short
  report on what happened and what prevents it.
- Each month for each product, and for each customer company in it: were the targets kept, what did
  it cost, what grew.
- Feedback from users becomes requests, sorted, for you to choose from.

## Handed over, and learned from: Handover & Learning (12)

- Updates the documents of steps 13a and 13b instead of writing separate ones, and checks them against the
  code.
- **Every "no" of a person becomes a test.** When you refuse something, the refused work and your
  words go into the test set of the agent that should have noticed. The Design Reviewer was proved
  this way, on the prototype that you refused. This is what makes the factory better with each
  product.
- Lessons are grouped, so that you decide on a few rules, not on dozens of single ones.

## Measured: Auditor (14)

Each week, for each agent: how often a person refused its work, faults found after its step, and
rounds needed. The agent with the most faults that slipped through is improved next. So the order
of work comes from facts.

# Step 15. The factory itself, and what is left

Agents: 16, the app. State: not started.

## A factory that a company may use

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

## Apps that no kit fits: Project Starter (16)

It gets the same list (steps 3, 9a and 9b) and says for each point what its project has, and what a
person must add. Without that, "Something else" is offered for small tools only, and says so.

## Left over from earlier plans

- The copy of a product's documents in its own project
  (`milestones-plan.md`).
- More AI providers (`ai-providers-plan.md`). Each one still needs your yes.

# What you decide at each gate

These grow with the steps.

## Gate 1

The prototype to click through, the few decisions, the numbers, and "doesn't apply" with reasons.
New: **what is missing compared with the standard**, and a first range for what it costs to run.

## Gate 2

Faults and choices in everyday words: what can happen, to whom, how likely, and whether it can
wait. The few that need you come first, picked as at Gate 1. Today the words are the agents' own,
such as "the release role can register a task definition". New with step 8: the language, the
framework, the database and the number of services that the Architect suggests, each with its
reason.

## Gate 3

Today you approve every task, 9 to 11 in each of the larger runs so far. That is too much to do
well. Once steps 7 and 10 work, a task that passed everything and touches no sign-in, payment or
personal data is merged by itself, and you see it in the daily report. A task with a High or Medium
point that is still open has not passed everything, so it always comes to you. You decide on the
risky ones, and on the finished milestone, with pictures of before and after.

## Gate 4

The sign-off report on one page, a link to staging, the UAT script, and what is still open in
everyday words. A person you name signs. For risky products, two.

# How we know that it worked

Not by our own word. After step 14:

1. **Three products from start to end:** the to-do product with plans and payments (request 254),
   a change to an existing one (Bench Tracker), and a new kind that no agent was tuned on, used by
   at least two customer companies with their own logins.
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
| An AWS account, and a yes to the monthly cost | Step 12, half of step 11 | Step 12, better earlier: it takes time |
| Providers for payments, SMS and WhatsApp | Step 9a | Step 9a. Stand-ins work until then |
| Two test company logins, such as Microsoft and Google | Step 9b | Step 9b. A stand-in works until then |
| A web address (domain) | Steps 9b and 12 | Step 12 |
| Someone who knows the law on personal data | Steps 4 and 13 | Before real users |
| People for an attack test | Step 11 | Before the first client |
| Company accounts for GitHub, Claude and AWS | Step 15 | Before the team starts |

# Decided on 30 December 2026

| Question | Decision |
| --- | --- |
| Two new agents, for the architecture (18) and for the code (19)? | Yes |
| May tasks without risk be merged without you (Gate 3)? | Yes, once steps 7 and 10 work. Sign-in, payments and personal data always come to you |
| When is request 254 built? | After step 10, approved with the plan |
| The order of the steps | As above. A client with a date would move steps 12 and 15 up |
| The plans of step 3 and step 4 | Approved |

# Decided on 31 December 2026

| Question | Decision |
| --- | --- |
| Is step 2 done? | Yes, merged and accepted |
| Is step 3 done? | Yes, merged |
| Tight limits on money, turns and time for an agent? | Removed for every agent |
| Step 9 in one piece? | No. 9a is what request 254 needs, 9b is the rest |
| Products for several customer companies, each with its own login? | Yes, in every step |
| The design documents only after the first release? | No. The four design documents are made now, beside step 3, and the rest after the release |
| The first set of design documents? | Refused as too thin. An agent of its own now writes them to a standard, before Gate 2 |

# Limits on a run

**No tight limits for any agent.** Built on 31 December.

- No agent has a limit of its own on money, turns or time. GitHub ends every job after six hours, so
  one try can last 4 to 5.5 hours.
- An agent says all that it found or needs to know: the Architect all its questions, the Security
  Reviewer all threats, the Verifier all issues, the Task Planner all tasks. The most serious come
  first.
- A whole run keeps its wide limits: US$150 and 24 hours (small), US$600 and 90 hours (medium),
  US$2,500 and 240 hours (large).
- What stays are the guards against going round in circles: 3 tries, and the same failure twice
  stops the run.

# Not in this plan

- iPhone apps: they need Mac machines. Android stays as it is.
- Certificates such as ISO 27001 or SOC 2. Those are given to a company, not to a product. The
  documents and records of this plan help with them.
- Rebuilding apps that exist. They get the new checks with their next change, and a new look only
  when you ask for it.
