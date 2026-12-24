# What is still to do

Kept up to date with every piece of work. When something is done, take it off here.
Last updated: 24 December 2026.

## Waiting for you

| What | Why it matters |
| --- | --- |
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
- No agent has built a product on the starter kit.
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
  critic, security reviewer, task planner, test designer, handover, operations and auditor.

## To build next

Most useful first.

1. Messages in Teams or email when something waits for you. Today GitHub's notices and the daily report are all there is.
2. "Connect an existing app" on the screen. Today it is an edit of `.factory/apps.yaml` by hand.
3. A test server for each change, and a user acceptance sign-off there before release.
4. Before sending a request: what it may cost and how long it may take.
5. Today page by product: releases, health, cost, next decision.
6. Approval screen: open points and risks first, what changed since last time, buttons at the end.
7. Run the agent tests by themselves when an agent's instructions change, several times each, and count how often all pass. This uses Claude on every change, so it needs your yes.
8. Grow each agent's tests from real mistakes, to 20 or more cases, with cases where it must not act.
9. A switch on the screen to turn one known mistake off.
10. A list of all parts in a product (SBOM), and an attack scan on the test server.
11. Independent tasks built at the same time.
12. Money by product and over time, with a warning before a limit.
13. A limit on sign-in tries for the web app, and its version on the screen.
14. Starter kits for mobile apps, other languages and other clouds.
15. The requirements agent should ask about size, speed and personal data for a new product. Tried once: its test score fell from 95% to 90% in two runs, so it was left out. It needs a better way, such as its own field on the New request page.
16. Penetration test by people before any client launch. No program replaces it.
17. Check the factory against the OWASP Top 10 for agent applications (2026), one risk at a
    time, and write down what covers each one and what is missing.
