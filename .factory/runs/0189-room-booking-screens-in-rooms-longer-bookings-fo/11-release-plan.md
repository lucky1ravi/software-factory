# Release: rooms show a video screen, and the office manager can book 3 hours

## In short
This releases the screen mark and its filter, 3-hour bookings for the office manager, the booking-limit message in the booking box, and local runs without two unused settings. The risk is low: one database change adds a column and widens one rule, without changing any row. You can go back to the older version and leave the database as it is, but this has not been tried yet.

## What people notice
- Everyone: is signed out by the release and signs in again. Anything half typed is lost. A page that stays open shows the old screens until it is reloaded.
- Staff: see "Video screen" on rooms that have one, can tick "Only rooms with a screen", and are told at once when they already have 3 bookings to come.
- Office manager: the same, can book up to 3 hours, and sets each room's screen. All existing rooms start with no screen.
- Person running the app on their own computer: `APP_SECRET_KEY` and `FIRST_COMPANY` are no longer asked for.

## Before
**Which case are you in?** According to `infra/README.md`, the AWS setup has never been applied to a real account. I can't see any running installation.
- **A. It runs on a computer with Docker** and holds data: follow steps A.
- **B. It runs on AWS** (set up since that note was written): follow steps B, and steps T for the trial copy.
- **C. It runs nowhere:** there is no older version to go back to. Either start this version with `docker compose up --build` as in `README.md`. Or set up AWS with steps 1 to 7 of `infra/README.md`, for staging and for production (this costs money), and then follow B2, B3, in B5 only the **UAT sign-off**, B6 and B7. In B7 there is nothing from before to compare with: sign in and see that the three starting rooms are there.

These releases don't move data from a computer to AWS.

- [x] `.github/workflows/ci.yml` no longer writes `APP_SECRET_KEY` (checked in the file).
- [x] Step 1 of `README.md` no longer names `APP_SECRET_KEY` (checked in the file).
- [ ] Someone updates `README.md` under "The office's rules": it still says one booking is at most 2 hours, also for the office manager. It is now 3 hours for the manager. This does not stop the app.
- [ ] Not done: tell people when the release happens, that they will have to sign in again, and pick a quiet time.
- [ ] Not done: check that a room given a screen still has it after a restart (step A3 or B3).
- [ ] Not done: on a phone or a 360 px wide window, tick "Only rooms with a screen" and read "Video screen" without scrolling sideways (step A3 or B3).
- [ ] Not done: with 3 bookings to come, cancel one, open the booking box again, and see that the limit message is gone and booking works (step A3 or B3).
- [ ] Not done: time the database change with 10,000 invented bookings, target under 1 second (step A2; in case B steps T). The task list says "on staging", but the AWS database can't be reached from outside, so do it on a trial copy on a computer, also in case B.
- [ ] Not done: on staging, load-test the day view, the screen change and booking with signed-in invented accounts, 95% under 500 ms, 25 people at once. `e2e/load.mjs` does not sign in, so it does not cover this. A person has to bring a test for it, or decide to release without it.
- [ ] Not done: check that the older version still starts and works on the changed database (step A2, or in case B steps T and B4).
- [ ] Write down the two full commits: OLD (running now) and NEW (this release). In case B, NEW is on `main` with the checks `tests` and `journey` green.

## Steps

### A. On a computer with Docker (run in the app's folder, a git checkout)
1. Back up: `git rev-parse HEAD` (this is OLD), then `docker compose exec -T database pg_dump -U owner -d product -Fc > ../before-screens.dump`. It worked if the command ends without an error and the file is not empty. Keep the `APP_SECRET_KEY` line in your `.env`: the old version does not start without it.
2. Try it on a separate copy first. These commands were not run here.
   - `git fetch`, `git worktree add --detach ../rooms-trial HEAD`, `cp .env ../rooms-trial/`, `docker compose stop` (the app is away from now on, and the port is free), `cd ../rooms-trial`.
   - Start the old version in its own project, with its own database: `docker compose -p rooms-trial up -d --build`. Wait until http://localhost:8080 answers.
   - Load the backup into the emptied trial database: `docker compose -p rooms-trial stop app`, `docker compose -p rooms-trial exec -T database dropdb -U owner product`, `docker compose -p rooms-trial exec -T database createdb -U owner product`, `docker compose -p rooms-trial exec -T database pg_restore -U owner -d product < ../before-screens.dump`. Keep `-p rooms-trial` on every one of these: without it they can hit other data.
   - Add 10,000 past bookings: `docker compose -p rooms-trial exec -T database psql -U owner -d product -c "INSERT INTO booking (room_id, user_id, title, starts_at, ends_at) SELECT r.id, u.id, 'Invented', t, t + interval '30 minutes' FROM generate_series(timestamptz '2020-01-01', timestamptz '2020-01-01' + interval '9999 hours', interval '1 hour') t, (SELECT id FROM room WHERE removed_at IS NULL ORDER BY id LIMIT 1) r, (SELECT id FROM app_user ORDER BY id LIMIT 1) u"`. It answers `INSERT 0 10000`.
   - Upgrade the copy: `git checkout --detach NEW`, `docker compose -p rooms-trial up -d --build`, `docker compose -p rooms-trial logs app`. The log says one migration was applied, now at version v6, with its execution time (under 1 second).
   - As the manager, give a room a screen and book 3 hours. Then go back: `git checkout --detach OLD`, `docker compose -p rooms-trial up -d --build`. The old version starts, you can sign in, and the 3-hour booking shows and can be cancelled.
   - `docker compose -p rooms-trial stop`, then `cd` back to the app's folder. If anything failed, run `docker compose start` and stop here.
3. Release: `git checkout --detach NEW`, `docker compose up -d --build`. `docker compose logs app` shows the move to v6 and no errors. Sign in: rooms, people and bookings are as before, and no room has a screen. Then:
   - Give a room a screen, run `docker compose restart app`, sign in again: the screen is still there.
   - Do the 360 px check and the cancel-and-reopen check from "Before".

### B. On AWS
`NAME` is the environment's variable `AWS_NAME`. `REPO` is `owner/name` on GitHub.
1. Find OLD on staging and on production: `aws ecs describe-services --cluster NAME --services app --query 'services[0].taskDefinition' --output text`, then `aws ecs describe-task-definition --task-definition THAT_ARN --query 'taskDefinition.containerDefinitions[0].image' --output text`. The part after `:` is the commit. For production's OLD, `gh api "repos/REPO/commits/OLD/statuses?per_page=100" -q '.[] | .context + " " + .state'` shows `staging success` and `uat success`. Without them the workflow refuses to go back to it (unless `SKIP_STAGING` or `SKIP_UAT` is set).
2. Release to staging: GitHub, Actions, **Release**, Run workflow from `main`, `environment` = `staging`, `version` = NEW. The run is green.
3. On staging, give a room a screen, then `aws ecs update-service --cluster NAME --service app --force-new-deployment` and `aws ecs wait services-stable --cluster NAME --services app`. Sign in again: the screen is still there. Do the 360 px check, the cancel-and-reopen check and the load test from "Before". Book 3 hours as the manager.
4. Try going back: run **Release** to `staging` with `version` = staging's OLD. The old version starts, you can sign in, and the 3-hour booking shows.
5. Run **Release** to `staging` with `version` = NEW again. The screen mark is still there. Then **UAT sign-off** for NEW with **passed**.
6. Back up production: `aws rds create-db-snapshot --db-instance-identifier NAME --db-snapshot-identifier NAME-before-screens`, then `aws rds wait db-snapshot-available --db-snapshot-identifier NAME-before-screens`. Restoring a snapshot has not been tried. Try it once if the data matters (`README.md`, "Before real users").
7. Release to production: **Release**, `environment` = `production`, `version` = NEW. The run is green. Until then the old version also runs, so wait before setting screens or booking 3 hours. Then sign in and compare rooms, people and your bookings with before.

### T. Trial copy for case B (on a computer with Docker, before B2)
It holds only invented data; nothing comes from AWS. These commands were not run here.

1. Find OLD on production as in B1. Nothing else may be using port 8080.
2. In the app's folder (a git checkout): `git fetch`, `git worktree add --detach ../rooms-trial OLD`, `cd ../rooms-trial`, `cp .env.example .env`. `git rev-parse HEAD` shows OLD.
3. Fill in `.env` with made-up values: `DB_OWNER_PASSWORD`, `DB_APP_PASSWORD`, `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` (at least 12 characters). Also fill in `APP_SECRET_KEY` with a value from `openssl rand -base64 32`, adding the line if it is missing: an older version does not start without it.
4. Start the old version: `docker compose -p rooms-trial up -d --build`. Sign in at http://localhost:8080 as that manager. `docker compose -p rooms-trial logs app` shows the database at version v5, not v6. If it shows v6, OLD is wrong: stop here.
5. There is no backup to restore. Add the 10,000 bookings with the `INSERT` command in A2. It answers `INSERT 0 10000`.
6. Upgrade: `git checkout --detach NEW`, `docker compose -p rooms-trial up -d --build`, `docker compose -p rooms-trial logs app`. The log says one migration was applied, now at version v6, with its execution time (under 1 second).
7. As the manager, give a room a screen and book 3 hours. Go back: `git checkout --detach OLD`, `docker compose -p rooms-trial up -d --build`. The old version starts, you can sign in, and the 3-hour booking shows and can be cancelled.
8. `docker compose -p rooms-trial stop`, then `cd` back to the app's folder. If anything failed, don't release.

## Database
`V6__screens_and_longer_bookings.sql` runs by itself when the new version starts, in one transaction.
- `room` gets `has_screen`, "no" for every room.
- The rule on `booking` for at most 2 hours becomes `booking_length`, at most 3 hours. The app holds staff to 2.
- No row is changed or deleted. Calls on rooms and bookings wait while it runs. The target is under 1 second with 10,000 bookings; this is not timed yet (step A2 or steps T).
- The old version works with the changed database according to the design: rooms it adds get "no screen", and it only makes bookings of up to 2 hours. Step A2, or steps T and B4, try it.
- If the change fails, nothing of it is saved and the new version does not start. On AWS the old version keeps running. On a computer, go back as under "Undo".

## Servers
No change. The AWS settings still pass `FIRST_COMPANY` and a key that the app ignores.

## Watch
For the first hour, and again at the end of the first working day.

| What | Normal | Go back when |
| --- | --- | --- |
| `/actuator/health/readiness` | Answers 200 | It does not answer 200 for 5 minutes after the start |
| Server errors (AWS alarm `NAME-server-errors`; on a computer `docker compose logs app`) | 0. Refusals (400, 401, 403, 409) are normal | More than 10 answers with a 5xx code in 5 minutes, or signing in, the day view or booking keeps failing |
| AWS alarm `NAME-unhealthy` | Quiet once the release has finished | It is still on 5 minutes after the release finished |
| Rooms, people, bookings | The same as before. No room has a screen until the manager sets it | One is missing or changed and nobody did it in the app |
| Longest new booking | Staff 2 hours, office manager 3 hours | A staff member gets a booking over 2 hours |
| AWS load balancer, target response time, 95th percentile | Under 500 ms | Over 500 ms for 15 minutes, not counting the first 10 minutes |

## Undo
The database stays as it is. Don't put the 2-hour rule back and don't delete 3-hour bookings.

1. On a computer: `git checkout --detach OLD`, then `docker compose up -d --build`. If the `APP_SECRET_KEY` line was removed from `.env`, add it again first, with a value from `openssl rand -base64 32`; the app doesn't use it.
2. On AWS: run **Release** with the same `environment` and `version` = OLD. The image is already built. I have no measured time; the workflow stops after 40 minutes at the latest.
3. What is lost: no saved data. Everyone signs in again. Screen marks are hidden but kept. 3-hour bookings stay and can be cancelled, but the manager can't make new ones over 2 hours.
4. Only if data was damaged (not expected from this change). Everything saved after the backup is lost.
   - On a computer: `docker compose stop app`, `docker compose exec -T database psql -U owner -d postgres -c "ALTER DATABASE product RENAME TO product_damaged"`, `docker compose exec -T database createdb -U owner product`, `docker compose exec -T database pg_restore -U owner -d product < ../before-screens.dump`, then start OLD as in 1.
   - On AWS: `aws rds restore-db-instance-from-db-snapshot --db-instance-identifier NAME-restored --db-snapshot-identifier NAME-before-screens --db-subnet-group-name NAME --no-publicly-accessible` makes a second database and leaves the first. The repository does not describe how to connect the app to it, so get help from someone who runs Terraform.

## Afterwards
- After the release: the office manager marks the rooms that have a screen.
- After a week without going back: remove the trial copy (`docker compose -p rooms-trial down -v`, then `git worktree remove --force ../rooms-trial`), and the `APP_SECRET_KEY` line in your own `.env`. Delete the backup file or snapshot when you no longer want it.
- A later release: remove the unused `APP_SECRET_KEY` and `FIRST_COMPANY` from `infra/`, and the other unused settings from the local-run files.
