# Release: positions and a shared skills list in Bench Tracker

## In short
Recruiters, delivery managers and admins get Positions and Skills screens, filters and a CSV download. Risk is low for the data (the database only gets three new tables, and there are no new settings or keys), but the number of app copies is set to 1: production set up as `infra/README.md` says goes from 2 to 1, so if that copy stops, the app is down until AWS has started another. You can go back by releasing the previous commit, which keeps 1 copy and loses nothing entered, but try that on staging first (steps 3 and 5), because nothing has tested it yet.

## What people notice
- Everyone signed in: they are signed out during the release and lose anything typed but not saved. They sign in again and reload the page.
- Recruiters and admins: new "Positions" and "Skills" links. They add and edit positions and add skills; only the admin renames a skill.
- Delivery managers: the same links. They view and download positions and add skills.
- Admins: the change log filter also offers "Position" and "Skill".
- The old "Member" role: nothing.
- Anyone who has the new screens open while the release runs may see "could not load" for a moment.

## Before
- [ ] Release person: find out whether Bench Tracker is running. The repository shows no running installation. If none runs, follow "First release" under Steps.
- [ ] Release person: have these changes on `main`, with the checks `tests` and `journey` passed. Note the full commit (NEW).
- [ ] Release person, if it runs: note the commit running now (OLD), for staging and for production. NAME is the environment's `AWS_NAME`. The image tag this prints is the commit: `aws ecs describe-task-definition --task-definition "$(aws ecs describe-services --cluster NAME --services app --query 'services[0].taskDefinition' --output text)" --query 'taskDefinition.containerDefinitions[0].image' --output text`
- [ ] Release person: check that going back to OLD is allowed: `gh api "repos/OWNER/REPO/commits/OLD/statuses" -q '.[] | [.context,.state] | @tsv'`. For the production OLD, the newest `staging` and `uat` lines must say `success`, unless `SKIP_STAGING` or `SKIP_UAT` is set. Otherwise the Release workflow refuses to go back: do not release to production until step 3 has fixed this and you have checked again.
- [ ] Release person: set the GitHub variable `TASK_COUNT` to `1` in each environment. Sessions live in one copy's memory and the load balancer doesn't keep a person on one copy, so with 2 copies people are thrown out. `infra/README.md` still says 2. Don't change `task_count` in the `.tfvars` file for this: in production that would also switch off the database standby.
- [ ] Release person: pick a quiet time and tell users to save their work first and to sign in again afterwards.
- [ ] Everyone who tries it: use made-up data only. The app can't delete positions or skills.

## Steps
1. Staging: GitHub, Actions, **Release**, Run workflow, `staging`, version NEW. It worked when the run is green and `curl -sSf PRODUCT_URL/actuator/health/readiness` answers.
2. Check the database change: `aws logs tail /NAME --since 30m --filter-pattern '"Successfully applied"'` shows a line ending at version v5.
3. Try the way back on staging: run **Release** with version OLD (the commit production runs), check the address answers, sign in and open the change log. Note how long the run took. If the check under Before found no `success` for OLD, a person now tries OLD on staging, then run GitHub, Actions, **UAT sign-off**, commit OLD, `passed`. Then release NEW again. If OLD does not start or does not pass, stop: don't release to production.
4. A person tries staging, on a phone or a 360 px wide window too, because the build logs record no look at these screens in a real browser. Add a skill; add a position with 10 skills and long values; edit it in two tabs (the second save must be refused); rename the skill; filter; download the CSV. Sign in as a delivery manager: no add or edit of positions, and no rename.
5. Try the way back on staging again, now with the made-up positions and skills from step 4 in the database: run **Release**, `staging`, version OLD. Check the address answers, sign in, and open User management and the change log with "Any kind": both must work, with the position and skill entries in the log. Then run **Release**, `staging`, version NEW, and check that the positions and skills are still there. If anything here fails, stop: don't release to production.
6. GitHub, Actions, **UAT sign-off**, commit NEW, `passed`.
7. Production, if it has data: make a snapshot: `aws rds create-db-snapshot --db-instance-identifier NAME --db-snapshot-identifier NAME-before-m2`, then `aws rds wait db-snapshot-available --db-snapshot-identifier NAME-before-m2`.
8. Try the snapshot in a separate database (AWS charges while it exists): `aws rds restore-db-instance-from-db-snapshot --db-instance-identifier NAME-try --db-snapshot-identifier NAME-before-m2 --db-subnet-group-name NAME --no-publicly-accessible`, then `aws rds wait db-instance-available --db-instance-identifier NAME-try`. This shows that it restores, not what is in it. Remove only the trial copy: `aws rds delete-db-instance --db-instance-identifier NAME-try --skip-final-snapshot`.
9. If there is an OLD, first run the `gh api` check under Before for it again. If its newest `staging` or `uat` line is not `success` (and that check is not skipped), stop: the way back would be refused. Then run **Release**, `production`, version NEW. It worked when the run is green and the health address answers.
10. On production, reload, sign in, and open Positions, Skills, User management and the change log. Press "Download CSV" on Positions; before anyone has added a position, the file has only the header row. Don't add test positions or skills here.

**First release** (nothing runs yet): follow "Set it up" in `infra/README.md`, including the one-off creation of the users, with `TASK_COUNT` 1. Release NEW to staging, do steps 4 and 6, then release NEW to production. Skip steps 3, 5, 7 and 8: there is no earlier version or data.

**On your own computer instead**, new installation (no `.env`, no data): copy `.env.example` to `.env`, fill it in, then `docker compose up --build`.

**Upgrading on your own computer**: keep your `.env`. Don't copy `.env.example` over it: a new `APP_SECRET_KEY` stops people signing in, and new database passwords stop the app connecting to the existing database.

1. Note the commit you run now (OLD), and back up the settings: `cp .env .env.before-m2`. Keep that copy private and out of Git.
2. If the database is stopped, start it: `docker compose up -d database`.
3. Take the dump before NEW starts: `docker compose exec -T database pg_dump -U owner -d product -Fc -f /tmp/before-m2.dump`, then `docker compose cp database:/tmp/before-m2.dump .`. Go on only if both commands succeed.
4. `git checkout NEW`, then `docker compose up --build`. It worked when you can sign in at http://localhost:8080 and see "Positions".

Way back: `docker compose stop app`, `git checkout OLD`, then `docker compose up --build` with the same `.env`. No restore is needed, and the new tables stay. This has not been tried: if OLD does not start, return to NEW and get help. Keep the dump, and never run `docker compose down -v`, which deletes the database.

## Database
`V5__positions_and_skills.sql` runs by itself when the new version starts. It creates `skills`, `positions` and `position_skills`, with row level security and rights for the app's login. It changes no existing table or row and fills nothing in. The tables are empty, so it should take very little time whatever the amount of other data (not timed). The old version doesn't use these tables and keeps working while the new one starts.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Number of app copies (GitHub variable `TASK_COUNT`, takes effect with the next Release run) | Set to 1. Production set up as `infra/README.md` says goes from 2 to 1; an environment already at 1 stays. Going back keeps 1. | Sessions live in one copy's memory, so with 2 copies people are thrown out |

What one copy means: if it stops or hangs, nobody can use the app until AWS has started a new one (time not measured), and everyone has to sign in again and loses anything not saved. During a release, the new copy still starts before the old one stops. The database and its standby don't change.

## Watch
For the first hour, then the next working day. AWS mails the alarms to the alarm address.

| What | Normal | Go back when |
| --- | --- | --- |
| Alarm `NAME-server-errors` (server errors from the app) | 0 | More than 10 in 5 minutes after the release has finished, and they continue |
| Alarm `NAME-unhealthy` | 0 unhealthy copies | It stays above 0 for 3 minutes after the release has finished |
| `aws logs tail /NAME --since 1h --filter-pattern '"A database call failed"'` | No lines | The same action (saving or opening) fails 3 times in a row |
| Sign-in, User management, change log, after a page reload | Work as before | Any of them fails for more than one person |
| Opening or filtering Positions | Target: under 500 ms | It takes more than 3 seconds, again and again |

These are not reasons to go back: refusals the app is built to give (a future date, a skill that exists, someone else saved first, no right to a page), "could not load" or being signed out during the release, and empty lists at the start.

## Undo
1. GitHub, Actions, **Release**, the same environment, version OLD. The image already exists, so it isn't built again. The time is what you noted in step 3; the workflow stops after 40 minutes at most.
2. Check `curl -sSf PRODUCT_URL/actuator/health/readiness`, then tell users to reload and sign in.
3. What is lost: no data. Positions and Skills disappear until NEW is released again, and their entries stay in the change log under "Any kind". Leave the new tables where they are and don't restore the snapshot: a restore would lose what was entered since. The snapshot is only for damaged data; restore it into a new database, never over the live one. The repository has no steps for moving the app to a restored database, so get help for that.
4. First release only (no OLD): stop the app with `aws ecs update-service --cluster NAME --service app --desired-count 0`. The data stays.

## Afterwards
- After a week without trouble, decide whether to keep the snapshot `NAME-before-m2`; it costs storage.
- Correct "2 for production" in `infra/README.md` and `production.tfvars` advice in a later change, keeping the database standby in mind.
- Before any real person's data is used: a time limit for the change log and a job that deletes (P5 in the data design).
- The CSV download is built in memory and, by the build log, would fail above about 65,000 matching positions. The design expects at most 2,000.
