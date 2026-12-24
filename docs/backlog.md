# What is still to do

Kept up to date with every piece of work. When something is done, take it off here.
Last updated: 25 December 2026.

## Waiting for you

| What | Why it matters |
| --- | --- |
| Make the `todo-list` repository (empty, private) and add it to `APPS_TOKEN`, then press Create the app on request 122 | The to-do list is designed and approved, but has nowhere to put its code |
| Make a new `APPS_TOKEN` that can set up new apps | Without it, you make each new app's repository yourself. See `running.md`, step 6 |
| Run `publish-web.bat` again | The web app still shows old screens |
| Give `APPS_TOKEN` read access to `smart-queue-pilot` | So its packages can be watched |
| Give the app's GitHub key Contents read and write | Without it, files can't be attached to a request |
| Approve or change the screen design | It was never confirmed |
| Confirm the security findings proposed as accepted | They stay open until you do |
| Have someone check the industry packs | They are drafts. Nobody who knows the fields has read them |
| Choose the database on AWS, or none for now | About US$9 to 17 a month for the recommended one. Nothing is created until you say yes |
| Choose the first real product | Suggested: a hiring and bench tracker for Wissen |
| Set a monthly money limit | None is set, so agents can't judge "too costly" |
| Say who uses the factory in the first 3 months | It decides roles, sign-in and support |
| Later: a Wissen Claude API key, GitHub organisation and AWS account | Needed before team or client use |

## Not yet tried for real

- The whole route was run once, on one small change to a trial app.
- One request for two or more apps was tested only with a stand-in for Claude.
- Request 92 is the first product being built on a starter kit (the one-page one). It found
  three faults in the factory, all fixed. The third: a hidden test that needed a later task
  stopped the run for good.
- A "Something else" project was never made in a full run, and its npm package list was never
  made for real.
- Making a new app from the run screen worked for run 92's loan calculator. For request 122 the
  factory's key was not allowed to set up the repository (see above).
- Pictures of built screens were tried with a real browser on test pages and with a stand-in
  for Claude, not yet on GitHub with a real app.
- The page starter's AWS files were not checked with Terraform.
- The AWS setup of a product was never applied. No app is running, so alerts and the hourly health check are untried.
- Uploading files was not tried against GitHub.
- No real mail server or company sign-in was tried.
- A Word file from the factory was not opened in Microsoft Word.
- The product planner was tried once, on a small request. Its tests only check that it
  finishes, not that the plan is good.
- Waking a paused run at the reset time was tested with made-up messages, not with a real one.
- Rolling back a bad release was never tried.
- The pilot app was not run with Docker or a real database. Its last 4 serious weak packages need a framework upgrade.

## Agent tests

Agent tests use Claude, so they run when a set of changes is finished, not after each change.
Code tests use no Claude and run with every change.

Run on 25 December: request sorting (30 of 30, sizes 3 of 3, attack requests 3 of 3) and the
project starter (2 of 2) passed. One request each of the architect, task planner, test designer
and builder passed.

- **The Product Analyst is not ready by its own mark.** Its requirements held 69 of 79 known
  points (87%; it needs 90%), with no rule that nobody gave. Most misses are facts that its
  questions did not ask about. Work on its questions, then run its test again.

## To build next

Most useful first.

- "Something else" projects, any language: its two test cases passed with the real Claude. No
  full request has been run with it. Left to do for such projects: the factory adding a new package or test tool itself (today the run stops and
  asks you to), lock files for languages other than npm, and putting them online.
- Pictures of a built screen show its first page only. Other screens and filled lists need the
  app to run with its server, and test data.
- Several apps in one request: run the built apps together and test them against each other.
  Today each side is tested alone, with the contract's examples.
- Mobile apps: Android first. iPhone apps need Mac machines, which cost more.

1. Messages when something waits for you: the Teams message is built and stays off until you
   add the secret `TEAMS_WEBHOOK` (`running.md`, step 7). It was not tried with a real Teams
   channel. Email comes from GitHub's own notifications.
2. A test server for each change. Built: releases go to staging first, a person signs off UAT
   there, and production refuses a version without it. A separate server for every change
   would cost money for each, so it was not built. The sign-off was not tried on AWS, and apps
   made before 25 December don't have it.
3. Releases on the Today page. Built: "By product" shows each app's open faults, what needs
   you, finished changes and cost. Releases to staging and production are not shown, because
   they happen in the app's own repository and the factory keeps no record of them.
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
   app). Not tried on AWS. Apps made before 25 December don't have it. The scan does not log
   in, so pages behind the sign-in are not scanned.
7. Independent tasks built at the same time.
8. Money by product and over time: built, on the Money page, with a warning when the day or a
   run has used 80% of its limit.
9. Starter kits for mobile apps, other languages and other clouds.
10. Size, speed and personal data for a new product: built, as three optional fields on New
    request, added to the request's text. Not yet tried with the real Claude.
11. Penetration test by people before any client launch: the plan is in `penetration-test.md`.
    Booking a tester is yours: it costs money.
12. Checked against the OWASP Top 10 for agent applications (2026): `agent-security.md`.
    Still to do from it: a token for each app, attack tests for orders hidden in files and
    pages, and two-person approval once two people may approve.
