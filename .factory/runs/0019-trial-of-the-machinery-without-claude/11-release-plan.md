# Release: a customer recalled from hold keeps their place

## In short
A customer who was on hold now returns to their old place in the queue, while a skipped customer still goes to the back. Risk is low: one condition, with no change to the database or settings. You can go back by starting the previous version, and no data is lost.

## What people notice
- Customers on hold: when recalled, they are served in their old place, often next. Those recalled before the release keep the later place; those still on hold get the old place.
- Other waiting customers: a recalled customer who came earlier is now ahead of them.
- Staff: a recalled customer can be called at once, by any counter that serves that queue. Recall only when the customer is back.
- Everybody, during the restart: the app can't be reached. Tokens and logins stay if the database and `JWT_SECRET` stay the same, and live screens reconnect by themselves.

## Before
- [ ] Person releasing: find where the app runs and how it is started. The app's documents describe no live installation. If there is none, skip step 2 and the `git pull` in step 3: get the code with `git clone https://github.com/lucky1ravi/smart-queue`, make the check in step 3 and start it as in step 4.
- [ ] Person releasing: make sure the merged change is in the branch you release from. In a separate, fresh copy of it, run `cd backend && mvn test`. Go on only with no failures and no errors.
- [ ] Person releasing: in the running installation's folder, write down the current version with `git rev-parse HEAD`. You need it to go back.
- [ ] Manager: tell staff to recall a held customer only when the customer is back.
- [ ] Person releasing: pick a quiet moment, ideally outside opening hours.
- [ ] Only for a first start with real customers: set `JWT_SECRET` and `SEED_DEMO=false`, start with an empty database and use HTTPS (`docs/configuration-and-security.md`, "Before using it for real"). `docker-compose.yml` has a placeholder secret and leaves demo accounts on.

## Steps
1. Ask staff to finish the customers at their counters and pause. It worked when no counter is calling or serving.
2. Stop the app with `Ctrl+C` where it runs. It worked when http://localhost:8080 (or your address) no longer loads. Never run the old and new version at the same time.
3. In the same folder, run `git pull`. Then run `grep -n "a held customer keeps their place" backend/src/main/java/com/smartqueue/service/QueueService.java`. It worked when one line is shown. Keep the folder: the default database is in `backend/data`.
4. Start it the way it was started before, with the same settings:
   - Default database: `./run-local.sh`
   - PostgreSQL: `cd backend && mvn spring-boot:run -Dspring-boot.run.profiles=postgres` (the prediction service starts separately, see `README.md`)
   - Docker: `docker compose up --build` (the documents say these images were never built, so try the build on another machine first)

   It worked when the login page loads, staff can sign in, and today's waiting and held tokens are still there.
5. At the next real hold, recall the customer. It worked when they are listed ahead of everyone who came after them. Appointment customers still come before walk-ins.

## Database
No change. Existing tokens keep their stored place. Nothing has to be converted.

## Servers
No change

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Login page and counter screen after the start | Load, with the same tokens as before | They don't load, or tokens are missing |
| Place of a recalled held customer (first day) | Ahead of all later arrivals of the same kind | 1 case where they are behind a later arrival who wasn't skipped or transferred |
| Place of a recalled skipped customer | At the back (behind walk-ins; an appointment stays ahead of walk-ins) | 1 case where they get their old place back |
| Errors when pressing Recall | 0 | 1 error that repeats on a second try |

## Undo
1. Stop the app with `Ctrl+C`.
2. In the same folder, run `git checkout <version written down before>`.
3. Start it as in step 4. This takes one restart (not timed). No data is lost. Customers already recalled keep the place they have, and later recalls from hold go to the back again.

## Afterwards
- After the first day, ask staff whether recalled customers were called before they were back at the counter area.
- Follow-up task: while a token is on hold, the customer's page still estimates the wait as if they would join at the end, so it shows too long a wait.
- The API and browser tests were not run for this change. Run `python3 tests/api_test.py` and `node tests/ui_test.js` later, only against a test database.
