# Release: Room Booking can give today's bookings to Bench Tracker

## In short
Room Booking (app 1 of 2) gets the call `GET /api/apps/bookings/today`, a record of such calls, and the line "Your name and title also show in Bench Tracker." in the Book dialog. The risk is low for booking: the database only gains a table, and without a key every call is refused; the least certain part is the Terraform run, which I could not try. You can go back by releasing the earlier commit; nothing in the database has to be undone.

## What people notice
- Staff and office manager: the new line in the Book dialog. Everyone signed in has to sign in again after the release, and after each restart to set or change the key.
- Bench Tracker users: nothing until Bench Tracker's own release (it comes second).
- Whoever runs the apps: a new secret in each environment (about US$0.40 a month), and no more sample requests in the firewall console.

## Before
- [ ] Not done. Whoever releases: tell people that they will be signed out, and pick a quiet time (the staging checks need India time before 19:00, so that a booking can still be made today).
- [ ] Not done. Whoever releases: find out whether staging and production already run. `infra/README.md` says these files were never applied to AWS; I can't see whether that has changed. Where an environment does not exist yet, follow "Set it up" in `infra/README.md` instead of steps 2 and 3, and there is no earlier version to go back to.
- [ ] Not done. Where it runs: write down the commit that runs now, and check that it has the green checks `tests` and `journey` and, for production, the statuses `staging` and `uat`. Without them the Release workflow refuses to go back to it. If one is missing, stop and get it before releasing.
- [ ] Not done. The merged changes and the `infra/` changes of this release are on `main`, with `tests` and `journey` green.
- [ ] Not done. Whoever runs AWS: Terraform 1.11 or newer, the AWS CLI, `openssl`, the state bucket and both `.tfvars` files; in the shell, `export AWS_REGION=ap-south-1`.
- [ ] Not done. GitHub admin: under Settings, Environments, limit `staging` and `production` to the deployment branch `main`. Check that `gh secret list`, `gh secret list --env staging` and `gh secret list --env production` show no AWS key. The role already trusts only this repository and environment, for short-lived sign-ins. If your GitHub plan has no branch limit, stop and decide this first.
- [ ] Not done. Whoever approves: between CloudFront and the load balancer the traffic is plain HTTP (`infra/web.tf`), so the key and the names are unencrypted on that part, as sign-ins are today. Bench Tracker's own call uses HTTPS. Closing this needs your own web address and certificates.
- [ ] Done in `infra/` by this plan, not yet applied: the secret `APPS_BENCHTRACKER_KEY` (Terraform writes only `not-set`), the app's right to read it, a Deny on reading it for the release role, firewall sampling off in all three places, and a duplicate `stickiness` block removed from `web.tf` (by my reading, Terraform refuses two).
- [ ] Differs from the task list: the release role gets no right to create or fill the secret. The Release workflow never runs Terraform; a person does, with their own AWS access.
- [ ] Not done, for local runs with a key: add the line `APPS_BENCHTRACKER_KEY=` to `.env.example`. I may not change that file.

## Steps
`NAME` is `room-booking-staging`, later `room-booking-production` (the `AWS_NAME` of the GitHub environment). Do steps 1 to 9 for staging, then 10 for production.

1. On your own computer, at the release commit, check what can't be checked on AWS (the database there can't be reached from outside). Use a throwaway project so that no local data is touched: in `.env` set `APPS_BENCHTRACKER_KEY` to the output of `openssl rand -hex 32`, set the same value as `KEY` in the shell, then `docker compose -p release-check up --build -d`. Wait until `curl -sf http://localhost:8080/actuator/health` answers. Do not do this within a few minutes of midnight India time.
   - Deletion runs by itself: `docker compose -p release-check exec database psql -U owner -d product -c "INSERT INTO app_call (called_at, app, result) VALUES (now() - interval '2 years','unknown','refused'), (now() - interval '364 days','unknown','refused')"`, then `docker compose -p release-check restart app`, wait 2 minutes, and `docker compose -p release-check exec database psql -U owner -d product -c "SELECT called_at FROM app_call"`. Only the 364-day entry is left.
   - Cap of 100: `seq 150 | xargs -P50 -I{} curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/api/apps/bookings/today | sort | uniq -c` shows 150 times 401. `docker compose -p release-check exec database psql -U owner -d product -c "SELECT count(*) FROM app_call WHERE app='unknown' AND (called_at AT TIME ZONE 'Asia/Kolkata')::date = (now() AT TIME ZONE 'Asia/Kolkata')::date"` shows 100. Then `docker compose -p release-check restart app` and wait until `curl -sf http://localhost:8080/actuator/health` answers again. Send the same 150 again: it must show 150 times 401 (any `000` means the app was not ready: wait and send again). Only then run the count again: still 100.
   - Speed, with 300 bookings today: `docker compose -p release-check exec database psql -U owner -d product -c "INSERT INTO room (name,size) SELECT 'Load '||g, 4 FROM generate_series(1,13) g; INSERT INTO booking (room_id,user_id,title,starts_at,ends_at) SELECT r.id, (SELECT min(id) FROM app_user), 'load', t, t + interval '30 minutes' FROM room r CROSS JOIN LATERAL (SELECT ((now() AT TIME ZONE 'Asia/Kolkata')::date + time '08:00' + s * interval '30 minutes') AT TIME ZONE 'Asia/Kolkata' AS t FROM generate_series(0,23) s) x WHERE r.name LIKE 'Load %' LIMIT 300"`. Then `seq 100 | xargs -P10 -I{} curl -s -o /dev/null -w '%{http_code} %{time_total}\n' -H "Authorization: Bearer $KEY" http://localhost:8080/api/apps/bookings/today | sort -k2 -n | sed -n 95p` shows 200 and under 0.300.
   - Remove the throwaway project: `docker compose -p release-check down -v`.
2. Where the environment runs already, back up its database: `aws rds create-db-snapshot --db-instance-identifier NAME --db-snapshot-identifier NAME-before-app-calls`, then `aws rds wait db-snapshot-available --db-snapshot-identifier NAME-before-app-calls`. Try the backup into a separate database, never the live one: `aws rds restore-db-instance-from-db-snapshot --db-instance-identifier NAME-restore-check --db-snapshot-identifier NAME-before-app-calls --db-subnet-group-name NAME --no-publicly-accessible`, `aws rds wait db-instance-available --db-instance-identifier NAME-restore-check`, then remove only that copy: `aws rds delete-db-instance --db-instance-identifier NAME-restore-check --skip-final-snapshot`. If it does not become available, stop.
3. In `infra/` at the release commit: `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=YOUR-KEY/staging.tfstate"` (the same bucket and key as before; never migrate the state), `terraform plan -var-file=staging.tfvars -out=staging.plan`. Expected: the secret and its version added, the two role policies and the firewall changed, the task definition replaced by a new revision. If anything else would be destroyed or replaced, stop. Then `terraform apply staging.plan`. If it fails for lack of the right to read the secret, use a newer AWS provider; do not grant the right.
4. GitHub: Actions, **Release**, Run workflow, `staging`, the full release commit. It must end green (it includes the staging scan). The release has to come after step 3, so that the new version gets the secret. `curl -sSf "$URL/actuator/health/readiness"` answers, where `URL` is the Terraform output `address`.
5. Check that the key never reaches Terraform's state. Do this three times, each time with a new throwaway key: `KEY=$(openssl rand -hex 32)`, `aws secretsmanager put-secret-value --secret-id NAME/APPS_BENCHTRACKER_KEY --secret-string "$KEY"`. After the first and after the third: `terraform plan -var-file=staging.tfvars -out=staging.plan` must not add or replace `aws_secretsmanager_secret_version.benchtracker_key` (if it does, do not apply; stop). Otherwise `terraform apply staging.plan`, then `terraform state pull | grep -c -F "$KEY"` shows 0, and `[ "$(aws secretsmanager get-secret-value --secret-id NAME/APPS_BENCHTRACKER_KEY --query SecretString --output text)" = "$KEY" ] && echo kept` shows `kept`.
6. Check the release role: `aws iam simulate-principal-policy --policy-source-arn "$(terraform output -raw release_role)" --action-names secretsmanager:GetSecretValue --resource-arns "$(aws secretsmanager describe-secret --secret-id NAME/APPS_BENCHTRACKER_KEY --query ARN --output text)" --query 'EvaluationResults[0].EvalDecision' --output text` shows `explicitDeny`. Then run **Release** for `staging` with "Use workflow from" set to a throwaway branch: GitHub must say the branch is not allowed to deploy to `staging`. The workflow's own message "Start the release from main" does not count: then the branch limit is missing.
7. Set the staging key: `KEY=$(openssl rand -hex 32)`, the `put-secret-value` command of step 5, then restart: `aws ecs update-service --cluster NAME --service app --force-new-deployment` and `aws ecs wait services-stable --cluster NAME --services app`. Set it in Room Booking only: Bench Tracker's secret does not exist yet, and its release copies the value from here (see Afterwards). Don't save it anywhere else. Never use the contract's example key.
8. On staging, sign in and book a room for later today with the title "Release check". Then `curl -sS -i -H "Authorization: Bearer $KEY" "$URL/api/apps/bookings/today"`: 200, `Cache-Control: no-store`, and the booking with room, start, end, title and name only. Book a second one and call again: it shows too, so nothing is cached. Now the refusals count: `curl -s -o /dev/null -w '%{http_code}\n' "$URL/api/apps/bookings/today"` shows 401, and the same with `-H "Authorization: Bearer wrong"` shows 401. `aws logs tail /NAME --since 30m | grep -c -F "$KEY"` shows 0. In the WAF console there are no sample requests.
9. On staging, check the dialog and the way back:
   - As office manager, People, add a test person. Sign in as them, choose tomorrow, book Neem three times at different times. Set the browser to 360 px wide, press **Book Neem**: the whole line "Your name and title also show in Bench Tracker." is readable without sideways scroll. Cancel the three in My bookings.
   - Where there is an earlier commit: run **Release** for `staging` with it. Sign in, book and cancel: all work although the new table and entries are there. The call with the key now gives 401. Release the new commit again: the call gives 200. If the old version does not start or booking fails, release the new commit again and do not go to production.
   - Actions, **UAT sign-off**, the full release commit, **passed**.
10. Production: steps 2, 3 (with `production.tfvars` and the production state key) and 4 (`production`). Then set a new production key, different from staging's, in Room Booking only: `KEY=$(openssl rand -hex 32)`, `aws secretsmanager put-secret-value --secret-id room-booking-production/APPS_BENCHTRACKER_KEY --secret-string "$KEY"`, `aws ecs update-service --cluster room-booking-production --service app --force-new-deployment`, `aws ecs wait services-stable --cluster room-booking-production --services app`. Check only: `curl` with the key gives 200, without it 401, and `aws logs tail /room-booking-production --since 30m | grep -c -F "$KEY"` shows 0. Make no test bookings. Leave `TASK_COUNT` as it is.

## Database
Flyway `V7` adds an empty table `app_call` with an index, rights to read and add for the app, and a function that deletes entries older than one year. No existing table or row changes, so it should take seconds whatever the amount of data. The old version does not use the new table and can run beside it (step 9 tries this). The record holds at most 100 entries a day for unknown callers. On AWS there is no way set up to read it, because only the app reaches the database.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Secret `NAME/APPS_BENCHTRACKER_KEY` (`secrets.tf`) | Added, holding `not-set` | The key; Terraform never reads it |
| App's start-up role and task definition (`app.tf`) | May read the new secret; passes it to the app | The app reads it at start |
| Release role (`release-role.tf`) | Explicit Deny on reading that secret | Releasing never needs the key |
| Web firewall (`firewall.tf`) | Request sampling off on all rules and the default action | Samples would keep the key |
| Load balancer target group (`web.tf`) | Duplicate `stickiness` block removed; the one that stays has the same setting | Two blocks would stop the Terraform run |
| Settings a person makes | The key's value in Secrets Manager; `main` as the only deployment branch | If the secret is missing or has no value, the new container does not start. With `not-set` it starts and refuses every call |

CloudFront already passes `Authorization` on and does not cache (`web.tf`), and none of the `infra/` files I read switches on a log that records headers. Step 8 checks this on the running app.

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Alarm `room-booking-production-server-errors` (more than 10 answers of 500 or above in 5 minutes), first day | Quiet | It fires and the logs show the errors come from booking, sign-in or rooms |
| Alarm `room-booking-production-unhealthy` (an unhealthy copy for 3 minutes) | Quiet | It fires and does not clear within 10 minutes of the release |
| People can sign in and book | Yes | Anyone can't, and it worked before |
| `aws logs tail /room-booking-production --since 24h \| grep -F "can't be"` | No lines | Don't go back for the call alone: set the secret to `not-set`, restart, and find the cause |
| Log line "No usable key in APPS_BENCHTRACKER_KEY" | At each start until the key is set; never after | Not a reason to go back: set the key and restart |

Answers 401 are normal: the app refuses strangers on purpose.

## Undo
1. If Bench Tracker's release is out, take it back first (its own plan). The other order is safe too; its page then shows its message.
2. Only to switch the call off: `aws secretsmanager put-secret-value --secret-id NAME/APPS_BENCHTRACKER_KEY --secret-string not-set`, then `aws ecs update-service --cluster NAME --service app --force-new-deployment`. Everyone signs in again.
3. To go back to the old version: Actions, **Release**, the environment, the commit written down under Before. The run stops after 40 minutes at the latest. Everyone signs in again. Bookings and entries stay; while the old version runs, calls are not recorded and old entries are not deleted.
4. Do not restore the database, and do not run `terraform apply` from the old commit: it would delete the secret (in staging at once). The old version ignores the secret and the new table.
5. On a first installation there is no old version: `aws ecs update-service --cluster NAME --service app --desired-count 0` stops the app; data stays.

## Afterwards
- Release Bench Tracker next. In each environment, once its Terraform run has created its secret for this key, whoever runs AWS reads the value with `aws secretsmanager get-secret-value --secret-id NAME/APPS_BENCHTRACKER_KEY --query SecretString --output text` (`NAME` is Room Booking's, as under Steps), puts exactly that value into Bench Tracker's secret for the same environment (its release plan gives the name and command) and restarts every copy of Bench Tracker. Room Booking needs no further restart. Until then Bench Tracker does not get the list.
- After one day: look at the alarms and the log lines above.
- After one week: delete the snapshot `NAME-before-app-calls` if you don't need it (it costs storage).
- Add the `.env.example` line in a later change.
