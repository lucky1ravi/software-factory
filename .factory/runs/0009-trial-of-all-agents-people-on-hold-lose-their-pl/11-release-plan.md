# Release: customers put on hold keep their place in the queue

## In short
A recalled held customer now keeps their place, and their waiting-time estimate matches it; skipped and transferred customers still go to the back. Risk is low: no change to the database, settings, web pages or servers. You can go back by restarting the previous code, with no data lost.

The app's documents describe no live installation, so the steps below cover both a first start and updating a copy that somebody already runs.

## What people notice
- Customers on hold: when recalled they are ahead of those who came after them (checked-in appointments still come first), and their estimated wait is usually shorter.
- Waiting customers: "people ahead" can go up by one when a held customer is recalled.
- Staff: a recalled held customer is usually the next one called. There is no time limit on hold, other than tokens expiring at midnight.
- Skipped and transferred customers: nothing.

## Before
- [ ] Release owner: make sure the change is merged into the code you will start (`master` in the usual case).
- [ ] Tester: run `cd backend && mvn test` on that code; there must be no failures.
- [ ] Tester: on a test copy with demo data and the waiting-time service running, run `python3 tests/api_test.py`, because it was last run before the estimate fix. The browser test `SHOTS=/tmp node tests/ui_test.js` was not run for this change either (setup is in `app/docs/testing.md`). Never run these two on real data: they create organizations, customers and tokens.
- [ ] Release owner, if a copy is in use: pick a time outside opening hours, and tell staff that the app restarts and that held customers now keep their place.
- [ ] Release owner, for a first start with real people: set a long random `JWT_SECRET`, `SEED_DEMO=false` (the demo accounts have public passwords) and `APP_TIMEZONE`.

## Steps
1. If a copy is running, note its version with `git rev-parse HEAD` in its folder. You need it to go back.
2. Stop the running copy with `Ctrl+C`. Skip this on a first start.
3. Get the code. Existing copy: `git pull` in the same folder (if this copy was rolled back before, run `git checkout master` first), so that it keeps its data (`backend/data` for H2). First start: `git clone https://github.com/lucky1ravi/smart-queue`, then `cd smart-queue`. You see it worked when `git log` shows this change.
4. Start it the same way as before, with the same settings. The documented default is `./run-local.sh`; a first start with real people is `JWT_SECRET=<your secret> SEED_DEMO=false APP_TIMEZONE=Asia/Kolkata ./run-local.sh`. With PostgreSQL, add `-Dspring-boot.run.profiles=postgres`. It worked when http://localhost:8080 opens and the log shows no errors.
   - Docker (`docker compose up --build`) is the other documented way, but its images have never been built, its file holds a placeholder `JWT_SECRET`, and it does not set `SEED_DEMO=false`. Do not use it for a first start with real people as it is.
5. Check it on a test copy, or on the copy in use before opening. Use a department and a staff counter with nobody waiting or being served there (for a counter that serves all departments: nobody in the whole branch), because staff can only "call next" and would otherwise call and hold someone else. If there is no such counter, use a test copy. Add two walk-ins for that department, call the first, hold, recall. It worked when the first is next again. Then, before opening, cancel both test walk-ins as admin under Admin → Live queues, and see that neither is listed there.

## Database
No change. Tokens held at the time of the restart keep their place when recalled by the new version. Tokens that were recalled before the update keep the later place they got then.

## Servers
No change.

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Place of a recalled held customer, during the first day | Ahead of everyone in the same group (appointment or not) who joined later | Even 1 case where a later arrival in the same group is served first |
| Place of a recalled skipped customer | At the back of their group | Even 1 case where they move ahead of people who were already waiting |
| Errors in the app log on hold, recall or the customer's token page | 0 | 1 or more that repeats and did not happen before the update |

## Undo
1. Stop the app with `Ctrl+C`.
2. In the same folder run `git checkout <version noted in step 1>`.
3. Start it as before (step 4). This takes one restart, expected to be a few minutes (not measured). No data is lost. Held customers recalled after going back are sent to the back again.
4. This leaves the folder on a detached HEAD. When the fix is released again, run `git checkout master` before the `git pull` in step 3.

## Afterwards
- After the first busy day, ask staff whether held customers came back in the right order, and whether anyone held for a long time caused complaints. If so, decide on a time limit for holds as a separate change.
