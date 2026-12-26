# Release: office staff can book meeting rooms (first release of Room Booking)

## In short
This is the first start of Room Booking on AWS: as far as the files show, nothing is running yet, and `infra/README.md` says these Terraform files have never been applied to a real account. The risk to data is low, because the database starts empty and only made-up data may go in, but the first start may well need a fix. You can't go back to an older version; you can switch the app off and keep the database.

This plan sets up one installation, `staging`, as the design says one is enough. A `production` one would need the sign-off steps in `infra/README.md`.

## What people notice
- Staff: a new web address. The manager adds them and gives them a first password.
- Office manager: signs in with the first password and sets a new one at once.
- Everyone, at later releases or restarts: they have to sign in again. In an office with one shared address, some may have to wait a minute.
- Anyone who knows your email address can lock your account for 15 minutes with 5 wrong passwords.

## Before
- [ ] **Release owner:** commit this run's changes to `main`, including the stickiness lines in `infra/web.tf` and the Terraform minimum in `infra/versions.tf` and `infra/README.md`. The checks `tests` and `journey` must pass for that commit, or the Release workflow refuses it. Neither was run by me.
- [ ] **AWS account owner:** agree the cost. `infra/README.md` says about US$80 a month for staging with the web firewall (US$71 without). The design's US$68.15 did not include CloudFront or the firewall.
- [ ] **Release owner:** have Terraform 1.11 or newer (the S3 lock file setting `use_lockfile` needs it), the AWS CLI signed in, `gh`, and an S3 bucket for Terraform's notes (versioning on, no public access, readable only by people who run Terraform: the notes hold the passwords).
- [ ] **Release owner, not done:** set `first_admin_email` to the manager's real address (step 2). Check it twice: once the manager account exists, the setting is ignored and the app has no way to change the address.
- [ ] **Not done:** replace the skipped test in `e2e/journey.spec.ts` with a journey through Room Booking (sign in, add a person, book, cancel, sign out) with the accessibility check. Until then, the `journey` check does not go through the app in a browser.
- [ ] **Not done, before any real people's data goes in:** decide on a cap on password checks at once (threat 3) and how long data is kept. Also decide again about a pause after wrong tries (threat 1); the app has the 15-minute lock and a limit of 30 tries a minute.

The request to add stickiness in `infra/web.tf` is **done in this run** (not yet applied; `terraform validate` not run).

## Steps
Run the Terraform commands in `infra/`, and first `export AWS_REGION=ap-south-1`.

1. Run `gh api repos/OWNER/NAME/actions/oidc/customization/sub` and copy `sub_claim_prefix`.
2. Copy `example.tfvars` to `staging.tfvars` (don't commit it). Set `product = "room-booking"`, `environment = "staging"`, `first_admin_email`, `alarm_email` and `github_subject`. Leave `task_count` at 1: the sign-in limit counts per container. Set `create_github_provider = false` if the AWS account already trusts GitHub.
3. `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=room-booking/staging.tfstate"`
4. `terraform apply -var-file=staging.tfvars`. Read the list before you answer yes: it must show **0 to change and 0 to destroy**. If not, something exists already; stop. It worked when the output shows `address`, `release_role` and `first_admin_password_secret`. No app runs yet.
5. Confirm the mail from AWS, so that alarms reach you.
6. **Not done:** check the first password without showing it: `aws secretsmanager get-secret-value --secret-id room-booking-staging/FIRST_ADMIN_PASSWORD --query 'length(SecretString)' --output text`. It must be 16 or more (Terraform makes a random one of 24).
7. In GitHub, Settings, Environments, make `staging` with `AWS_REGION` = `ap-south-1`, `AWS_RELEASE_ROLE` = the `release_role` output, `AWS_NAME` = `room-booking-staging`, `PRODUCT_URL` = the `address` output, `TASK_COUNT` = `1`. Set who may approve, if your plan offers it.
8. Actions, **Release**, Run workflow from `main`, environment `staging`, `version` empty. It worked when the run is green, including the readiness check and the scan. If the app doesn't start, read the log group `/room-booking-staging` in CloudWatch. If the log names `btree_gist`, stop and get a developer: the database has no public address, and no way to run SQL by hand is set up.
9. Check stickiness: `aws elbv2 describe-target-groups --names room-booking-staging --query 'TargetGroups[0].TargetGroupArn' --output text`, then `aws elbv2 describe-target-group-attributes --target-group-arn THAT_ARN`. `stickiness.enabled` must be `true`.
10. **Release owner and manager, at once (not done):** the release owner reads the first password with `aws secretsmanager get-secret-value --region ap-south-1 --secret-id room-booking-staging/FIRST_ADMIN_PASSWORD --query SecretString --output text` (on their own screen only) and gives it to the manager in person, or through a password manager's one-person share, never by mail or chat. The manager needs no AWS access. The manager then signs in at the address with `first_admin_email`, open People, **Set password** on your own account. You are signed out; the new password works and the first one is refused. Keep the new one safe: nobody else can reset the manager's password in the app.
11. Try it, on a laptop and on a phone, as these screens were never checked in a real browser. Neem (4), Tulsi (8) and Banyan (20) show. Add a made-up person. As that person, book a room; booking an overlapping time says it is taken; cancel the booking. Add and remove a test room. No screen needs sideways scrolling of the page.
12. **Not done:** try a restore once, after the first backup exists, before staff are invited.
    - `aws rds describe-db-instances --db-instance-identifier room-booking-staging --query 'DBInstances[0].LatestRestorableTime'`: pick a minute at or before this.
    - `aws ec2 describe-security-groups --filters Name=group-name,Values=room-booking-staging-database --query 'SecurityGroups[0].GroupId' --output text`
    - `aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier room-booking-staging --target-db-instance-identifier room-booking-restore-test --restore-time CHOSEN_MINUTE_IN_UTC --db-subnet-group-name room-booking-staging --vpc-security-group-ids THAT_GROUP --no-publicly-accessible`
    - `aws rds wait db-instance-available --db-instance-identifier room-booking-restore-test`. Note the time from the restore command until this returns (target: 4 hours at most). If the wait gives up, run it again. This shows that the copy starts, not what is in it.
    - Remove the test copy only: `aws rds delete-db-instance --db-instance-identifier room-booking-restore-test --skip-final-snapshot`
13. Give staff the address and their first passwords.

## Database
The database is new and empty. At the first start the app runs `V1` to `V5`: `V1` to `V3` make the starter's tables, which stay unused; `V4` switches on `btree_gist` and makes `app_user`, `room` and `booking`; `V5` adds the three rooms. Then the app makes the manager account. There is no data to convert. It has not been run or timed on Amazon RDS, and `btree_gist` is untried there. Backups are kept 7 days.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Load balancer target group (`infra/web.tf`) | Changed in this run: stickiness with the load balancer's cookie | Sessions are in one container's memory; during a release two containers run |
| Everything else in `infra/` (network, CloudFront, firewall, load balancer, one container, PostgreSQL, secrets, logs, alarms) | Created new by step 4; apart from the Terraform minimum in `versions.tf`, files unchanged | Nothing exists yet |

## Watch
Watch for the first working day, and after each later release.

| What | Normal | Go back when |
| --- | --- | --- |
| `PRODUCT_URL/actuator/health/readiness` | 200 | Not 200 for 5 minutes |
| Alarm `room-booking-staging-server-errors` (server errors) | Quiet, few or none | It fires: more than 10 in 5 minutes |
| Alarm `room-booking-staging-unhealthy` | 0 unhealthy containers once started | It fires (3 minutes) and does not clear within 10 minutes |
| Bookings of one room at the same time | None | Any |
| Who can see and do what | Signed out: only the sign-in page. Staff: no manager pages | Anyone gets further than that |
| Alarm `room-booking-staging-database-space` | Quiet | No going back: free space under 2 GiB needs a look |
| `TargetResponseTime`, p95 over 5 minutes, all requests together (CloudWatch, Metrics, ApplicationELB, load balancer `room-booking-staging`; shown in seconds) | Under 2 s. Times for each action (day, book, cancel, sign-in) are **not measured**, so their targets can't be checked here | No going back: over 2 s for 15 minutes, tell a developer. The load targets with 50 people were not tested |

Not faults: "That time is taken", "Too many tries. Wait a minute.", a locked account, the limits of 2 hours, 3 bookings and 14 days, and signing in again after a restart.

## Undo
1. Switch the app off: `aws ecs update-service --cluster room-booking-staging --service app --desired-count 0`. Expect a few minutes at most (not measured). Nothing stored is lost; everyone is signed out and the address shows an error. AWS still charges for the database and the load balancer.
2. Switch it on again: `aws ecs update-service --cluster room-booking-staging --service app --desired-count 1`, then `aws ecs wait services-stable --cluster room-booking-staging --services app`.
3. Don't release a commit from before this one: it is the starter or a half-built app. For later releases, go back by running **Release** with the earlier good commit in `version`; the database is not taken back.
4. `terraform destroy` is not an undo: on staging it deletes the database with no final snapshot.

## Afterwards
- Within a week: update `README.md`, `.env.example`, `compose.yaml` and `infra/README.md`, which still describe the starter (two-step codes, company sign-in, 12-character passwords). The app ignores `APP_SECRET_KEY` and `FIRST_COMPANY`; remove them, and the unused mail and sign-in packages, in a later release.
- The first password stays in Secrets Manager and in Terraform's notes. It stops working in step 10. The design said it would be put there by hand and kept out of Terraform; the files make it with Terraform.
- Keep the starter's unused tables.
