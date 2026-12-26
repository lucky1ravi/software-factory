# Release: Bench Tracker starts, with sign-in, user management, a change log and CSV downloads

## In short
This is the first release of Bench Tracker: sign-in with an authenticator code, three roles, user management, a filtered change log and two CSV downloads. The repository shows no running installation (`infra/README.md` says the AWS files were never applied), so no existing data is at stake, but the AWS setup, the setup task and the screens in a real browser are untried. There is no earlier version to go back to: undo means stopping the app, which keeps the database, and releasing a corrected version.

## What people notice
- Admins: a temporary password from the person who ran setup, then their own password, an authenticator app and 10 recovery codes; then user management and the change log.
- Recruiters and delivery managers: the same first sign-in, then a home page with name, role and sign-out.
- Developers with a local database from the starter: its old passwords no longer work (the password hashing changed).
- Everyone else: nothing.

## Before
- [ ] **Not done:** a person adds browser and accessibility checks for user management and the change log to `e2e/journey.spec.ts`, in place of the removed lines.
- [ ] **Not done:** check by hand, on staging, REQ-5.b, 11.b, 12.d, 19.a, 22.b, 22.c, 23.b, 24.c, 27.a, 31.a and 31.b (step 6). Include phones at 360 px and the "Reset authenticator" dialog.
- [ ] **Not done:** run the load tests from the design's Targets (step 7). Confirm or change the 4 calculation places and 50 waiting tries.
- [ ] **Not done:** restore a backup into the test environment, and set up an outside check with an alarm on the app's address (steps 8 and 9).
- [ ] **Partly done:** first-admin settings. `FIRST_ADMIN_EMAIL`, its variable and its line in `example.tfvars` are removed, so AWS creates no first user. Local runs and CI are unchanged. **Still there:** `random_password.first_admin` and `FIRST_ADMIN_PASSWORD` in `infra/secrets.tf` and the output `first_admin_password_secret` in `infra/outputs.tf`. The app does not use the password without the email. I did not remove a secret's definition. Before the first `terraform apply`, a person can remove `secrets.tf` lines 5 to 10 and 17 and that output, which deletes nothing that exists.
- [ ] **Done in `infra/setup.tf`, never applied or validated:** the setup secret, its read right and the one-off task. The secret is named per environment (`bench-tracker-staging/setup-passwords`, `bench-tracker-production/setup-passwords`), so both can share one account. A person runs `terraform validate` in `infra/` before the first apply.
- [ ] **Not done:** 8 different temporary passwords, the setup task, and both admins signing in (steps 3 to 5, and again in step 11).
- [ ] The person who approves accepts the monthly AWS cost (`infra/README.md`: about US$80 for each environment with one copy and firewall, which is what this plan sets up, so about US$160 for both; the design's estimate for both is about US$137).
- [ ] An AWS account, Terraform 1.9 or newer, the AWS CLI, and the GitHub environments, as in `infra/README.md`, "Set it up".
- [ ] The commit to release is on `main` with these `infra/` changes, and its checks `tests` and `journey` have passed (all tests pass).

## Steps
In the commands, `NAME` is `bench-tracker-staging` (later `bench-tracker-production`). Set it first: `NAME=bench-tracker-staging`.

1. Create staging: follow `infra/README.md`, "Set it up", steps 1 to 7 (`terraform apply -var-file=staging.tfvars`). For its step 4 run `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=bench-tracker/staging.tfstate"`. `staging.tfvars` needs no `first_admin_email`. It worked when the apply ends without errors, the alarm mail is confirmed and the GitHub environment has its variables.
2. Release: GitHub, Actions, Release, Run workflow, environment `staging`, version = the full commit. It worked when the run is green, including the readiness check and the scan.
3. Point the setup task at that commit, in `infra/`: `terraform apply -var-file=staging.tfvars -var="setup_image_tag=<full commit>"`. Read the list first: only `aws_ecs_task_definition.setup` should be replaced. If anything else would be deleted or replaced, answer no.
4. Write `passwords.json` outside the repository: one JSON object from email to password, 8 different passwords of 12 to 128 characters, for `helen.okafor`, `daniel.reyes` (admins), `lena.fischer`, `nadia.kowalski`, `hannah.cohen`, `fatima.elamrani`, `marco.silva` and `owen.price` (starts deactivated), each `@example.com`. Keep the passwords somewhere safe to hand out. Then `aws secretsmanager put-secret-value --secret-id $NAME/setup-passwords --secret-string file://passwords.json > /dev/null && rm passwords.json`.
5. Run setup:
   - `NET=$(aws ecs describe-services --cluster $NAME --services app --query 'services[0].networkConfiguration' --output json)`
   - `TASK=$(aws ecs run-task --cluster $NAME --task-definition $NAME-setup --launch-type FARGATE --network-configuration "$NET" --query 'tasks[0].taskArn' --output text)`
   - `aws ecs wait tasks-stopped --cluster $NAME --tasks $TASK`
   - `aws ecs describe-tasks --cluster $NAME --tasks $TASK --query 'tasks[0].[containers[0].exitCode,stoppedReason]'`
   - `aws logs tail /$NAME --log-stream-name-prefix setup --since 15m`

   It worked only when the exit code is 0 **and** the log says `Setup made 8 users.` `There are users already, so setup changed nothing.` also exits 0: then stop and find out who created them. On a refusal, correct the secret (step 4) and run again. When it has worked: `aws secretsmanager delete-secret --secret-id $NAME/setup-passwords --force-delete-without-recovery`. Right afterwards, **both admins sign in**, set their own password and authenticator and keep their recovery codes.
6. Try staging (UAT) and do the hand checks from "Before". It worked when the admins see all 8 users, the change log shows System entries for them, and a recruiter sees no admin links.
7. Load tests on staging: 30 people at once with 100,000 log entries (lists, page and saves: 95% under 500 ms; CSV under 10 s); 10 sign-ins at once (95% of steps under 2 s, no 503); 300 wrong tries at once for one email, then for 300 unknown emails (admin's user list under 2 s, one lock entry, correct password refused during the lock). These tests still have to be written. The web firewall's limit per address may block them, and their log entries can never be removed.
8. Backup trial on staging: `aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier $NAME --target-db-instance-identifier $NAME-restore-test --use-latest-restorable-time --db-subnet-group-name $NAME --no-publicly-accessible`, then `aws rds wait db-instance-available --db-instance-identifier $NAME-restore-test`. This shows only that a restore completes. The database is private and `infra/` gives no way in to read the copy, so a person has to arrange that to check the rows. Delete the copy afterwards (it costs money), and only that one.
9. Set up an outside check on the `PRODUCT_URL` path `/actuator/health/readiness` with an alarm. `infra/` has none. See it send an alarm once.
10. Sign off: Actions, **UAT sign-off**, with the full commit, `passed` or `failed`, and one line on what was tried. Go on only with `passed`.
11. Production: **1 copy only.** Sign-in sessions are kept in each copy's memory and the load balancer does not keep a person on one copy, so with 2 copies sign-in fails at random. In `production.tfvars` set `environment = "production"`, `task_count = 1` and, if staging is in the same account, `create_github_provider = false`. In the GitHub environment `production` set `TASK_COUNT` to `1`. This replaces the 2 that `infra/README.md` gives. **It also drops the database standby** (`database.tf` turns it on only above 1 copy), so a failure of the database or its zone means an outage. A restart or release signs everyone out.
    - **Before anything else in Terraform,** switch the same `infra/` folder to production's state, with the bucket from step 1: `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=bench-tracker/production.tfstate"`. Use this in place of the `init` in `infra/README.md`. **Never choose `-migrate-state`:** it carries staging's state into production, and the apply would then replace staging's resources.
    - Then repeat steps 1 to 5 for production: `production.tfvars`, Release environment `production`, `NAME=bench-tracker-production`, the same commit and **new** passwords. In the first apply's list, everything should be new. If anything would be changed, replaced or deleted, or is named `bench-tracker-staging`, answer no.
    - Then step 9 for production.
    - Before **any later staging apply**, switch back: `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=bench-tracker/staging.tfstate"`. Before a later production apply, run the production `init` again.
12. Hand each user their temporary password. It does not expire, and whoever has it can take the account until it is first used.

## Database
The app creates its tables at the first start on an empty database. The new step, `V4__users_and_change_log.sql`, adds two roles, length limits, a unique email regardless of capitals and new change log columns. It changes and removes no rows, and there are none yet. Terraform keeps backups for 7 days; production has deletion protection.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| App task definition (`app.tf`) | `FIRST_ADMIN_EMAIL` removed | Otherwise a start creates a user and setup creates nobody |
| Variable `first_admin_email`, line in `example.tfvars` | Removed | No longer used |
| Secret `<name>/setup-passwords` | New, filled by hand, deleted after setup | Temporary passwords stay out of Terraform's notes |
| Task definition `<name>-setup`, variable `setup_image_tag` | New, started by hand | Creates the first users |
| Inline policy on the execution role | New: may read that one secret | So the setup task can start |
| `infra/README.md` | First-password text updated | It no longer applied |

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Alarm `server-errors` (more than 10 server errors in 5 minutes) | Silent | It fires and the log shows errors in the app. "The app is busy" (503) during a burst of sign-ins is intended |
| Alarm `unhealthy` (an unhealthy copy for 3 minutes) | Silent | It stays on for more than 10 minutes |
| Alarm `database-space` (under 2 GiB free) | Silent | Don't go back: find what fills it |
| Outside check | Answers | It fails for more than 10 minutes |
| Sign-in | Each step under 2 s; refusals and 15-minute locks happen after wrong tries | Users with correct details can't sign in, and no lock or flood explains it |
| Access | Only admins see users and the log; a deactivated user is out at their next action | At once, if either is not so |

## Undo
1. Stop the app: `aws ecs update-service --cluster $NAME --service app --desired-count 0`, then `aws ecs wait services-stable --cluster $NAME --services app`. This takes minutes (not measured). Nobody can use the app; the database and its entries stay.
2. Release a corrected commit through the same Release workflow (staging, UAT, then production). The workflow sets the number of copies again.
3. Don't go back to the bare starter on this database: it doesn't know the new roles. Don't run `terraform destroy` on production.
4. Nothing is lost by stopping. Users and log entries made by a faulty version stay, because neither can be deleted.

## Afterwards
- After setup: check that the setup secret is gone. A later `terraform apply` creates it again, empty, which is harmless. Run the matching `terraform init -reconfigure` first (step 11).
- Before production ever gets 2 copies: shared or sticky sessions, in a later release.
- In a later release: remove `setup.tf` and the unused first-admin password, if still there.
- Before any real person's data: rules for deleting data, a limit per sender for sign-in tries, another look at "no early unlock" and at temporary passwords that never expire, and a security test by people.
- Not checked here: nothing was run, and I did not read the `FirstAdmin` code. That it does nothing without `FIRST_ADMIN_EMAIL` comes from the task list; step 5 shows it.
