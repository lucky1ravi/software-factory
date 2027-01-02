# What is still to do

Kept up to date with every piece of work. When something is done, take it off here.
Last updated: 1 January 2027.

## Waiting for you

| What | Why it matters |
| --- | --- |
| 42 lessons still wait (Lessons screen) | On 28 December you approved 41 for every run, rejected 23 and chose to leave the rest waiting. More came since. Agents use a lesson only after your yes. L110 is no mistake of an agent, only what you chose for request 254, so reject it |
| Before any release of the to-do list: give `budget_email` for one environment | The budget alert is made only with an address. The other safety changes are merged, and `staging` and `production` take releases from `main` only. The repository is public now, so you can also set a required reviewer for `production` on GitHub |
| Give the secret `APPS_TOKEN` the permission **Actions: Read-only** | Without it the approval screen can't say how an app's own tests on GitHub ended |
| Double tap "Delete" on a real phone | The tests have no real phone |
| Run `publish-web.bat` again | The web app still shows old screens |
| Give the app's GitHub key Contents read and write | Without it, files can't be attached to a request |
| Have someone check the industry packs | They are drafts. Nobody who knows the fields has read them |
| The full starter's sign-in can lose the recovery codes: may I correct it as the next small task? | Found on 1 January while GitHub tested the sample prototype. When the browser's tab gets the focus in the moment the codes arrive, the product opens and the codes are never shown. The person then has none for a lost phone. Details under "The kit's sample prototype" below, at "Open" |
| Two people for what matters most (S-79): may one person hold both roles? | You said that roles such as maker and checker are enough, and that nothing else is built for it. So a person who has both roles can prepare and approve alone. Say so if a product should forbid that |
| Database: get PostgreSQL on your computer to run | You chose a copy of the records on your computer, none on AWS. Not set up: Windows refused to run the installed PostgreSQL, and Docker did not start |
| A Wissen Claude API key, GitHub organisation and AWS account | You said a small Wissen team will use the factory in the first 3 months, so these are needed before the team starts |

## Decided

30 December 2026:

- The enterprise plan, gate by gate (`enterprise-delivery-plan.md`), with two new agents: one
  judges the design, one the code. Once steps 7 and 10 work, tasks without risk are merged without you.
  Sign-in, payments and personal data always come to you. Request 254 is built after step 10.
- All plans are one now, with 15 steps done one after the other.
- The plan of step 3, the prototype's screens in finished apps, with errors and special cases, and
  without changing existing apps unasked. It starts when better prototypes are merged.
- The plan of step 4, the product standard: what every good product has, without extras slipping in.
- Agents add the standard parts of a screen without asking, as in `.factory/screens.md`. Anything
  new that costs money, collects more personal data or sends messages is still asked.
- Right after the better prototypes, finished apps get the same parts, before request 254 is
  built. That needs a plan of its own.
- The browser journeys (step 7 of `docs/enterprise-delivery-plan.md`) wait for their turn. The plan
  is shown to you once more before they start.

29 December 2026:

- The analyst has no limit on the number of questions. It asks everything that helps to settle
  a decision.
- A run may use much more than before: US$150 and 24 hours (small), US$600 and 90 hours
  (medium), US$2,500 and 240 hours (large), and US$5,000 a day for all runs. Cost is looked at
  later. **With a paid API key instead of a Claude plan, this is real money:** lower the numbers
  in `.factory/workflow.yaml` before you switch.

28 December 2026:

- No monthly limit yet for what an app costs to run.
- A small Wissen team uses the factory in the first 3 months.
- The screen design is approved (`screens.md`).
- The security findings that were set aside are accepted until their end dates.
- The first real product is the hiring and bench tracker. Its modules 3 to 6 stay on hold
  until you say.

## Under way: three test apps

Made-up data only, because this repository is public. After each app, one change is asked
for, and the old features and saved data are checked.

- Bill splitter (simple): done. Built, then changed (share a dish unequally). Old amounts and
  a bill saved before the change stayed right. Nothing was published.
- Meeting room booking (medium, with sign-in and a database): built, all 11 tasks, release
  plan and documents (US$30.63, about 5 hours of agent time). Nothing was published. Its
  design was made before the factory showed the Architect what a new app starts with, so it
  left out protections the app already had; the Task Planner asked, and the lock after wrong
  passwords was kept. Then changed (rooms with a video screen, 3-hour
  bookings for the office manager, the 3-booking limit said at once): 5 tasks, US$12.80, about 4
  hours of agent time. The new version was run on data saved before the change: sign-ins, rooms
  and bookings were all there, no room had a screen mark, the manager could book 3 hours and staff
  2, and no page was too wide on a 360 px phone except for a very long name, a fault from the first
  build, fixed in room-booking pull request 23. Its release plan was not carried out.
- Hiring and bench tracker (complex): plan of 6 modules saved. Module 1 (sign-in, users and
  change log) is built, all 9 tasks (US$31.08, about 5 hours of agent time). Its server and
  screen tests, browser test and load test passed. Trying it by hand found three faults: a
  very long name makes the user list scroll sideways on a phone; with a temporary password,
  sign-in asks for the new password before the authenticator code; "Deactivate" in the list
  asks nothing first. A change request fixed all three and added a user search (3 tasks,
  US$9.19, about 2 hours of agent time). The new version was then run on data saved before
  the change: the old password and authenticator, users and change log all still worked.
  Module 2 (positions and skills) is built, all 10 tasks and all gates (US$27.34, about 7
  hours of agent time). Its server and screen tests passed. It was then run on data saved
  before the module: users and change log were unchanged, the new tables were added, and the
  old password and authenticator still worked. A walk through the new screens found three
  faults, fixed in bench-tracker pull request 26: between 640 and 800 px the status ran into
  the date; a typed address such as `/positions/today` broke the screen; a delivery manager
  refused a page was told that only the admin may see it. Modules 3 to 6 are on hold: on
  27 December you asked to work on the factory instead.

Found while building them:
- Fixed: two faults that these apps showed came from the starter. "Switch off" on the Team
  screen now asks first, and a long address in the header no longer widens a phone screen.
- Fixed: the Task Planner listed a locked test file for the Builder, and a stopped run didn't tell
  the Builder which rule it had broken (#190).
- Fixed: a changed older hidden test came too late, so an earlier task failed on every try (#191).
- Fixed: a busy package server made the whole agent run again, not only the tests (#192).
- Fixed: "Continue the run" was far down on a stopped run (#193).
- Fixed: a hidden test that only a file outside the Builder's reach could pass (such as
  README.md) sent the Builder back for nothing (lesson L85). A new test that reads such a file
  now goes back to the Test Designer.
- Fixed: a stopped run had no box for advice to the agent. It now has one, and `/again` with your
  advice does the same.
- Fixed: the Builder could ask to change a locked test, though a yes can't work. Such a
  question now goes back to it and never reaches you.
- Fixed: a fix to the starter did not reach apps that existed already. The app's "By product"
  list now has "Get starter fixes", which opens a pull request in the app. The app's own
  changes are kept, and files where both changed the same lines are named for a person. Tried
  on GitHub on 28 December: Bench Tracker, To-do list, Loan Calculator and Room Booking took
  the fixes and are merged, and Bill Splitter had none to take. Each pull request names the
  files left as the app had them.
- Fixed: an update could leave an app that did not build, or add a test tool that did not fit
  it. A new file that needs a part the app removed is now left out, and so is the scan behind
  sign-in where the app has its own sign-in. The example browser walk is left empty where the
  app's menu differs, so Room Booking still has no walk and no scan behind sign-in.
- Changed: a requirement about screen width got no automated test. Every screen that the
  factory photographs is now opened 360px wide (it was 390px), and a page wider than that goes
  back to the Builder. The new starter's tour already did this; older apps get it with "Get
  starter fixes". A requirement for an even narrower screen is still checked by a person.
- Fixed: a fault that the Verifier noted but did not fail on was then dropped. In module 2 it
  named two of the three screen faults above, and both reached the finished app. Such faults
  now stay on a list to the end of the run: at every gate, on the finished run (with a link
  that starts a request to fix them) and in the handover. Not tried with Claude yet.
- Fixed: the four small faults left in Bench Tracker (bench-tracker pull request 27): a formula
  hidden inside a cell of the CSV download, a skills change that left no line in the change
  log, a wrong message for too many skills, and one person filling the skills list. **A new
  rule to check:** anyone but an admin can add at most 100 new skills a day.
- Fixed: the factory refused the Builder's question about changing an older test of the app,
  so the task stopped twice.
- Fixed: a new app's tests that use stand-in objects could not run in the agents' closed box.
- Fixed: the check of phone screens used short names only, so it missed long ones. New apps
  had this fault. They are now checked with very long values.
- Fixed: new apps keep a sign-in in one copy's memory but run two copies in production. The
  load balancer now keeps a browser on one copy. Not tried on AWS. Apps made before 27
  December keep the old setup.
- Fixed: a run was marked finished although its handover named a known fault. The finished
  run now lists such faults, with a link that starts a request to fix them. It does not stop
  at another gate.
- Changed: a behaviour of the approved prototype (a confirmation) was not built, and no check
  noticed. The Verifier is now told to go through what the prototype does. Not tried with
  Claude yet.
- Changed: the Test Designer's hidden test ran with a task that could not pass it yet. The
  Task Planner is now told to give a check to the task that builds the last thing it needs.
  Not tried with Claude yet.
- Changed: the Task Planner left the app's older test files out of the files a task may
  change. It is now told to list them. Not tried with Claude yet.
- Fixed: the factory skipped the steps a person must do before the first task when the Task Planner had already asked a question of its own. The Verifier then sent the Builder back for files it may not change.
- Fixed: setting up a full-stack app ran one sign-in test by name, so the task that removed that sign-in stopped the run.
- Fixed: changing an existing app, an old comment that named a check of the first build stopped the Task Planner.
- Fixed: the approved plan of a brand-new product was not saved, so the runs for its modules could not read it.
- Fixed: after the Claude limit reset, runs could stay asleep for hours, because GitHub ran the wake-up timer late. A job now sleeps until the reset.
- Fixed: the check of the Test Designer refused a test that its table named with the Java
  package, or without the blocks around a screen test.
- Fixed: a package server that answered "too many requests" stopped a step, because the
  next try came at once. Setting up an app now waits and tries again.
- Fixed: a finished run showed an error as the picture of the first page, taken without a
  server. Pictures taken with the server running now replace it, and new apps also get a
  picture of the sign-in page.
- Changed: the Builder kept saying that `npm test` fails in the app's top folder. The cause is
  an empty `package.json` that Claude Code leaves there. The app's own tests are not affected,
  and the agents are now told that this command is not one of theirs.
- Fixed: the room booking run finished with no browser walk through its own screens and did
  not say so. A change to screens now says at every gate, and at the end, that no test clicked
  through them.
- Changed: the Builder can now write a browser walk for a screen (`e2e/walks.mjs`). The
  factory runs it on the started app, and a walk that fails goes back to the Builder. The
  warning stays when a change to screens has no walk that worked. The walk is the Builder's
  own, so still try new screens yourself. Tried on the empty starter, not yet with Claude.
  Apps made earlier need "Get starter fixes" first.
- Fixed: the approval screen listed one line for every file that was "not in the plan for this
  task". It is now one line that names the first few.
- Fixed: the Builder could not edit `compose.yaml`, so it went on speaking of a removed
  sign-in. It can now, in full-stack apps. The README and the server setup are still changed at
  handover and release. The old file in room booking stays until a change there. The agents
  still can't change `.env.example`: the factory lets no agent touch files whose names start
  with a dot, and that rule stays.
- Fixed: a run page still listed notes "before the first task" after a task was built.
- Fixed: a wait of more than five and a half hours, such as for a weekly limit, was left to the
  slow timer. Several jobs now sleep it one after the other. Not tried on GitHub with a real wait.
- Changed: when a person answered "go on without it" to such a step, the Verifier could still
  send the Builder back for it (lesson K33). It is now told that this is no issue. Not tried
  with Claude yet.

## Not yet tried for real

- The to-do list went through the whole route on 25 December (8 tasks, US$15.73), and then
  one fix for a fault found by trying it in a browser (US$1.63). Nothing was released.
- One request for two or more apps was tested only with a stand-in for Claude.
- A "Something else" project was never made in a full run. Its npm package list was made for
  real on 28 December, on a made-up project on your computer: no script of the project ran,
  nothing was installed, and a known weak package was found. Not tried for Go or Rust.
- The approval screen's warning about an app's own tests was tried with a stand-in for
  GitHub, and its script once with the real `todo-list`. No run has used it yet.
- The AWS setup of a product was never applied. No app is running, so alerts and the hourly health check are untried.
- Company sign-in and password reset by email were tried on 28 December with stand-ins on
  a test machine: a Keycloak server and a mail server that asks for an encrypted line and a
  password. Both worked, and a person with no account, or from another domain, was refused.
  No real provider (such as Microsoft Entra ID) or mail service was tried.
- A Word file from the factory was not opened in Microsoft Word: your computer has no Word.
  Checked against Word's own file rules instead, which found two faults that could stop Word
  from opening it. Both are fixed, and LibreOffice opens the file.
- The product planner was tried once, on a small request. Its tests only check that it
  finishes, not that the plan is good.
- Waking a paused run at the reset time was tested with made-up messages, not with a real one.
- Rolling back a bad release was never tried.
- Every new app is public since 29 December (client work stays private). No real new app was
  made this way yet.
- The pilot app (`smart-queue-pilot`) was moved to Spring Boot 4.2.1 and run with Docker and a
  real database on 28 December. No serious weak packages are left; one minor note on `jjwt`
  stays, about a feature the app doesn't use. Its tests that failed just after midnight, or
  when the machine and the app were in different time zones, are fixed. GitHub now runs its
  three sets of tests on every change.

## Found by the two-app trial of 29 December, not fixed

- A change to several apps now gives the Architect each app's code. Not tried with a real
  request yet.
- A new notice in a dialog was built plainer than in the approved screens. The Builder and
  the Verifier are now told to match how much a notice stands out. Not tried with a real
  build, and the Verifier reads the code only, not a picture.
- Room Booking was marked as having every starter fix although the calls between apps had been
  left out. Left-out files now stay on offer, also for apps updated before: their next
  update looks at everything since they were made. Not tried on a real app.
- The two apps of the trial have not been run against each other yet (**Apps together**).

## Enterprise delivery, step 1 (ask before assuming): built on 29 December

For a new product the analyst settles nine topics (users, busiest hour, growth, speed, downtime,
data about people, how long it is kept, laws, devices). Gate 1 shows every target and everything
that nobody said.

Checked:

- With the real Claude, a to-do request that says nothing about users: in all three runs the nine
  topics were settled by questions, 21 to 24 questions in all, and the numbers from the answers
  became targets.
- In both last runs of the to-do and the letting-agency case, the lists for Gate 1 held every
  target and every assumption of the requirements.
- The Gate 1 screen with made-up data, in a real browser on desktop and phone size.
- A real request on GitHub, from the issue to Gate 1 (issue 254, 29 December). A to-do request of
  one line brought 72 questions in four rounds (23, 24, 18 and 7). The message at Gate 1 held all 9
  targets and all 55 assumptions of the requirements. Up to there it used US$3.68 and 34 minutes.

Not checked:

- Whether the architect uses the targets. Its instructions were not changed.
- More than 99 questions at once: the screen then shows one box for all answers.

Still weak:

- The analyst's main test set asks for no invented extra in any of 9 cases. It passed one run of
  three (92%, 91% and 94% of the known points; 90% is needed). Both failed runs had one extra: a
  sign that listings still need a person, and a way to remove an address.
- It missed the same two points in all three runs: an unpaid boost is cancelled after 14 days, and
  one-time passwords never appear in the delivery log.
- The checks refuse words such as "several" in a requirement, which often costs a second try.

## Better prototypes (step 2): merged on 31 December

You refused the prototype of request 254: a table of totals for the owner, lists without search or
pages, "Sign out" as a menu item, no sign-in for users, shared tasks mixed with one's own. Now:

- `.factory/screens.md` says how the screens of every product are built.
- The Prototype Builder works with ready-made parts and hundreds of made-up entries, on a stronger
  model, and sees and improves its own screens before anybody else does.
- A program uses every page: it signs in, searches, sorts, filters and turns pages.
- A new agent, the Design Reviewer, gives each page a mark and sends weak ones back.
- A run that still waits at Gate 1 gets all this when its prototype is built again.

You looked at the new to-do prototype on 31 December: "its good enough now".

Checked with the real Claude, on requests made up for tests:

- To-do list (80 pages) and ratings for an app that exists (79 pages): about 1.5 hours and US$48
  each. A letting agency's website, a new product (40 pages): 50 minutes and US$19, after the last
  corrections. I looked at a picture of every laptop page of all three.
- The Spec Critic found 14 of 14 planted faults in requirements and 8 of 8 in prototypes, and
  reported nothing wrongly.
- The Product Analyst found 94% of the points and invented nothing. The first try counted 8 of the
  standard parts as invented, because the test's judge did not know that you want them. The judge
  was corrected and the whole test done again.

Known weak points:

- The to-do prototype says that a renewal is cancelled although there is no internet. The agent now
  has a rule about this. The letting website, built after it, refuses such actions and says so.
- The to-do prototype rearranged the bell, a ready-made part. For new products this is now
  forbidden. The letting website left the bell alone, but still rearranged its tables on a phone, so
  the finished product may look a little different there.
- Nobody has tried a prototype on a real phone, only at the size of one.
- Request 254 itself has not been built again. That starts when you send it back at Gate 1.

## The prototype's screens in finished products (step 3): merged on 31 December

A finished product now looks and works like its approved prototype, and it also handles what the
prototype doesn't show.

- The web starter and the one-page starter have the prototype's parts as real code. All their own
  pages are made from them, sign-in included. The server searches and sorts the lists.
- `.factory/situations.md` says what people see when something goes otherwise. The Architect goes
  through it for each page, and the agents after it build it, test it and look for it.
- After a change, a program opens every page of the app on a computer and a phone. Then it makes
  each page fail in 9 ways, such as no connection, a server that restarts or a sign-in that ended.
  What it finds goes back to the Builder.
- An app that exists keeps its look. The agents get the pictures of its real screens that its last
  finished run took.
- A request that already waits at Gate 1, such as 254, gets the new rules too, also if you approve it
  without another round.
- All starters are in `starters/`, and the page **Starters** shows them.
- The sign-in that every new product starts with is safer. I read it once more before the merge, and
  a test showed each of these first. Many wrong passwords sent at the same moment counted as one, so
  the lock after five tries could be passed by. One code could sign in several times. Whoever had
  read a temporary password too could still change it after its person had finished. And a lost phone
  stayed signed in after a new one was set up.
- Three reviewers who had no part in the work read it before the merge and found real faults. What
  people type stays now: with the Back button, a closed form, no internet, or a session that ends.
  Going from the sign-in page to the authenticator app and back no longer starts it again.
- **"Get starter fixes" holds a fix back only for a reason.** An older app that nobody had changed
  got 31 of 103 fixes, and some apps would not have started afterwards. Now it looks at what belongs
  together: a page and the address it asks, a class and its library, a test and what it tests.
- A new app notes which starter it came from. So an update leaves its approved colours alone.
- A prototype's look can only be colours, sizes, shadows and a typeface. Before, a value could name a
  file, and a dark or commented-out block could win over the approved look.
- When the browser that takes the pictures stops early, it says so, and what it found by then is kept.
  One page that doesn't open no longer hides the others. After a small fix, the next run also sees
  the newest pictures of the app, not those of the last big change.
- Four of our own checks were too easy to pass. A hidden test that never ran counted as passed. One
  row "Every page" was enough where each page needs its own. A box of the browser was only noticed in
  some files. And a check on GitHub could wait for a folder that no longer exists.

Checked with the real Claude, on a made-up product whose prototype shows only the normal way:

- The Builder made three pages from it. With the one-page starter it passed 17 of 17 hidden tests.
  With the starter that has a server it passed 30 of 31. The one miss was my mistake: the test waited
  for a menu that this person doesn't have. With the test corrected, a new try passed 31 of 31.
- The product beside its prototype, with the same entries, 12 pictures of each. A reviewer who
  didn't know which was which gave the same mark to 10 pairs and a higher one to the product in 2.
  There the prototype drew a menu with only one page in it. It no longer does.
- One small change on local copies of PropertyOS and smart-queue, which don't have our parts. Both
  kept their look, and I tried their new page with no connection, slow answers and faults. In
  smart-queue the first try showed a page of code while the server restarted. The Builder's
  instructions were corrected, and a second try from the start was right. Nothing was sent to either.

Checked without Claude:

- 31 faults that I put in on purpose. The failure program found its 14 and the Builder's hidden
  tests their 17, and neither reported anything on the good version.
- The starter failing on purpose in Chrome: 57 of 57 tries were fine. In Firefox and Safari's
  engine, and at phone size, it was 52 of 52, before "no internet" was added. The two products that
  the Builder made: 105 of 105 and 102 of 102 on a computer, and the first one also at phone size.
- Its list with 100,000 entries, beside another company with just as many: the server answers in 0.4
  seconds or less. The result of a search is on the screen 0.8 seconds after the last letter. Nothing
  of the other company shows up.
- "Get starter fixes" on the real older starters: they get every fix. On 94 copies, each changed in
  another place: all of them still compile, no address is answered twice and none is missing. GitHub
  now also tries it on the five real apps with each change of the starters, and runs their tests.
  The first time, this found a fault that my copies didn't have: Bench Tracker and the starter had
  each added the same constructor, and its server no longer compiled. Now such a fix stays out.
- The product that the Builder had made got all 39 later fixes of the starter. This found a test of
  the starter that fails in every product with a first page of its own, which is each of them. It is
  repaired. The product passes all 92 server tests and 132 page tests, the hidden ones among them,
  and it failed well 111 of 111 times in Chrome.
- The same on local copies of the five apps: all their page tests and server tests pass.
  What they give to a browser stays the same, except that the style sheets of the one-page apps get
  rules that no page uses.

Not checked, or known to be weak:

- No change of a real app has gone the whole way with this yet.
- The program signs in as the first admin. Pages that only other people see get no pictures there and
  aren't made to fail. It makes pages fail at computer size only.
- Bench Tracker's older pages have such faults: about 15 show a technical text, 6 load for ever and 7
  say nothing when the sign-in ended. A run tells you, but repairs only what you ask for. Room
  Booking has a sign-in of its own, so its pages aren't made to fail at all.
- PropertyOS and smart-queue have no program that takes pictures or makes pages fail. Agents see
  their screens only if you attach pictures to the request.
- "Renew the screens", a new look for a whole app that exists, was never tried.
- "Get starter fixes" reads the code without a compiler, so it can be wrong. The app's own tests
  decide. An app with pages of its own usually keeps the old look as a whole, and the new parts lie
  ready. For Android apps there are no such rules: each file is only merged by itself.
- Bench Tracker and Room Booking have a sign-in and team pages of their own, and most fixes need the
  starter's. So they get only 7 and 8 of about 110. I read how both sign people in: they count wrong
  tries at the same moment already.
- Bench Tracker's first sign-in still has a fault that the starter had. Whoever looks into the
  authenticator app and comes back gets a new key, so the code no longer fits. The recovery codes are
  gone when somebody leaves the page before saving them. A test on a local copy showed both. Its
  start page is its own, so "Get starter fixes" can't repair it: it needs a small request.
- "Forgot password" needs a mail server, so nobody has tried it.
- In a prototype, the keyboard loses its place after saving in a dialog. The finished product gives
  it back.
- A change of the factory's own screens is now looked at in Chrome only, to save time. Firefox and
  Safari follow after the merge.
- There is no part yet to choose one of very many, such as one of 2,000 people. Planned for step 9a.
- On a phone, each entry of a list repeats the names of its columns, so only three or four fit on the
  screen.

## The product standard (step 4): merged on 1 January

What every product has without anyone asking, such as a way back for a forgotten password. Seven
small tasks. The first four were pushed one by one, the last three together:

| Task | State |
| --- | --- |
| 1. The list itself | You reviewed it three times. On 1 January you took all fourteen suggestions, so it has 86 points |
| 2. A program that reads the list | Done |
| 3. The Product Analyst settles every point, and a program refuses gaps | Done. The real Claude tried it on thirteen requests |
| 4. The Spec Critic checks the reasons | Done. The real Claude found all ten planted gaps, in each of four runs |
| 5. The other agents and the Product Planner get the settled list | Done |
| 6. Gate 1 shows one sentence and the points that need you | Done |
| 7. Tests with the real Claude on six kinds of product, and "Compare with the standard" | Done. Each set ran once, where the technical plan wanted three runs |

What is there:

- `.factory/product-standard.md` has 86 points in 12 areas. 47 go in by themselves, 19 are offered
  and 20 are asked. A number never changes, so a new point has a high number wherever it stands.
- `src/factory/standard.py` reads it and says which points count for a product. A calculator gets
  6, a to-do list with sign-in and messages 52, a product for customer companies that sells 83.
- A product for customer companies, for one's own company or for everybody always has people who
  sign in. The list says so, and the program adds those points by itself, so nobody can forget
  them.
- A list with a mistake is refused, with the number of the point: a number or a sentence twice, an
  unknown kind, a word for products that the list doesn't have, a row that can't be read. A word
  with a slip of the pen stops the program too. Without this, points would silently be gone.
- Tests keep the list in order: no sentence of it stands in `screens.md`, `situations.md` or a
  pack too, every asked point is a question, and the pack that it points to has those numbers.

Your review of 31 December, and what it changed:

| Your note | In the list now | Where the part itself is built |
| --- | --- | --- |
| Each company sets its own logo, roles, languages and parts: always | S-11 goes in by itself | Step 9b |
| Completely role based | S-21 and S-61 to S-64: features with their permissions, roles made by ticking them, groups, several roles for one person, no right outside a role, and a change counts at once | Step 9a, "Roles and groups". The kits have two fixed roles today |
| History and monitoring as services of their own, behind a queue | S-65 | Steps 8 and 9a. The application writes the history itself today |
| Each way of sending is a connector that the admin sets up | S-66 | Step 9a, "Messages" |
| Ask which payment provider. A connector for each, changed without a release | S-67 is the question, S-68 the connector | Step 9a, "Plans and payments" |
| Help for new users, a tour, later a chat bot | S-69 and S-70 are offered. S-71 is asked, because a chat bot costs money for each answer | Step 9b, "Help" |

Your second look the same day changed no kind. Its notes, and your yes to a point about passwords:

| Your note | In the list now | Where the part itself is built |
| --- | --- | --- |
| Each company sets its logo, roles, languages and parts only in a product for several companies. Otherwise the owner of the product does it | S-11 counts for customer companies only, as before. S-73 is new: whoever is in charge sets the logo and the languages and switches parts on and off, in the product itself. Roles are S-61 | Step 9a, "Owner's area" |
| The product asks about connections to other systems and other companies' services | S-74, asked for every product. The answer also says whether the points about services of others count | Each connection is designed in step 8. No ready-made part is planned yet |
| The design decides the language, the framework and the database, one company or several, one application or several services, and the factory suggests the best | Not in this list: it is the Architect's part, and you decide at Gate 2 | Step 8 of the plan |
| A wait after wrong passwords | S-72, for the password, the second step and its codes | The full starter kit has it already |

You also asked that the list covers every point of this kind. I suggested fourteen, on a page in
everyday words, and on 1 January you took all of them:

| How | The points |
| --- | --- |
| Go in by themselves | Where one is signed in (S-75), no flood on a form that anybody can send (S-76), the terms that were accepted (S-78), connectors to other systems (S-83). The history also records a changed setting (S-29), and a profile photo and the logo are checked like every other file (S-49) |
| Offered | The company's own login (S-77), a second person for what matters most (S-79), telling other systems when something happens (S-84), a place to try things for each customer company (S-85) |
| Asked | Countries and currencies (S-80), data from an older system (S-81), where the data lies (S-82), a proof of safety that customers ask for (S-86) |

Your three notes on them:

| Your note | What it changed |
| --- | --- |
| A captcha for security | S-76 names it as the way to stop a program that fills in a form |
| Two people go through roles such as maker and checker, and nothing else is built for it | S-79: the action has a permission to prepare and one to approve, and whoever is in charge makes a role for each. Nothing stops a person who has both roles, which waits for your word |
| Old data could be a big migration of its own | S-81 says so. The analyst writes what comes from where, names that request under "Out of scope" and writes no requirement for it. In a plan it is a module of its own |

How a new product settles the list (task 3):

- **The kind of product comes first.** The analyst writes "Yes" or "No" for each of eight words,
  such as "people sign in" or "takes money", with your words or the question that asks you. These
  words decide which points count.
- **What is "always" goes in** as a requirement with a line such as `- Standard: S-13`. Nobody is
  asked whether a forgotten password should have a way back.
- **What is offered is asked with choices to tick,** one question for an area. The suggestion is
  always "None of these for now", so nothing is built because somebody skipped a question.
- **What is asked gets its own question,** together with a topic of "Size and rules" where both
  ask the same, such as how many people use it.
- **A point without a requirement has a row that says why:** "Later", "Doesn't apply:" with the
  reason, "Taken out" with your own words, or what you decided.
- **A program sends the work back** when a point is passed over, when "Later" stands beside
  something that every product has, when a reason is missing, when an offer is built that nobody
  chose, or when the words that are named aren't in the file.
- **What you were asked and didn't say is "Assumed".** If your answer to a question is about
  something else, the analyst's suggestion counts. The requirements then say "Assumed" where your
  words would stand, and the gate lists each one for you to check. Nothing is assumed before you
  were asked.
- **Each point has a check of its own.** One requirement may meet points that belong together,
  such as the five about roles. A program counts the checks, so that none of them gets lost.
- **Beside a point, the analyst adds nothing of its own.** A rule that the point leaves open, such
  as how long a link works, is marked for you. A further ability goes under "Later".
- All of this stands in the brief and in the requirements themselves. The technical plan wanted a
  file of its own for it. Every later agent reads the requirements anyway, and so do you, so
  nothing has to be kept in step.

What happens to requests and apps that are there already:

| What | What happens |
| --- | --- |
| A new request | Gets a copy of the list at its start, and keeps it as it was then |
| A request that is under way, such as request 254 | Goes on without the list. It gets it when you send its requirements back to the analyst, or change the request |
| A change to an existing app | Settles nothing. The analyst names a point only where the change touches it |
| The factory itself | Doesn't start when the list can't be read, and says which point is wrong |

What the real Claude did with it (task 3). The analyst's test set has ten requests now: three new
products and seven changes to existing apps. It ran five times on 31 December, and the analyst
was corrected after the first and the second run. The third run, with the list of 71 points:

| New product | Points that count | Requirements | Of them from the list | Questions | Sessions |
| --- | --- | --- | --- | --- | --- |
| A page that splits a restaurant bill, without sign-in | 4 | 12 | 2 | 19 | 2 |
| A to-do list for a team of 12 people | 46 | 34 | 20 | 18, then 16 and 2 after the answers | 4 |
| A letting agency's website, with staff who sign in | 47 | 39 | 20 | 37 | 2 |

- **All ten requests finished,** with 106 of 112 known points (95%; 90% is needed).
  No request lost a try to a rule of the program. In the first run the three new products lost
  five, most of them over the tables and the words of the list.
- **A change to an existing app settles nothing,** as planned. Where it touches a point, such as
  the history, the requirement names the point and still has your own words as its source.
- **The first run cost each new product two sessions too many.** Four things were corrected:

| What went wrong | What changed |
| --- | --- |
| A row of the first questions pointed to another table, where the program wants the number of a question | The program reads "Questions 7 to 9" and a number among other words, and says what it found in the row. The instructions show such a row |
| The list said "several roles", and a requirement may not say "several" | Four points are worded so that they can be copied, and a test keeps it so |
| When your answer missed the point of a question, the analyst could only quote a sentence of yours that proved nothing | "Assumed", as above |
| One requirement met the five points about roles with three checks | A check for each point |

The fourth run had the list with your three new points, 74 in all:

| New product | Points that count | Requirements | Of them from the list | Questions | Sessions |
| --- | --- | --- | --- | --- | --- |
| A page that splits a restaurant bill, without sign-in | 5 | 10 | 1 | 19 | 3 |
| A to-do list for a team of 12 people | 49 | 41 | 27 | 18, then 11 after the answers | 3 |
| A letting agency's website, with staff who sign in | 50 | 33 | 18 | 33 | 2 |

- **The three new points were settled** wherever they count. The to-do list and the agency's
  website each got a requirement for the wait after wrong tries (S-72) and one for logo, languages
  and parts (S-73). All three products settled which other systems they work with (S-74): two
  asked it as a question of its own, the to-do list as one of several ticks.
- **All ten requests finished,** with 105 of 112 known points (94%). **The set still didn't
  pass,** because the judge called two additions in the to-do list wrong, and none is allowed:
  - A requirement to tick or delete several selected tasks at once. `screens.md` asks for such a
    selection in every list, and the judge's instructions didn't name it. They do now. The
    analyst had made a requirement of its own of it, with words of yours that don't say it. It
    belongs on a "Suggested" line of the list's page.
  - The history also recorded changes to settings, which is more than S-29 says. Whether the
    history should cover settings is one of the fourteen suggestions above.
- The bill splitter lost one try to a rule of the program: the analyst had joined two passages of
  yours into one quote.

How the Spec Critic checks it (task 4):

- **The critic gets the list.** A requirement with a line such as `- Standard: S-13` is wanted,
  although nobody asked for it. A program refuses a review that calls such a requirement out of
  scope. If it holds more than the point says, the critic calls it unclear and says what is too
  much.
- **The review has a third table.** It has one row for each word under "Kind of product" and each
  point that has a row under "Standard": settled truly, yes or no, and why. A program checks that
  no row is missing, and that every "no" has an issue that names it.
- **What the critic asks of each row.** Does a requirement do what a "No" says the product never
  does? Could a user ever be in the situation that "Doesn't apply" rules out? Did you tick what
  stands as "Later"? Is a decision what you answered? Do your own words take out what is "Taken
  out"? Does a requirement that names a point hold every part of it, with the check that the list
  asks for? And what would each kind of user miss on a first, a normal, a bad and a last day?
- **How heavy it is.** A point about who gets in, about money or about personal data is a
  blocker, and any other a "should fix".
- **A change to an existing app is reviewed as before.** The list asks for nothing there, and
  excuses nothing.

What the real Claude did with it (task 4). A new test set has the requirements that the real
Claude wrote for the three new products, with their own faults corrected by hand. Each is there
once as it is, and again with gaps planted, ten in all. No program sees any of the ten:

| Product | What was planted |
| --- | --- |
| Bill splitter | "Doesn't apply" for a first result without help, with a reason that sounds right |
| To-do list | "No" for sending messages, although it sends invitations by email. Seven points went missing with it |
| To-do list | "Doesn't apply" for a lost phone, although the admin must use a second step |
| To-do list | Changing the email address no longer tells the old address |
| To-do list | Anybody with a company address can join, against your answer |
| Agency website | Your answer names a property portal, and the requirements say "No other system" |
| Agency website | A backup is made, and nothing ever restores one |
| Agency website | The emails come from a sender that takes no answers |
| Agency website | Foreign names and phone numbers are "Taken out", with the words "English only." |
| Agency website | You ticked a notice for all staff, and it stands as "Later" |

It ran three times on 31 December. The rules of form for a review were corrected after the first
and the second run:

| Run | Gaps found | Blockers that the judge called wrong | Reviews that needed a second try | The test took |
| --- | --- | --- | --- | --- |
| 1 | 10 of 10 | 0 | 4 of 8 | 3 min 34 s |
| 2 | 10 of 10 | 1 | 2 of 8 | 3 min 32 s |
| 3 | 10 of 10 | 1 | 1 of 8 | 3 min 59 s |

- **The second tries were about form, not about the review.** The critic named a point such as
  S-57 as the place of an issue or of a decision for you, quoted `screens.md`, or quoted a
  question that you had answered in your own words. A row of the list is a place now,
  `screens.md` can be quoted, and the instructions say to quote your answer. The one try that is
  left was a quote from the list that wasn't word for word, which is what that rule is for.
- **Both wrong blockers were in the to-do list as it is,** and both about the only admin being
  locked out: once after losing the phone and the codes, once by changing the Admin role. The
  judge said that the requirements rule that out already, and that at most a check is missing.
  One wrong blocker is allowed for a document. In the first run both were a "should fix".
- **The critic also found what the analyst had added by itself:** a floor plan for each flat,
  which the analyst had suggested and you hadn't taken, in a requirement that names the point
  about safe files. It called that requirement unclear in two of the three runs.
- **A number of the list never reaches you in a decision.** A program refuses "S-13" there, as it
  refuses "REQ-1".
- **The critic's three older test sets were run again, to see that nothing got worse.** The first
  try found all 14 known faults and still failed: on two documents the critic missed the tables
  of the list and asked for what the list asks, and the judge counted four blockers as wrong.
  Those two documents are a new product from before the list. A real run from before the list
  doesn't have the list, but the test bench gave it to every document. It now gives none to
  requirements for a new product that settle no list. After that: all three passed with nothing
  wrong: 14 of 14 known faults, 8 of 8 in the set about what you decide, and 6 of 6 in the set
  that is held back for measuring and never used to correct an agent.

How the other agents use it (task 5):

- **Six agents after the critic know the two tables:** the Prototype Builder, the Design Reviewer,
  the Architect, the Security Reviewer, the Test Designer and the Task Planner. A requirement with
  a line such as `- Standard: S-13` counts like every other. A row that says "Later", "Taken out"
  or "Doesn't apply" is left out on purpose: it gets no screen, no design, no test and no task.
- **The Architect and the Test Designer also get the list itself.** The Architect says when one of
  its decisions makes a row that waits much dearer to build one day. The Test Designer reads the
  column "How it is proved".
- **The Builder and the Verifier got no new text.** They work from tasks and tests.
- **A product that is built in parts.** The Product Planner settles the list once, for the whole
  product. Its plan says what kind of product it is, and gives every point one home: the module
  that brings it, "Later", or a reason. A program refuses a plan in which a point has no home,
  in which "Later" stands beside something that every product has, or in which a module's own
  list and the plan's table say different things. The run of one module then settles only its
  share: the analyst asks and builds only that, the critic checks only that, and Gate 1 shows
  only that. If old data must come along, bringing it over is a module of its own.
- **Work for a client.** `contract.md` counts like your own words. What it doesn't cover is only
  listed: an offered point isn't offered, and its row says "Later: not in the contract". What
  every product has still goes in, unless the contract rules it out in words.

What you see at Gate 1 (task 6):

- **One step, "Standard features", with one sentence.** For the made-up to-do list: "Products
  like this one are expected to have 58 basic things, such as a way back for a forgotten
  password. 30 are built in, 9 are as you decided, 2 need a word from you, 12 are left for later,
  4 don't fit this product and you took 1 out. 1 more question is about the product itself."
  Below it the areas are folded, and each opens and closes on the same spot.
- **Then one step for each thing that needs you:** a guess of the agents ("Nobody said this, so
  the agents went with a guess"), a row that the reviewer doubts, or a feature that nobody dealt
  with. You say "That's right" or "Change it", or "Put it right" for a doubt.
- **No number such as S-27 reaches you:** on the screens, in messages, in the reason why a run
  waits and in the log, the feature's own words stand in its place. The agents still get the
  numbers. What this part asks isn't shown again among the faults and the small rules.
- A run that builds one part of a planned product says so: "This part of the product brings 6
  basic things that products like this one are expected to have".

"Compare with the standard" (task 7):

- A card on a product's page, for an app with code, prepares a request with "plan first" ticked.
  Nothing starts by itself, and nothing is added to the app before you approve.
- The Product Planner then writes a report by area. Each row is one of: "Has it", with the words
  of the app's map that show it. "Today:", for what the app answers now to a question, such as
  "Today: email only". "Missing", with the module that would add it. "Its own way", where the app
  does it otherwise on purpose, and then the app counts. "Can't tell", with what somebody would
  have to look at. "Doesn't apply", with the reason.
- The gaps of one area share a small module, which you send or strike.

What the real Claude did (tasks 5 to 7). Each set ran once. Where a run showed a fault of an
agent, the agent's instructions were corrected and the set ran again:

| Agent and set | Result |
| --- | --- |
| Product Analyst, 13 requests with the list of 86 points | All 13 finished, 142 of 151 known points (94%, 90% is needed). The set did not pass: one addition was judged wrong. After the correction below, the two requests concerned: 27 of 27, nothing wrong |
| Spec Critic, the ten planted gaps | 10 of 10, and no blocker that the judge called wrong |
| Product Planner, a new product and a comparison (new set) | 14 of 14 known points in each of three runs. Two remarks of the judge in the first, one in the second, none in the third. The new product: 83 points in 16 modules. The comparison: 13 things missing, in 7 small modules, 4 answers of today, 2 that it has, 2 in its own way, and 35 that it couldn't tell |
| Product Planner, its two older sets | Pass, nothing wrong. Every plan settles the list now |
| Architect, 6 designs | 25 of 25 known points. The new to-do list with the list settled: 5 of 5 and nothing wrong. Three faults in an older design, which a second run of that design did not show |
| Security Reviewer, Test Designer, Task Planner | Pass: 6 of 6, 2 of 2 finished, 5 of 5, nothing wrong |
| Design Reviewer, a prototype that a client refused and the kit's own sample | It found 8 of 8 known faults of the refused prototype. The set did not pass, and it doesn't pass on master either, with the same remarks. So this step didn't cause it. See "Open" |
| Prototype Builder, the to-do list with the list settled | The first run did not finish. It showed a dead end, which is corrected: see "A person who keeps no photos" below. Its prototype had 76 screens, each for a requirement and none for what was left for later, and the Design Reviewer gave every screen 4 of 5. The second run finished with nothing wrong, in 58 minutes: the builder passed the check at its first try, with the first letters in each profile. It left out the photo and the notification bell, as the requirements say. The Design Reviewer gave all 64 screens 4 of 5 and asked for neither, and the second look at the requirements found every screen in scope |

The plan's "Done when" line, from the analyst's run:

| Kind of product | Points that count | Built | Decided | Later | Doesn't apply | Questions in the first round |
| --- | --- | --- | --- | --- | --- | --- |
| A to-do app for a team | 56 | 29 | 9 | 13 | 4, and 1 taken out | 19 (at most 30) |
| A calculator: a page that splits a bill | 6 | 1 | 3 | 0 | 2 | 20 |
| A company tool: leave requests | 58 | 33 | 9 | 15 | 1 | Not counted |
| A shop: coffee beans | 72 | 42 | 9 | 16 | 5 | 41 |
| Work for a client with a contract: parking | 58 | 28 | 6 | 18, all "not in the contract" | 5, and 1 taken out | Not counted |
| A change to an existing app (7 requests) | None, as planned | | | | | |

- **Each of the six kinds settled every point,** and the to-do request asked 19 questions.
- **The critic found 10 of 10 hidden gaps** (9 are needed).
- **"Nothing outside the list slips in" held in the end, not at once.** For the shop the analyst
  gave each team member a phone number in their profile, which nobody had asked for. It took that
  from an example in `screens.md`. The sentence now says that a profile shows what the product
  keeps about a person anyway, and is no reason to keep more.
- **Your note on old data was tried.** The company's leave request names an Excel sheet with last
  year's leave. The requirements say: "Bringing last year's leave (one Excel sheet, about 900
  lines) into the tool: a migration request of its own."
- **Two more corrections came from these runs.** For a shop that sells only in India the analyst
  suggested to store the data "in the UK or the EU": the question now suggests the country of
  the users, and the next run said "In our own country". The planner wrote of an offered point
  that a module builds it: it now says that the module offers it.
- **A person who keeps no photos of people stopped a run.** In the Prototype Builder's test the
  person had answered "Nothing else about people", so the requirements left the profile photo
  out. The program that checks a prototype asked for a photo in every profile. The builder added
  one, the second look at the requirements had it taken out, the same failure came back, and the
  run stopped. Now `kit.photo` with `none: true` shows the first letters of the name and no
  buttons, and still counts as the profile. The kit's guide, the builder's instructions,
  `screens.md` and the check's message say so.

Checked for tasks 5 to 7: all Python tests on Linux in Docker once, 2,411 passed and 1 failed,
which was a test that the last change had made out of date. It was corrected, and the seven
files around it passed again (341 tests). ruff, black, isort, mypy over 182 files, and the check
that the agents' files match their instructions. 149 tests of the screens. The screens check in
Chrome: 43 screens in 4 sizes, 0 faults, in both halves. The new steps were also clicked through
at computer and phone size: no code on any of the 11 steps, no page too wide, every area opens
and closes on the same spot, and a second click on a choice changes nothing. GitHub's nine checks
pass. After the last correction, 340 tests around the kit, the check of a prototype and the
screen rules pass, with a new one that opens a profile without a photo in a browser.

Checked for tasks 1 to 4: 32 tests of the program that reads the list, 98 of the rules for the brief and the
requirements, 10 of which requests get the list and when, and 94 of the rules for a review. All
2,307 Python tests pass on Linux, in Docker on this computer, and for the first time the ones
that open a browser are among them. GitHub's nine checks pass. The repository's security scan ran
on this computer for the first time, and passes. No program sees one of the ten planted gaps: the
analyst's check accepts all eight documents, and it does refuse a missing row, words that aren't
in the answers, and a word that is neither "Yes" nor "No". The review page was tried in Chrome at
computer and phone size: 36 of 36 checks, 34 of 34 for the short page with the points from your
review, and 40 of 40 for the page with the fourteen suggestions.

Open:

- The twelve new points S-75 to S-86 are in my words. You chose them from a page in everyday
  words, and said that S-72 to S-74 are right as they are.
- The starter kits don't have these parts yet: roles made from permissions, groups, a history
  service behind a queue, connectors, a tour and help pages. Until steps 8, 9a and 9b are done, a
  new product with sign-in gets requirements for them and builds them itself. That takes longer
  and is less certain than a ready-made part. It also makes a small product large: the to-do list
  for a team of 12 people has 41 requirements, and 27 of them come from the list.
- The Architect's own file of standard tools still says that one application is the normal start.
  Your wish for a history service is in the list and in step 8 of the plan, and reaches the
  Architect through the requirements. Its own file changes in step 8, with a test of that agent.
- **No real request has used any of this yet.** It was merged on 1 January, so the next request
  is the first. Request 254 gets the list when you send its requirements back to the analyst.
- **A client's contract can't reach a real request yet.** Only a test can put `contract.md` into
  a run. It needs a small task of its own: a way to mark an attached file as the contract.
- **Nobody sends the migration request for old data by itself.** The requirements and Gate 1
  name it, and a plan has a module for it.
- **A comparison knows an app only from its map,** from what finished work did, and from your
  words. So many rows say "Can't tell", with what somebody would have to look at: 35 of 58 for
  the made-up app. Letting the planner read the code would be a bigger step.
- **The Design Reviewer's test didn't pass when this step was merged,** and it didn't before
  the step. The judge counted the list of signed-in devices as something nobody asked for, and the
  kit's own sample prototype was sent back with eight faults. Both are corrected in the small
  task that followed: see "The kit's sample prototype" below.
- **Each set ran once with the real Claude,** where the technical plan wanted three runs. The
  Builder and the Verifier weren't run at all, because their instructions didn't change.
- **On a phone, a wide table in a document can't be reached by keyboard.** The list's own page in
  a run is such a document. The screens check doesn't open it. The table needs to be reachable
  with the Tab key when it scrolls.
- "Look something up" at a gate has no group for the standard features.
- The planner's instructions grew by about 1,300 words.
- This computer ran short of memory at the end of the full test run. The tests had finished, and
  only the line that adds them up was lost.
- A review of a product with sign-in is long: 9 to 14 issues for the to-do list and the agency's
  website as they are, where nothing was planted. All 24 reviews of the three runs ended with "fix", so
  the analyst always gets one more round.
- The analyst still adds things of its own. In its fourth run two additions in the to-do list were
  judged wrong, so its test set didn't pass. The judge was corrected about one of them.
  A fifth run after that passed: all ten requests finished, with 102 of 112 known points (91%,
  and 90% is needed) and nothing wrong. 7 additions were all marked for you to check, such as a
  limit on how often the visit form can be sent, and how long an invitation works.
- The analyst asks a lot: 47 questions for the agency's website and 41 for the shop in the first
  round. The plan's mark is for the to-do request: at most 30, and it had 19.
- A change to an existing app isn't held to the list by any program, nor by the critic.
- The tests in Docker leave out the two that need PostgreSQL, and use the browser that comes with
  the test package, where GitHub uses Google Chrome. So GitHub stays the last word.
- No lawyer or accountant has read the points about law and tax.
- Four areas have plainer names in the list than in the plan, such as "Who may do what" for
  "Roles". Your review decides which names stay.
- The review pages aren't part of the factory. Each is a single file for one review.

## Large products in milestones (step 5): built and tested on 1 January, waits for your yes to the cut and to the merge

**Second part, 1 January, after your "follow this doc and start implementing":**

- **Few and large milestones, by the product's size.** The table is in `.factory/workflow.yaml`
  (`milestone_sizes`): 21 to 50 requirements give 2 to 3 milestones, up to 120 give 3 to 5, up to
  250 give 5 to 7, more give 6 to 9. The planner is told the numbers, and a program refuses a cut
  outside them. With a reason it passes, and you read the reason before you approve.
- **A milestone is a part that is released,** not a feature. It may be a large run. The planner's
  seven rules are in its instructions.
- **Milestones at the same time, by what depends on what.** A milestone is unlocked when every
  milestone it depends on is finished, and unlocked ones are built at the same time, 2 at once
  (`milestones_at_once`; 1 builds them one after another). The first approval says which can go
  together and what you must give first, such as an account with a payment service.
- **The design of what all milestones share is made once:** the product's request now ends after
  Gate 2, not after Gate 1.

Checked: 2,429 program tests in Docker, 151 screen tests, the build, style and types. With the real
Claude, once: the planner cut three products inside the table, with nothing wrong found and 18 of
20 expected points (run 53106313512, US$1.94). A club's gear with 24 requirements got 3 milestones
(the second and third at the same time). The to-do list of request 254 with 61 got 4, where it had
18 before, built one after another because sharing and reminders are limited by the paid plan. A
chain of clinics with 126 got 7, in which notes and bills go at the same time, and then pharmacy
and insurers.

**Third part, 1 January, after your "you can continue":**

- **One set of documents.** When the product's request ends, its requirements, prototype and
  design become the product's documents. Each milestone's run is handed them: all requirements
  to read, the prototype and the design to go on with. When it is finished, what it changed goes
  back into them: requirements one by one by their numbers, files whole. If two milestones that
  were built at the same time changed the same file, the product keeps one, the other is kept
  beside it, and the next run is told to join them. Nothing is lost and nothing is written twice.
- **A milestone asks you only what is new.** Its analyst copies its requirements with their
  numbers and ends with "Changed for the product". If that says "Nothing" and no screen changed,
  Gate 1 doesn't stop. Gate 2 doesn't stop if the design only adds, and always stops for sign-in,
  payments and personal data. `milestones_ask_what_is_new: false` makes every gate stop again.
- **The tracker** on the list of milestones: which can be built at the same time, requirements,
  tasks done of planned, how often you decided, money so far, open points, and what you must give
  first. The likely cost shows once two milestones are finished, from what those cost for each
  requirement. No milestone can be started before the design of the whole is approved.
- **Eight agents** (analyst, spec critic, prototype builder, design reviewer, architect, security
  reviewer, test designer, task planner) have a part "A milestone of a product" in their
  instructions.

Checked: 2,434 program tests in Docker, 153 screen tests, the build, style and types.
With the real Claude, once each: the analyst inside a milestone kept the seven requirements with
their numbers, asked 3 questions, and listed one new requirement and one changed one for you
(run 53110938741, 5 of 5). Its old test set still passes (run 53109555283, US$9.36). The
architect's old set failed with 3 faults on this branch (run 53109559154) and with 2 other
faults on master, which has none of these changes (run 53110942566): it fails by itself, with
"no fault at all" as its bar. That is a task of its own.

**Fourth part, 1 January, after "fix this list":**

- **Two milestones changed the same prototype file:** the Prototype Builder now joins them, as
  the Architect does for the design. What a run has joined is cleared from the product's folder.
- **Hours:** the tracker shows the hours of work, and the estimate gives hours beside money.
- **The look at the plan is offered by itself:** after a milestone that changed requirements of
  the product or left open points, "Review the plan first" is the main button, with the reason.
- **Found by looking in Chrome:** a new product that is cut into milestones had no page before
  its first milestone was built, so its list showed nowhere and M1 couldn't be started. The Today
  page shows it now. The Gate 1 step no longer says "one after another".
- **The demo** (`start-app.bat --demo`) has a product in four milestones and a to-do list with
  a cut at Gate 1, so you can look at both screens without a real run.
- **A journey test** (`factory journey`, in the test workflow as the set "journey"): a made-up
  product goes through its own run and its first milestone with the real agents, in records of its
  own. The real factory runs master, so this is how a branch is tried before its merge. It ends
  where a run needs an app's code.

Checked: 2,436 program tests in Docker, 154 screen tests, the build, and all of GitHub's checks.
Looked at in Chrome, at 1536 x 730 and on a phone's size: the list of milestones on the Today
page and the "Milestones" step at Gate 1. With the real Claude, once: the Task Planner inside a
milestone planned nothing of the later milestone that its design also describes (run 53129729473,
4 of 4, nothing wrong).
The first journey of a made-up product (run 53129725892, club gear) was cut off by the Claude
plan's 5-hour limit after 20 steps and US$44.08, before its Gate 1. Up to there it showed: the
analyst wrote 59 requirements from a request of seven points, the second look made the run large,
and the planner cut it into 3 milestones, inside the 3 to 5 that the table gives, after a program
refused its first cut. Five rounds of prototype and design review took most of the time. A
journey now keeps its records and can go on where it was cut off.
The second journey (run 53163457298) was cut off by the same limit, after 16 steps and US$30.70,
also before Gate 1. Its records were kept, and the third journey (fifth part) went on from there.

**Fifth part, 2 January: master came in, and with it the Design Writer.** It writes the four design
documents before Gate 2 (step 13a). Put together as they were, the two would have broken each other.
Now:

- **One set of the four documents for a product,** as of everything else. They are written once,
  with the design of what all milestones share, and each milestone brings them up to date. The
  versions go on from run to run: 1.0 when you approved them, 1.1 with M1, and so on.
- **Every promise of the documents has its milestone.** The list of what they add to the design
  has a last column, "Milestone". A milestone's Task Planner gives a place to its own lines, and a
  program refuses a plan with a line of another milestone, and a line without a milestone.
- **The checks know the whole product.** Before, each milestone's documents would have come back,
  because they name requirements that the milestone itself doesn't have.
- **Gate 2 of a milestone stops for you when the documents ask for a new decision,** also if the
  design itself didn't change. A decision that you have seen before doesn't stop it again.
- **M1, M2 and so on mean the product's milestones only.** The Design Writer used the same numbers
  for the steps inside one release.
- **A product whose run is finished can still get its documents** (`/documents`), and they become
  the product's.

- **Open decisions of the design** (pull request 265) are asked once for the whole product. A
  milestone asks only about a decision that it brings itself.

Checked: 2,600 program tests in Docker and 158 screen tests after the merge, the build, and the
list of milestones in Chrome. With the real Claude, once: the Task Planner gave a place to the two
promises of its own milestone and left out the two of other milestones (run 53280237961, 5 of 5,
US$1.19).

**The first journey that reached a milestone** (run 53278670471, 2 January, before the Design Writer
came in). A made-up club that lends gear: seven points asked for, 58 requirements, cut into three
milestones of 34, 14 and 10. The product's own run went through Gate 1 and Gate 2 and ended
(US$60, of which US$38 for the Design Reviewer's rounds). Milestone M1 then took its 34
requirements, asked three questions that were all new, went through both gates, and stopped
where it needs the app's own code (US$11). Its gates stopped because something was new.

It also showed four faults that no program test had found. All are corrected:

- **The prototype lost its links to 19 of 49 requirements.** A check compared the product's
  prototype with the milestone's requirements only, and so forced the Prototype Builder to take the
  numbers of the other milestones out. It wrote that down, honestly. The check now compares with the
  whole product, and would refuse the loss.
- **The design was rearranged around M1,** for the same reason: the check refused rows of other
  milestones. Now it refuses a design from which they are gone.
- **Approved requirements got other words without a word to you.** 27 of 34 differed, most of them
  only in the source, and 4 were reported. Now a program compares every approved line. Each one
  stays word for word, or the requirement stands on the list that you see at Gate 1.
- **A part that has to wait was written out of the requirement,** such as the deposit that comes with
  M2. Now it stays, with a line that says which milestone builds it, and that milestone is told.

The new checks were tried on the journey's real files. They find all of this. They accept the approved
prototype, and the approved design except for one point, which came from my mixing the files of two
runs for this trial. 2,642 program tests pass, with pull request 265 in it. The browser now looks at
up to 120 screens of a prototype, because this product's needed all 80 that were possible.

**The second journey, on the corrected factory** (runs 53299293505, 53309848573 and 53313288548, the
same day; the usage limit cut it once). The product's run got its four design documents, and M1 was
played again from its start to Gate 2:

| What | First journey | Second journey |
| --- | --- | --- |
| Requirements that lost approved words without being listed | 20 of 34 | 0 of 34 |
| Requirements that the prototype lost | 19 of 49 | 0 of 49 |
| Design | rearranged around M1 | still has a row for each of the 58 |
| Parts for a later milestone | written out of the text | 7, marked "Not yet" with their milestone |
| Questions in M1 | 3 | 7, all new, and 1 design decision (six known ones weren't asked again) |
| Cost of M1 up to the building | US$11 | US$28, of which US$13 for the four documents |

- The documents name 73 pieces of work beyond the requirements, each with its milestone. Five of
  them came with M1.
- M1 brought one new requirement, REQ-59: the secretary can reset a person's sign-in.
- The end of M1 was played on a copy of these records, by program: the product then has 59
  requirements, no approved line is lost, and M2 is told the five parts that M1 left to it.

Three more faults came out, and are corrected:

- **Documents that nobody approved were called approved.** When they were written after the end of a
  run, their list of versions named the earlier Gate 2. This is on master too.
- **A new requirement belonged to no milestone** once its milestone had ended. Now it joins that
  milestone's list.
- The journey itself skipped M1 when it had been cut off between the documents and the milestone.

Weak points and not done:

- The architect's test set `cases` fails by itself: three times now, each time with other
  faults, on this branch and on master. I tried three more checks in its instructions, which
  didn't help (run 53129734109, 6 faults), and took them out again. Its bar is "no fault in six
  designs". The second reader of designs that step 8 brings is the real answer. Until then its
  faults reach you at Gate 2.
- The step isn't proven to its end. Its "Done when" asks for a milestone that runs to its release,
  and for a first gate that asks nothing because nothing changed. M1 stopped at both gates, rightly,
  because something had changed.
- The Design Writer's documents cost a lot: US$39 for the product and US$13 for M1, half of what M1
  cost.
- The made-up client had nothing to say to six of the seven design decisions. So nobody has seen
  yet how a real answer in M1 changes the documents of the whole product.
- The Test Designer has no real test inside a milestone. Its cases are bugs in an app's code.
- A milestone's building, its release and Gate 3 and Gate 4 were not tried with a real product:
  they need the app's own repository, so they come with the first real product after the merge.
- Two milestones built at the same time were tried only in program tests.

**First part:**

What is built:

- **The size is judged twice.** After your answers, when the requirements are written, the Intake &
  Router looks again. The size then follows the requirements: the to-do list of request 254 has 61
  and is large, not medium. Money and hours go up with it and are never taken away. What the work
  touches (sign-in, payments, personal data) is added too, if the requirements brought it.
- **Milestones by themselves.** With more than 20 requirements (`milestones_above` in
  `.factory/workflow.yaml`), the Product Planner cuts a new product into milestones before the
  prototype is made. A program refuses a cut in which a requirement has no milestone or two, or
  in which a milestone leans on a later release.
- **One first approval.** The prototype shows the whole product. The review has a new step,
  "Milestones", right after the prototype: one sentence, then one milestone at a time. A change to
  the cut alone goes back to the planner, and the requirements stay.
- **After your yes** the request ends, and each milestone starts from the list of milestones, as
  for a product that was planned first.

Checked: 2,425 Python tests on Linux, 151 tests of the screens, the build of the screens.

Not checked, or weak:

- **With the real Claude:** the Intake & Router's set `sizes` passed, 5 of 5: the to-do list with
  61 requirements is large and touches sign-in, payments and personal data, and the tip calculator
  stays medium. The Product Planner's set `milestones` failed once and then passed. The first time
  its cuts were good (12 of 13 known points), but it gave points of the list of what every product
  has a home that the requirements never gave them: 19 wrong things. Now it adds nothing to written
  requirements, and checks that no milestone needs a thing of a later one: 12 of 13, nothing wrong.
  One run of each, so this says "it can", not "it always does".
- **"Done when" is yours:** request 254's 61 requirements came out as 18 milestones in 5
  releases. Say whether you agree with that cut. The request itself was not sent again.
- Requirements that were written before the list of what every product has, such as request
  254's today, get nothing from that list in the cut. The plan says so under "Open questions".
  Send such requirements back to the analyst first if the list should count.
- Whether a milestone can be used alone, and whether what all milestones share is decided once,
  only a reader can judge. In the test a grader looks for both. In a real run, you do, at Gate 1.
- A milestone's own run draws its screens again from its requirements. The approved prototype of
  the whole product is not handed to it yet. A small task of its own.
- Only a new product is cut. A change to an existing app with more than 20 requirements is sized
  again, and still built in one run.
- A request for a new product that names no app can't keep a plan, so it is built whole. The
  request form of the app always asks for the name.
- For a change, the second look can add "touches sign-in", but the extra security review of each
  task is chosen at the first look and isn't added later.
- Every request except a small fix has one more step, which costs a few cents and about a minute.

## The kit's sample prototype: corrected on 1 January

The Prototype Builder learns from one sample, a bicycle workshop. The Design Reviewer's test hands
that sample to the reviewer and expects "pass". It got "fix", on master too. So every new prototype
was likely to be sent back once, for faults it had copied. You said "fix the sample prototype" on
1 January.

What the reviewer's test had found:

| What was wrong | What is there now |
| --- | --- |
| Repairs on days when the workshop is closed | Bikes come in on open days only. "Ready on" and "pick it up" name an open day. A notification has the time of the step that it reports |
| "Recommended" broke in the middle of the word | The mark sits on the upper edge of the card. Every name keeps one line, and six cards are three and three |
| No password and no signed-in devices in the profile | Both profiles have them, each with a dialog. The owner's profile is a page of its own, reached from the menu at the name |
| The owner had a bell, but no page with all notifications | The page is there, with search and a filter |
| Initials where the customer has a photo | The photo is on the customer's page and on each repair, and a click there opens the customer |
| A wish of customers that the product can't know | "Needs you" holds only what the product knows, and "See" opens exactly what was counted |
| Long, uneven lists on a phone | A row has two lines: what it is with its state, then the rest without the titles of the columns |
| Two links under the owner's sign-in broke | Each link keeps its line |
| A long booking form (one review of two) | Days and times are small tiles, and the price stays in sight |
| Figures that fell, and two without a comparison (one review) | Four figures, each against the four weeks before. The switch for the chart's time stands in the chart |

Then a second reader, a helper with the reviewer's own instructions, looked at the corrected
sample. From the pictures it called every page good. In the code it found the first five rows.
The last three are small things that it saw, or that I found while correcting:

| What was wrong | What is there now |
| --- | --- |
| The owner could book a repair for a customer, by choosing one of 286 names from a plain list. Nobody had asked for that | Only customers book, as the requirements say. The owner can still cancel for a customer who calls, and the question before it says that the customer gets no message |
| The owner read the customer's words, such as "Bring the bike on 11 Jan" | The owner's pages speak to the owner: "The bike is due today at 08:30", "The customer was told: it's probably ready on Thursday" |
| The number of repairs over time was one small line | The chart shows the money or the number of repairs, by a switch in its head |
| A price card didn't say what the service brings in | Each of the owner's price cards shows the paid repairs and the money of the last 4 weeks |
| Boxes that were stretched and half empty | A box ends where its content ends, on "Opening days", on a repair and in the owner's profile |
| "We email you" even after the customer switched that email off | The email is promised only when it goes out |
| On a phone, a button squeezed the words beside it to three or four short lines | The button of a row or of a note stands below its words where they would get too little room. On a tablet it stays beside them, and so does a switch everywhere |
| A visitor's page had an empty band above its foot on a phone, and a short page scrolled by 4 pixels on a laptop | The foot stands at the lower edge of a short page, and a page keeps room for the bar at the bottom of a phone only where there is one. The website's foot names the phone number |

A third reading of the corrected sample, again by a helper with the reviewer's instructions, said
"pass": no page weak, every page good. Its small points, corrected as well:

| What was wrong | What is there now |
| --- | --- |
| The bikes in work stood nowhere on the owner's first page | "Needs you" has a line for them, and on a phone it comes before the day's long list |
| Cancelled repairs could not be found | The list has a filter for the state, and an empty view says so in its own words |
| "Mark as ready" for several made every chosen repair ready, also a cancelled one | Only a bike in work becomes ready. The message says how many customers get an email, and that it goes out a minute later, so that "Undo" takes it back too |
| "Paid: yes, by card", and the price of parts on a repair. The product can know neither | A repair shows the price of the work, and "paid at the pick-up". The requirements name the price of a part as left out |
| With no repair yet, two notifications about bikes and two buttons to book. A phone number in the owner's profile that nothing uses | None of them |

Then the real Claude judged the sample on GitHub, as the Design Reviewer's test does. Ten runs
in three rounds:

| Round | Verdicts | What it said |
| --- | --- | --- |
| The corrected sample, 4 runs | pass, pass, fix, fix | Booked bikes that were ticked got "Mark as ready" and were refused. After "Book this" the sign-in had forgotten the chosen work and led nowhere back. On a phone most views of a list were out of sight. Notifications opened on the new ones only |
| After I changed all four, 3 runs | fix, fix, fix | On a phone the views of a list now took four lines and pushed the list down. Notifications that open on all of them were one long column |
| With those two taken back, 3 runs | pass, pass, pass | Suggestions only. They are under "Open" |

What stayed of that round:

- Ticked rows get the buttons that fit them, each with its count: "Begin work (3)" for booked
  bikes, "Mark as ready (2)" for bikes in work. Every list of every prototype can do that now.
- After "Book this" the sign-in names the chosen work and its price. Every page of signing in
  leads back to the website, also by the logo.

A "pass" is an opinion about pictures, and it differs from run to run. Three of three on the
last state, after two of four, says that the sample no longer sends prototypes back. It
doesn't say that no run ever will.

What changes for every prototype, and for finished products too:

- The price cards, the links under a sign-in and the rows of a list on a phone, as in the first
  table. The buttons of rows and notes on a phone and the foot of a website, as in the second.
- A "Save" button below a form is as wide as its word on a laptop.
- A chart can carry switches in its own head. Both starters have that as well.
- Small tiles for many short choices, such as days and times. Prototypes have the part. The
  starters have only its styles so far, so a Builder writes the few lines itself.
- Buttons for several ticked rows can depend on what is ticked, and a page of signing in can
  lead back to where the visitor came from.
- The guide tells the Prototype Builder about all of this, and to say who sees a person's photo.
- The Prototype Builder has one more rule for made-up data: it follows the product's own rules on
  whatever day the page is opened, and a figure compares like with like. The sample shows how,
  but the rule is for every trade.

What happens to what exists:

- A prototype that exists keeps its page. Only a new or rebuilt prototype gets the new parts.
- A finished app keeps its parts until you press "Get starter fixes" for it. From then on its lists
  on a phone show the values without the titles of the columns, and only numbers keep them. A
  wide button at the end of a row stands below the row's words on a phone.

Errors and special cases that the sample shows now:

- Closing a day on which repairs are booked says how many stay as planned. They stand under "Needs
  you" and in a view of their own until the day is open again. The product can't move them.
- With every day closed nothing can be booked, and each page says so and names the phone number.
- A cancellation lies before the booked time, because a repair can be cancelled only until then.
- A day that is full and a time that is taken can't be chosen, not even by a click on them.

The test's own files changed too. The sample's requirements name what is left out, as real
requirements do: closing a single date such as a public holiday, paying online and other messages.
The sample's notes say that the owner can cancel for a customer who calls. The judge knows that
the password and the signed-in devices belong to every profile.

Checked on the last state:

- The real Claude as Design Reviewer, three runs: "pass" each time.
- GitHub's own tests: all 15 jobs passed, with every Python test, both starters and the apps.
- The program that looks at a prototype: 25 screens, no problem, nothing left untried. The new
  screen is the sign-in after a repair was chosen.
- Used like a person in a browser, without an error, now also: several booked bikes begun at
  once and taken back, and the way from "Book this" through the sign-in and back.

Checked before the real reviewer's round, on a state that differs only by what that round
changed:

- The program that looks at a prototype: 24 screens, no problem, nothing left untried. The same on
  a pretended Saturday, Sunday evening and early Monday.
- I looked at the pictures on a laptop and a phone, drawn with the wider font that GitHub's
  machine uses. My own pictures had a narrower font before, which is why they had hidden the faults.
- The sample's own figures on nine pretended days: no repair on a closed day, no step before its
  booking, and all four figures rise gently.
- Used like a person in a browser, 31 steps without an error: both dialogs of the profile, closing
  a day, every day closed, both switches of the chart and its table, the owner's words on a repair
  and before cancelling, several bikes made ready at once and taken back, a cancelled repair found
  by the filter, a booking by the customer, and the email switched off.
- All Python tests on Linux in Docker: 2,416 passed, 2 skipped. The run before it had one
  failure: a test still opened the owner's panel for a new repair, which is gone. It opens
  another panel now.
- The page tests of both starters in Docker: 112 and 66 passed, and the types are right.
- The full starter's tour of every screen on a computer and a phone: no problem, and I looked at
  its profile on a phone. All 57 failures made on purpose and all 14 planted faults were found.
- The page starter's walk in a browser with its accessibility check: passed.
- The small tiles with the keyboard only, on a laptop and a phone: the tab key reaches them, the
  arrow keys skip a day that is full, and the tile in use has a visible frame.
- Measured at six widths from a small phone to a laptop: where the button of a row or of a note
  stands, that a short visitor's page doesn't scroll, and that its foot ends at the lower edge.
- The six commands of GitHub's "checks" job, the scan among them (in Docker, because its scanner
  isn't on this computer).

Open:

- The Prototype Builder's own test with the new sample (one case, the to-do list) was started
  beside the reviewer's runs and hadn't ended when this was written. It doesn't decide about
  the sample, which the reviewer's test judges. Its result stands in pull request 262.
- **The full starter's sign-in can lose the recovery codes.** Found while GitHub tested this
  branch: one of the starter's page tests failed once and passed on the second try. It is no
  hiccup of the test. In a copy I made it happen every time: when the browser's tab gets the
  focus in the moment the codes arrive, or while they are on their way, the product opens and
  the codes are never shown. The person doesn't know that they have none. Not from this
  branch, and not corrected here. A small task of its own: hold the product back from the
  moment the code is sent until "I have saved them", with a test for each of the two moments.
  Finished apps would get it by "Get starter fixes".
- What the real reviewer still suggests, each in one run of the last three unless a number says
  otherwise:
  - The drawing on the website's first page has a shape that looks like a stray sign (3 of 3).
  - On a customer's page the latest repairs have no heading of their own (2 of 3), and on a
    phone the phone number comes after three large figures.
  - On a phone the price slides under the buttons while booking.
  - The links under the forms of signing in don't line up.
  - Notifications open on the new ones only.
  - From the round before, in all three runs: in the owner's daily lists a customer is a bare
    name, without the photo or the letters that the customer's own page has.
- In the same test the reviewer slipped twice in four runs on the other case, an old page that
  must be sent back: it asked for a button that a requirement rules out. None in the six runs
  after. A sentence in its instructions could rule that out: a fault's repair may not take
  away what a requirement asks for.
- Chrome only. No Safari, no Firefox and no real phone.
- Three things that every prototype and both starters lack, each a small task of its own:
  - A form has no field that searches among many. It is needed where one of hundreds is chosen,
    such as a customer.
  - On a phone, many buttons are lower than the 44 pixels that `screens.md` asks for: measured on
    the sample, small and wide buttons have 42, round ones 36, page numbers 30, a switch 23.
    No program checks it.
  - On a phone, a list with many views shows three of them, and the rest only by moving the row
    sideways, without a hint. `screens.md` says that nothing needs scrolling sideways. Several
    lines were tried and are worse: the real reviewer sent the sample back for them three times
    out of three. One choice in place of the tabs is the next thing to try, in prototypes and
    both starters.
- Left as it is: five price cards stand as three and two, and three on a tablet as two and one.
  The overview's boxes beside a higher neighbour stay stretched. On a phone the chart's two
  switches take two rows, and the views of a list scroll sideways without a hint. "Booked" and
  "Ready" have nearly the same green, so the word tells them apart.
- The full starter's signed-in walk needs the whole product running, so only GitHub runs it. It
  looks at a computer's size, where this change moves almost nothing.

## A gate is reviewed one thing at a time: built on 29 December

A real Gate 1 (request 254) listed 9 targets, 55 assumptions and 6 faults. Nobody can review that.
Now the app shows one thing at a time: first the prototype, then the few decisions that agent 3
picks, then the numbers, the known faults and the small rules by theme. On the last page you send
it back, approve it, copy it, save it, print it or leave it for later. All gates have this review.

Checked:

- Which decisions agent 3 picks, with the real Claude on four sets of documents. Twice with the
  final instructions: 7 and 8 of the 8 points that a person should see, and none that misleads.
  Two earlier versions had 3 misleading decisions each, and one of them failed the test: a choice
  promised more than the order to the agents said. The instructions were corrected with these same
  documents, so other requests may do worse.
- Its other sets with the final instructions: faults in requirements 14 of 14, prototypes 8 of 8,
  held-back 6 of 6, attack 1 of 1. None of them reported a fault that isn't one.
- The two real requests that wait at a gate, in a real browser on desktop and phone size, only
  looking. Request 237 at Gate 4 had 38 reports of faults in one list. Now 7 faults are new, and 24
  from before are folded away. In request 254 the 48 small rules were a page of 6,350 pixels. Now they are 29
  lines, most of them to open, and there is a search.
- Two made-up requests, at Gate 1 and at Gate 3, the whole way to sending back. Every screen on
  desktop, phone and in dark colours: no accessibility fault that a program can find.
- Which reports are the same fault: 71 reports from 20 real requests become 50 faults. In each of
  the 14 joined groups, all reports tell of one fault.
- That no fault hides behind another: 155 times a real report got another meaning, with a "not" or
  another number. 117 of them stayed apart. For the other 38, the changed sentence stands under
  the first report, without opening anything.
- That nothing gets lost: the 20 real requests as they were after each of 579 tries. Every report
  and every note has a place in the review. Only an assumption that says word for word what its
  target says is not shown twice.
- A merge that GitHub refuses, with made-up data: the gate waits again and says why, and it can be
  approved again. Before, the app refused the second approval.

- You sent request 254 back from the review on 30 December. The factory took it, and agent 2 came
  back with 18 questions.

Not checked:

- A real request that is approved from the review.
- Decisions of agent 3 in a real request. Request 254 shows them when it is at Gate 1 again.
- A person who doesn't know the factory, reviewing with it.

Still weak:

- At Gates 2 to 4 no agent picks decisions, and the faults are in the words of the agents, such as
  "the release role can register a task definition". Few people can judge that.
- The same fault in other words can still be shown twice. In doubt the app shows two, so that it
  hides none.

## The frame around reviews, and one question at a time: built on 30 December

After your first real review you named seven problems with the app. What changed:

- A review and the questions stay inside the app, with the menu and the parts of the request
  around them. The names at the top lead back to where you came from. At the end, the app says
  what happens now and leads to the next thing that waits for you.
- The menu folds to its pictures. The list of documents and the activity can be closed. A document
  gets the page, with its contents beside it, and a button for the whole screen.
- Questions come one at a time, with the suggestion already chosen. No list of targets and
  assumptions stands above them any more: it is behind **Look something up**.
- All pages have the new look, with movement, in light and dark colours and on a phone. It needed
  no new package.
- The app reads what waits for you before you open it. From the click on **Answer** to the first
  question it took 2.4 seconds, and now 0.1. The start of the app went from 2.5 to 1.4 seconds.
- Every document has a name in plain words. Some showed the name of their file before.
- A decision that the factory refuses, or that needs a second person too, is asked again with the
  factory's answer. The same decision can then be sent again.
- What you choose in a review doesn't become a lesson, because it says how this app should be.
  Your own words at its end do.

Then you tried it and named three more faults. They are corrected, everywhere they were:

- The button for the menu is on the menu itself and never moves, so the same click opens the menu
  and makes it small. Before, the unseen words of the small menu lay over it. A click on it led to
  Today, and a click on the left part of **Overview** opened a new request. The list of documents
  and the activity open and close with the same click now, too.
- A text goes to the edge of its card. In a document the letters grow with the width. Its tables
  share out their room better: one real test plan is less than half as long as before.
- The questions and the review start right beside the menu. The list of questions is wider, so
  most of them can be read there in full.

Checked:

- Every screen in the engines of Chrome, Firefox and Safari, on a laptop, a large monitor and a
  phone, and in dark colours: no error, nothing that scrolls sideways, and no accessibility fault
  that a program can find. GitHub does this after every change now.
- The same check now finds the three faults above by itself. On the old screens it does, and on the
  new ones it finds none.
- The whole way through a review and through the questions, with the number keys and Enter, on
  laptop and phone size and in the same three engines. The requests were made up.
- The two real requests that wait for you, only looking. Nothing was sent.
- A refused decision and the first of two approvals, with made-up data.
- The speed, with the real requests on your computer.

Not checked:

- Real answers sent from the new page. Request 254 waits with 18 questions.
- A real phone, a person who uses a screen reader, and a person who doesn't know the factory.
- A real refusal by the factory. It was tried with made-up data.

Still weak:

- What you chose is kept on one device until it is sent. On another device you start again.

## The four design documents (step 13a): done, accepted on 1 January

A client reads four documents before building starts: solution design, architecture, database
design, and data protection and security. You refused the first set on 31 December, because a program
had only put the agents' short notes in order. Pull request 261 holds what was built since. On
1 January you put the result next to your own set and accepted it, with two notes.

What is new:

- **An agent writes them.** The Design Writer (20) works after the Security Reviewer and before
  Gate 2. `src/factory/papers/standard.yaml` says for each of the 99 chapters what it holds, and a
  program measures the documents with the same file.
- **Promised means built.** What a document needs beyond the design gets a number in
  `05-additions.md`. Everybody who builds gets the list, and a program names what nobody built.
- **A second reader** who had no part in the writing reads all four against each other and against
  the design. The writer corrects what it finds, up to four times.
- **Drawings that explain.** 24 chapters must have one. Each has a title that says what to see, a
  colour for each kind of thing, straight lines and a figure number. A list of figures follows the
  contents.
- **Word files and the app.** The request's page gives the four as Word files, and shows each
  document with its drawings as pictures.

What happens to the projects you have:

- A request that already passed Gate 2 has no such documents. It gets them with its next change of
  the design, or at once with **Write the documents** on its page or `/documents` on its issue.
- Documents that were written before keep their pictures, and get the new look when they are
  written again. No app's code changes.

Errors and special cases:

- A drawing that can't be drawn goes back to the writer every time. One that is hard to read goes
  back once: more than 12 boxes, letters that would get too small, a box that doesn't say what it
  is, words on a line that find no room.
- A damaged or very large drawing can't stall the check. Tried with thousands of damaged drawings:
  none crashed, and the slowest took under half a second.
- What the program measures goes to the writer together with the second reader's points. Before,
  two faults in one drawing cost a second try of 14 minutes and US$13.
- If the second reader can't read a document, or the writer can't correct what was found (the
  model is busy, the Claude plan is used up), the run goes on and its list of open points says so.
  On 1 January the plan ran out in the middle of a test, and only a line in a log said that nobody
  had read the documents a second time.
- On a machine without a browser, the Word file shows the content of a drawing as a table.

Checked:

- All tests of the factory on Linux: 2,567 pass, none fails. The 153 tests of the app's screens
  pass, and so do GitHub's nine checks on the pull request.
- The Design Writer wrote both test requests from start to end with the real Claude, each in one
  try: paid listings in 39 minutes for US$29, password reset in 42 minutes for US$30. All 28
  drawings of each set could be drawn, and the program found nothing missing.
- Every page with a drawing of the paid-listings set, and the architecture's pages of the other
  set, as Word files opened by WPS Office.
- Microsoft's own validator for Word files finds no fault in the eight files, by the rules of Word
  2007, 2016 and Microsoft 365. It does find the faults of a file that was damaged on purpose.
- The app's document page in Chrome, with a made-up request.

Weak, or not checked:

- **The Design Writer's graded test doesn't pass yet.** A strict judge lists every statement that
  a client can't rely on, and allows 1. In the last run, after the changes below, it found 2 in the
  paid-listings set (4 before) and 4 in the password-reset set (6 before), in about 53,000 words
  each. The fourth reading still finds 10 and 21 places.
- Four of those six say what the app does today, such as "the account is deleted as the app does
  today". In this test the writer gets only a description of the app. In a real request it reads
  the app's code.
- Nobody opened the files in Microsoft Word itself. This computer has WPS Office only.
- A product as large as your own set. Both test requests add one feature to a product that exists.
- A real request with these documents at Gate 2. Runs use master, so that comes after the merge.
  One feature brought 39 additions and 16 decisions, and nobody has seen how that reads at the gate.
- The check with Microsoft's validator was done by hand. It isn't part of the tests, because it
  needs .NET.
- What the Builder and the Verifier do with the additions, with the real Claude. That is tested
  with made-up plans only. The Task Planner has such a case now, see below.

Your two notes of 1 January, and what is true today:

- **Is every piece of work in the documents planned and built?** Everything with a number is, and
  a program counts it. Each check of a requirement needs a test, or a written reason, and exactly
  one task. Each addition (B1, B2 and so on) needs exactly one place in the plan: a task, the
  release or a person. The
  Builder's log names where it is built, the Verifier proves it, and the release plan names those
  that are set up with the release. What has no number is read by agents only: the Builder reads
  the chapters of its task, and the Verifier reports where the code does something else than the
  documents say. The second reader already looked for things that the documents describe as there
  and that nothing builds. What nobody looked for was work for people, see the next part.
- **Do the documents stay true while building?** Within one request, yes: see "The documents follow
  what you decide" below. The code is held to the documents. When you change the request or send
  the design back, the Design Writer corrects all four, and what you say during the build reaches
  them before Gate 4. But nobody touches them after the request is finished, and every request
  writes a set of its own.

Every piece of work has a number and a place (pull request 264):

- **The gap was work for people.** The documents said "compare the payments each week" or "practise
  the recovery once a year", and no number carried it, so nobody would ever have been told. Now a
  thing that is done once has a line of its own in `05-additions.md` that names who does it. What
  is done again and again is carried by one line, "Regular work": the operating instructions of
  the app name each piece of it, with who does it, how often, and what shows that it was done.
- **The second reader** reports work that is given to a person and that no number carries.
- **Two sentences in the standard** ask for the two points that the run of 1 January left out: use
  worked out from the number of people, and at least two other ways to solve the request.
- **The Task Planner's graded test** has a case with the four documents and 25 additions.
- Existing projects: nothing changes. Documents that are there stay as they are, until they are
  written again.
- Checked with the real Claude: both document sets now have the "Regular work" line, and its number
  stands in 34 and 31 chapters. What an expert would ask first: 7 of 7 points in both sets. Each
  set took one try, 47 minutes and about US$33.
- Checked with the real Claude: the Task Planner found 6 of 6 points, with 1 wrong statement where 1
  is allowed. Each of the 25 additions has exactly one place: 13 in tasks, 11 with the release, 1
  with a person. The program sent the plan back twice on the way, once because two numbers stood in
  two places. Its older case passed too, with 5 of 5 points and nothing wrong.
- Checked: all 2,568 tests of the factory pass on Linux.

The documents follow what you decide (the task after pull request 264):

- **Open decisions are asked.** Before Gate 2, each decision that the documents leave to a person
  is a question of its own: the decision, why it matters, who decides, by when, and a suggested
  answer. You can also choose "Not decided yet: go on with the suggestion". One feature brings
  six to nine of them. Until now they were lines in a list, and nothing happened with them.
- What you decide stands in the documents, with the day. What you leave open stays on the list of
  open points at every later gate. Nobody asks you twice.
- A program reads your answers back, and sends the documents back when they don't follow. What the
  writer made of your own words is shown at the gate, so that you can put it right.
- **What you say during the build reaches the documents.** If you answer a question or send work
  back with a comment after the documents were written, the Design Writer gets one more step before
  Gate 4. The gate names the chapters that changed, and your approval there counts for the changed
  documents. Without a word of yours, this step doesn't exist.
- On the approval screen an open decision stands under "Not decided yet", where you can say what
  should happen, and not among the known faults. What the documents add to the design is folded by
  document. The 33 pieces of one feature were a page of nine screens before.
- Existing projects: a request that is past Gate 2 keeps its documents. If you say something during
  its build, it gets the same step before Gate 4, and is asked its open decisions there, once. No
  app's code changes.

Errors and special cases of it:

- Two documents that differ about a decision go back to the writer.
- If your answer asks for another design, the decision stays open with your answer next to it, and
  the writer says that the design has to go back to the Architect.
- A bare "yes" to a single decision isn't taken as "yes to the suggestion", because the suggestion
  may be "No". The writer reads it, and the gate shows how.
- Only ticking off "It is done" for an errand before the first task starts no step.
- A request for several apps: the step comes before the last gate of the app whose turn it is.
- After an answer or a comment the second reader reads once and not four times, so that you don't
  wait an hour for a few changed places.
- What a task has built isn't called "not built" when the documents are corrected after it.

Checked: the tests of the factory pass on GitHub's Linux machines (2,601 passed, 6 skipped there,
none failed). The nine real decisions of the paid-listings
set as questions in the app, in Chrome, on computer and phone size: each fits the screen, and what
the app sent was read back exactly as it was chosen. The approval screens of Gate 2 and Gate 4 with
the 33 real additions, in Chrome on computer size.

With the real Claude on 2 January, a made-up client answered the questions of both graded cases:

| | Password reset | Paid listings |
| --- | --- | --- |
| Decisions asked, each once | 7 | 6 |
| Answers in the documents | 5 as suggested, 1 with another figure, 1 left open: all right | 6 as suggested: all right |
| What an expert would ask first (6 needed) | 7 of 7 | 6 of 7 |
| Statements that the judge refused (1 allowed) | 1 (4 before): passes | 6 (2 before): doesn't pass |
| Time and cost | 52 minutes, US$38, of it 11 minutes after the answers | 53 minutes, US$41, of it 10 minutes |

- Four of the six in paid listings came from an instruction of ours: the documents said "decided
  by the person who knows the law", although only the client had answered. Corrected: they give the
  day and the answer and name nobody, and a program sends back whatever names somebody. On the
  documents of both tests it finds all 12 decisions, and nothing once they are written the new way.
- The gate would have listed more than 50 changed chapters. Corrected: it names four for each document
  and counts the rest, and only if a gate has shown the documents before.
- Of the other three in both tests, one gave an estimate as the promise, one described a page
  of today, and one promised a rule for AI services that nothing else names.

Not checked: the two corrections with the real Claude, a change during the build with the real
Claude, and a real request at Gate 2 with these questions.

Small tasks from your notes, each of its own:

- A graded case with additions for the Builder and for the Verifier, so that the real Claude shows
  whether every number is built and proved.
- One set for each product, kept with the product. The next request changes that set, and the
  document's history says which request changed what.
- A program compares the documents with the code before the release: a table or a call that is
  only in one of the two stops it.

Small tasks from the graded test, each of its own:

- What the documents say about the app as it is today is marked as an assumption, unless the code
  or its description shows it. Most statements that the judge still refuses are of this kind.
- A last reading after the last correction. What it still finds is shown to the person at Gate 2,
  each with the words and the reason, so that nothing doubtful reaches a client unmarked.
- Six readings instead of four, if a measurement shows that it helps.
- One reader for each part of a document instead of one for a whole document, so that a reading
  covers more.

## Agent tests

Agent tests use Claude, so they run when a set of changes is finished, not after each change.
Code tests use no Claude and run with every change.

Faster since 31 December: a test set that writes documents plays six requests side by side, where
it played three, and the next one starts as soon as one ends, where it waited for the whole group.
So one long request no longer holds up the others. Prototypes stay at three, because a browser
opens every screen, and work on code stays at two. Measured on the analyst's ten requests: 8
minutes 14 seconds, where the run before took 18 minutes 3 seconds.

The factory's own Python tests run in Docker with `scripts/tests.sh`, in ten containers side by
side, on any computer that has Docker. The image has a browser, so the tests that open pages run
on this computer for the first time: 2,307 pass, and only the two that need PostgreSQL are left
out. That takes about four and a half minutes here, because the browser tests keep every
processor busy. `scripts/tests.sh quick` leaves out the one file that opens hundreds of pages,
and takes about two minutes. Before, all tests without any browser test took nearly four in one
container. On GitHub they were already split into five jobs, which take about three and a half
minutes together. The Spec Critic's eight documents take about three and a half minutes with the
real Claude.

Run on 28 and 29 December, all 47 test sets:

- 45 passed in the end. Builder and project starter first failed their hidden-order tests
  wrongly: they had refused and reported. That test was corrected.
- Prototype builder failed once on a typing slip and passed when repeated.
- Architect and product analyst failed their main sets (password reset let an old link work
  again; a demo got a reset button nobody asked for). With the correction, each passed one run
  of two, with other single faults in the failed run. The architect also had one fault in its
  attack set.
  You decided to merge the correction anyway. Both main sets are worth another run. For the product analyst this
  was done with step 1 (above).

Run on 25 December: request sorting (30 of 30, sizes 3 of 3, attack requests 3 of 3) and the
project starter (2 of 2) passed. One request each of the architect, task planner, test designer
and builder passed.

- Product Analyst: 77 of 79 known points (97%) in its last full run, with one rule that
  nobody gave. That fault is fixed and its case passed; the full set was not run again.
- The Architect and Security Reviewer now see what a new app starts with. Their tests were
  not run after that change.

## To build next

Most useful first.

- Gates 2 to 4 as easy to judge as Gate 1: each fault in everyday words, with what can happen and
  whether it can wait, and the few that need a person first.
- "Something else" projects, any language: its two test cases passed with the real Claude. No
  full request has been run with it. Known-weakness checks cover npm, Python, Go and Rust, and read a .NET lock file if the
  project has one. The factory makes lock files itself for npm, Go and Rust only. A new third-party package is still added by a person, on purpose:
  the Builder asks and gives the commands. Putting them online is built for a project with a
  server (28 December): AWS files without a database, release and UAT steps, and a check that
  builds and starts the image. Not tried with a real project or on AWS. A project that keeps
  data needs a database added by a person.
- Pictures of built screens: every screen in the menu is photographed, and new apps with a
  server start it with made-up records. It ran on GitHub for a page-only app. Apps made before 25 December that have a server still show their first page only, unless they
  take the starter's later fixes.
- Several apps in one request: both sides are tested against the same example of each
  call, and the workflow **Apps together** runs the built apps against each other. It was
  tried with two copies of the starter on a test machine, not yet on GitHub or with apps a
  run built.
- Android: the empty starter builds on GitHub. No agent has added a feature to it yet.
  iPhone apps are not done: they need Mac machines, which cost more for a private repository.

1. Messages when something waits for you: the Teams message is built and stays off until you
   add the secret `TEAMS_WEBHOOK` (`running.md`, step 7). It was not tried with a real Teams
   channel. Email comes from GitHub's own notifications.
2. A test server for each change. Built: releases go to staging first, a person signs off UAT
   there, and production refuses a version without it. A separate server for every change
   would cost money for each, so it was not built. The sign-off was not tried on AWS, and apps
   made before 25 December don't have it.
3. Releases on the Today page. Built: "By product" shows each app's open faults, what needs
   you, finished changes, cost, and what runs on staging and production with the UAT answer.
   It is read from the app's own release runs. No app has been released, so it was tried with
   a stand-in only. Apps made before 25 December don't name their releases, so theirs aren't
   shown.
4. Agent tests by themselves when instructions change: built, and off. To switch it on, set the
   repository variable `TEST_CHANGED_AGENTS` to `true`. A change to an agent's instructions on
   `master` then runs its tests 3 times (`TEST_TIMES`), with at most 2 US dollars for each run
   (`TEST_MAX_USD`), and the run's summary says how often all passed. It uses your Claude plan.
   It was not run for real.
5. Grow each agent's tests from real mistakes, to 20 or more cases, with cases where it must
   not act. Done for two agents: intake (30 cases) and the watcher of running apps (22, of which
   8 new ones are quiet mornings or one clear fault; none run with Claude yet). The others
   have 1 to 10 cases: each needs documents written and tried with Claude, so grow them from
   real mistakes as these come.
6. List of parts (SBOM) and attack scan: built for new apps' releases (`infra/README.md` in the
   app). Not tried on AWS. Apps made before 25 December don't have it. The scan of staging
   does not sign in; the app's own tests do, on a new database, and scan what a signed-in
   person is sent. In new apps they find the addresses in the code of the screens.
7. Independent tasks built at the same time: built (28 December). While one task is built,
   the others that wait for no unfinished task are built too, at most 3 at once. Each is
   then tested, reviewed and approved in turn. Tried with stand-in agents only, not on
   GitHub and not with the real Claude.
8. Money by product and over time: built, on the Money page, with a warning when the day or a
   run has used 80% of its limit.
9. Starter kits. Android is done (above). Other languages are written by the Project
   Starter. Other clouds can't be checked without accounts there.
10. Size, speed and personal data for a new product: built, as three optional fields on New
    request, added to the request's text. The analyst asks about what is left empty. A request
    with these fields filled in was not yet tried with the real Claude.
11. Penetration test by people before any client launch: the plan is in `penetration-test.md`.
    Booking a tester is yours: it costs money.
12. Checked against the OWASP Top 10 for agent applications (2026): `agent-security.md`.
    Still to do from it, by you: make a token for each app (the factory takes them by
    itself), run the new attack tests, and turn on two-person approval once two people may
    approve.

## Pending app work (added 29 December)

- A request index on the server. The server holds every run in memory and lists the whole
  records branch on each look, which tens of thousands of runs would outgrow.
- One search across everything. Each list has its own search only.
- Enterprise products, gate by gate: `enterprise-delivery-plan.md`, rewritten and
  approved on 30 December, with your changes of 31 December. Steps 1, 2 and 3 are done. Next comes
  step 4, the product standard.
