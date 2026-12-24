# What is still to do

Kept up to date with every piece of work. When something is done, take it off here.
Last updated: 24 December 2026.

## Waiting for you

| What | Why it matters |
| --- | --- |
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
- A "Something else" project was made only with a stand-in for Claude, and its npm package list
  was never made for real.
- Making a new app from the run screen was tested with a stand-in for GitHub, not for real. The first real one is run 92's loan calculator.
- The page starter's AWS files were not checked with Terraform.
- The AWS setup of a product was never applied. No app is running, so alerts and the hourly health check are untried.
- Uploading files was not tried against GitHub.
- No real mail server or company sign-in was tried.
- A Word file from the factory was not opened in Microsoft Word.
- The product planner was tried once, on a small request. Its tests only check that it
  finishes, not that the plan is good.
- Rolling back a bad release was never tried.
- The pilot app was not run with Docker or a real database. Its last 4 serious weak packages need a framework upgrade.

## To test at the next milestone

Agent tests use Claude, so they run when a set of changes is finished, not after each change.
Code tests use no Claude and run with every change.

- Architect (its latest fix and the newest lesson together), request sorting, requirements
  critic, security reviewer, task planner, test designer, handover, operations, auditor and
  project starter.

## To build next

Most useful first. The first three after the next two were asked for on 24 December.

- When a run stops for a decision, say in plain words what happened and what each choice does.
  "A hidden test fails" meant nothing to the person who had to decide.
- The Builder must not ask a person to choose something that the factory can't do, such as
  "judge this test after the next task". It asked that three times on request 92.

- Screens are not seen in a browser while the factory builds. On request 92 nobody had looked
  at phone or computer width before release, and the downloaded files had not been opened.
- A run that pauses on the Claude limit is tried again only between 08:17 and 20:17 India
  time, so a limit that resets at night waits until morning. On request 92 the last try also
  came one minute before the reset. It should try again just after the reset time.
- "Something else" projects, any language: built, not yet tried with the real Claude. Its two
  test cases run with `python -m factory test project-starter`, when you say. Left to do for
  such projects: a change that needs a new package or a new test tool, lock files, and putting
  them online.
- Several apps in one request: run the built apps together and test them against each other.
  Today each side is tested alone, with the contract's examples.
- Mobile apps: Android first. iPhone apps need Mac machines, which cost more.

1. Messages in Teams or email when something waits for you. Today GitHub's notices and the daily report are all there is.
2. A test server for each change, and a user acceptance sign-off there before release.
3. Today page by product: releases, health, cost, next decision.
4. Run the agent tests by themselves when an agent's instructions change, several times each, and count how often all pass. This uses Claude on every change, so it needs your yes.
5. Grow each agent's tests from real mistakes, to 20 or more cases, with cases where it must not act.
6. A list of all parts in a product (SBOM), and an attack scan on the test server.
7. Independent tasks built at the same time.
8. Money by product and over time, with a warning before a limit.
9. Starter kits for mobile apps, other languages and other clouds.
10. The requirements agent should ask about size, speed and personal data for a new product. Tried once: its test score fell from 95% to 90% in two runs, so it was left out. It needs a better way, such as its own field on the New request page.
11. Penetration test by people before any client launch. No program replaces it.
12. Check the factory against the OWASP Top 10 for agent applications (2026), one risk at a
    time, and write down what covers each one and what is missing.
