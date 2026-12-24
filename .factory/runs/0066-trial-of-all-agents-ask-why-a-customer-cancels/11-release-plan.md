# Release: customers are asked why they cancel, and admins see today's counts

## In short
Customers who cancel their own token can give a reason and a note, and admins see today's counts by reason for each branch. The risk is low for the data (two new tables, no existing row changes), but the pages were not tried in a browser and the new tables were not tried on PostgreSQL. You can go back to the old version without losing data; the documentation describes no live installation, so these steps update or start a Docker Compose or local one.

## What people notice
- Customers: "Cancel token" opens a question with a notice, four optional reasons and a note. Without HTTPS (the default with Docker Compose), a reason or note is refused; cancelling without them still works.
- Organization admins: a new section on the dashboard, "Today's cancellations by reason", for every branch. It counts only customers' own cancellations made after the update.
- Staff, walk-in customers and the display board: nothing, apart from a short stop while the app restarts.

## Before
- [ ] A person replaces the "customer cancel via UI" line in `tests/ui_test.js` with the line under `first` in `08-tasks.yaml`. It still expects the old box, so that check fails.
- [ ] A tester, on a throwaway copy started with `./run-local.sh`, runs `python3 tests/api_test.py` and `node tests/ui_test.js`. Neither was run on this version. All checks pass.
- [ ] A tester checks in a browser: "Keep my token" keeps the place; the whole notice is readable at 360 pixels; a token that staff start serving while the question is open gives the reason why it can't be cancelled; a lost connection and "Reconnect"; the dashboard section.
- [ ] A tester tries the upgrade on a copy of the data first, because the new tables were never created on a real PostgreSQL and the Docker images were never built during development. The copy has its own folder, project name (`sq-rehearsal`), database and port (8081). Keep `-p sq-rehearsal` in every command after the dump. For a new installation there is no data to copy.
  1. In the folder of the running version: `docker compose exec -T db pg_dump -U smartqueue smartqueue > ../smartqueue-copy.sql`. The old version keeps running. The file is not empty; it holds personal data, so keep it protected.
  2. `git clone "$(git remote get-url origin)" ../sq-rehearsal && cd ../sq-rehearsal`. `pwd` ends in `sq-rehearsal` (if not, stop here), and `grep APP_REQUIRE_HTTPS_FOR_REASONS docker-compose.yml` finds the new version's line.
  3. `sed -i 's/"8080:8080"/"127.0.0.1:8081:8080"/' docker-compose.yml`. `grep 8081 docker-compose.yml` shows the new port, reachable from this host only.
  4. `docker volume ls -q | grep sq-rehearsal` prints nothing. Then `docker compose -p sq-rehearsal up -d db`, and `until docker compose -p sq-rehearsal exec -T db pg_isready -h 127.0.0.1 -U smartqueue; do sleep 2; done`. It ends with "accepting connections".
  5. `docker compose -p sq-rehearsal exec -T db psql -v ON_ERROR_STOP=1 -U smartqueue -d smartqueue < ../smartqueue-copy.sql`. It ends without `ERROR`.
  6. Run the command of step 3 under Steps here. All tests pass.
  7. `APP_REQUIRE_HTTPS_FOR_REASONS=false docker compose -p sq-rehearsal up -d --build`. In `docker compose -p sq-rehearsal logs backend` the app has started, without `Error executing DDL`.
  8. `docker compose -p sq-rehearsal exec db psql -U smartqueue -d smartqueue -c "\d token_cancellation" -c "\d cancellation_log"`. Both tables are shown, as in step 7 under Steps. The app answers at `http://localhost:8081` on this host.
  9. When done, in `../sq-rehearsal`: `docker compose -p sq-rehearsal down -v` (this deletes the copy's database only, because of `-p`), then delete the folder and `../smartqueue-copy.sql`.
- [ ] Before real customers use it, the owner accepts or changes these: consent is withdrawn only by contacting the organization (P3); the record of who saved a reason is never deleted (P5); where a branch has one cancellation, the admin can tell whose reason it is.
- [ ] Before real customers use it, whoever runs the installation has: HTTPS in front of the app, with a proxy on a private address that sends `X-Forwarded-Proto`; an encrypted database disk and encrypted backups; TLS from the app to the database; their own `JWT_SECRET`; `SEED_DEMO=false` on an empty database; database and port 5000 closed to others. `docker-compose.yml` as it is does not give this: it serves plain HTTP, has a public `JWT_SECRET`, sets up no database TLS and does not pass `SEED_DEMO` on.
- [ ] The installation notes in `docs/` get these conditions and the steps to correct or erase a reason or note. They are not there yet.
- [ ] Tell the admins: they answer requests to see, correct or erase within 30 days, outside the app, and one customer can push a count up by cancelling repeatedly.

## Steps
These are for Docker Compose. Do them outside opening hours if you can. For a new installation, leave out steps 1, 4 and 5.

1. `git rev-parse HEAD` in the folder of the running version. Write the result down: it is the way back.
2. `git status --short --untracked-files=no`. If it prints nothing, run `git pull`. If it lists files you changed (such as `docker-compose.yml` with your own `JWT_SECRET`), run `git stash push`, then `git pull`, then `git stash pop`. If `pop` prints `CONFLICT`, edit the named file so that it has your values and the new `APP_REQUIRE_HTTPS_FOR_REASONS` line, without the `<<<<<<<`, `=======` and `>>>>>>>` lines, then run `git reset` and `git stash drop`. It worked when `git diff` shows only your own changes and `grep APP_REQUIRE_HTTPS_FOR_REASONS docker-compose.yml` finds the line.
3. `docker run --rm -v "$PWD/backend:/src:ro" maven:3.9-eclipse-temurin-21 sh -c "cp -r /src/pom.xml /src/src /tmp/ && cd /tmp && mvn -B test"`. All tests pass. This needs no Java or Maven on the server, only internet access to download the image and packages.
4. `docker compose build`. It ends without errors; the old version keeps running.
5. `docker compose stop backend`, then `docker compose exec -T db pg_dump -U smartqueue smartqueue > ../smartqueue-before.sql`. The file is not empty. It holds personal data, so keep it protected.
6. `docker compose up -d`. In `docker compose logs backend` the app has started, and there is no `Error executing DDL`. The app can start even when creating a table failed, so also do step 7.
7. `docker compose exec db psql -U smartqueue -d smartqueue -c "\d token_cancellation" -c "\d cancellation_log"`. Both tables are shown, and `token_cancellation` has a foreign key to `queue_token` with `ON DELETE CASCADE`.
8. With a test organization and test customer (branch hours must include now), take a token and cancel it without a reason. It is cancelled, and the admin's dashboard shows 1 more under "No reason given".
9. Take another token and cancel it with a reason over the address customers use. With HTTPS it is cancelled and counted. Over plain HTTP it is refused and the token keeps its place.
10. `docker compose exec -T db psql -U smartqueue -d smartqueue -c "SELECT b.organization_id, b.name, coalesce(c.reason, 'NO REASON') AS why, count(*) FROM token_cancellation c JOIN queue_token t ON t.id = c.token_id JOIN branch b ON b.id = t.branch_id WHERE (c.cancelled_at AT TIME ZONE 'Asia/Kolkata')::date = (now() AT TIME ZONE 'Asia/Kolkata')::date GROUP BY b.id, c.reason ORDER BY 1, 2, 3"`. It shows today's counts by branch and reason (no row means 0). The test branch's rows match its admin's dashboard, reloaded now.

Local installation with `./run-local.sh` instead: do step 1, stop with `Ctrl+C`, run `cp -a backend/data ../smartqueue-data-before`, do step 2, run `cd backend && mvn test && cd ..` (Java 21 and Maven) in place of step 3, start with `./run-local.sh`, then do steps 8 and 9. This script accepts reasons over plain HTTP, so never use it for real customers.

To try reasons with Compose over plain HTTP, with test people only: `APP_REQUIRE_HTTPS_FOR_REASONS=false docker compose up -d`.

## Database
The app creates two new tables at start: `token_cancellation` (reason and note) and `cancellation_log` (who saved them, and when). No existing row or column changes and nothing is filled in for older cancellations, so it should take seconds whatever the amount of data (not measured). The old version works with both tables in place.

## Servers
No change

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Start-up log | No `Error executing DDL` | It appears, or a table is missing in step 7 |
| Cancelling a token | Works; refused only when the token is being served or is already finished or cancelled, or for a reason or note without HTTPS | 1 cancellation that should work fails with a server error |
| Reasons over HTTPS (refusals are not logged): where HTTPS is set up, repeat step 9 at opening and midday on the first day, and after any proxy change | The test cancel with a reason succeeds | It is refused for "secure (HTTPS) connection": first fix the proxy's `X-Forwarded-Proto`; go back only if it is still refused |
| Time to cancel, and to call the next customer | Under 1 second | Repeatedly over 2 seconds, and it was not so before |
| Dashboard counts: at midday and closing on the first day, run step 10 and have an admin reload the dashboard; once, have the test customer of step 8 take a token and, while it is still waiting, sign in as the test organization's admin, open Live queues and press "Cancel" on it, then run step 10 and reload the dashboard again | Each number matches the query; the admin's cancellation changes none | A number still differs after both are run again, the admin's cancellation from Live queues is counted, or another organization's branch is shown |
| Notes | Seen nowhere in the app or its log | 1 note appears on a screen or in the log |

Not a reason to go back: fewer counted than cancelled tokens (admins', midnight and earlier cancellations are left out), many under "No reason given" (the reason is optional, and pages opened before the update send none), or a count of 1.

## Undo
About the time of one image build and a restart, likely a few minutes (not measured).

1. `git status --short --untracked-files=no`. If it prints nothing, run `git checkout <commit from step 1>`. If it lists your own changes, run `git stash push`, then `git checkout <commit from step 1>`, then `git stash pop`. If `pop` prints `CONFLICT`, edit the named file so that it has your values (the old version needs no `APP_REQUIRE_HTTPS_FOR_REASONS` line), remove the `<<<<<<<`, `=======` and `>>>>>>>` lines, then run `git reset` and `git stash drop`. Before you go on, `git diff` shows your own settings, such as your `JWT_SECRET`.
2. `docker compose up -d --build` (local installation: stop with `Ctrl+C`, then `./run-local.sh`).
3. Ask people to reload open pages. A customer page still open from the new version can cancel, but its reason and note are not saved, although its notice says they are.

4. **Only if data is damaged**, restore the backup instead of doing steps 1 to 3 alone. Everything saved since the backup is lost from the running app: tokens, bookings, accounts, ratings, reasons. Tell the branches. The time grows with the size of the data (not measured).
   - Docker Compose, in this order:
     1. `docker compose stop backend`. `docker compose ps` no longer shows it running.
     2. Make an empty database and keep the damaged one under another name: `docker compose exec -T db psql -v ON_ERROR_STOP=1 -U smartqueue -d postgres -c "ALTER DATABASE smartqueue RENAME TO smartqueue_damaged"`, then `docker compose exec -T db createdb -U smartqueue smartqueue`. Neither prints an error.
     3. Load the backup: `docker compose exec -T db psql -v ON_ERROR_STOP=1 -U smartqueue -d smartqueue < ../smartqueue-before.sql`. It ends without `ERROR`. If it stops with one, leave the backend stopped.
     4. Start the old version: do step 1 above, then `docker compose up -d --build`. In `docker compose logs backend` the app has started, and people can log in.
   - Local installation: stop with `Ctrl+C`, do step 1 above, then `mv backend/data ../smartqueue-data-damaged`, `cp -a ../smartqueue-data-before backend/data` and `./run-local.sh`. The app starts and people can log in.

Without a restore nothing is deleted: keep both new tables, with the reasons and notes already saved. Cancellations made while the old version runs are never counted. Do not restore unless data is damaged. Never use `docker compose down -v` on the running installation: it deletes the database.

## Afterwards
- After the first day, compare the dashboard with what the branches saw.
- Once you are sure you won't need it, delete `../smartqueue-before.sql` or `../smartqueue-data-before`. After a restore, also delete the damaged data once nothing is needed from it (`docker compose exec -T db dropdb -U smartqueue smartqueue_damaged`, or `../smartqueue-data-damaged`).
- Set a date for deleting old rows of `cancellation_log`, for a later release.
- Before adding a branch outside India, give each branch its own time zone, in a later release.
