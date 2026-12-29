# Release: Bench Tracker gets the page "Today's rooms"

## In short
Admins, recruiters and delivery managers see Room Booking's bookings for today on a new page. Risk is low for the rest of the app: there is no database change. You can go back with one Release run, but only if the key secret holds 32 or more characters first (Undo, step 2), or the old version doesn't start.

## What people notice
- Admins, recruiters, delivery managers: a link "Today's rooms" in the top bar and on Home. Until the key is set in both apps, the page says "Today's bookings can't be loaded".
- Everyone signed in: signed out at the release, and again at the restart that loads the key.
- Members: nothing new.
- People who book in Room Booking: nothing from this release.

## Before
- [ ] Not done: Room Booking is released first, as its own plan says. Who: whoever releases.
- [ ] Not done: this run's changes, `infra/` included, are on `main` and the checks `tests` and `journey` passed for that commit. Who: developer.
- [ ] Not done: tell signed-in people that they will be signed out twice. Who: whoever releases.
- [ ] Terraform 1.11 or newer, the AWS CLI (v2) signed in as someone who may run Terraform, the state bucket name, and `staging.tfvars` / `production.tfvars`. Who: whoever runs the apps. "Test" below means `staging`.
- [ ] Not done: in each of `staging.tfvars` and `production.tfvars`, add to `extra_environment`, keeping its other entries (make the map if there is none): `PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL = "https://<that environment's Room Booking address>"`. Without it, the app won't start once a real key is in. Who: whoever runs the apps.
- [ ] Note the full commit that runs now in each environment (GitHub, Actions, the last successful "Release ... to ..." run). Call it OLD. For production, check that OLD shows `success` for `staging` and `uat` in `gh api repos/OWNER/NAME/commits/OLD/statuses`; going back needs both unless `SKIP_STAGING` / `SKIP_UAT` are set.
- [ ] If an environment doesn't exist yet (`infra/README.md` says these files were never applied to a real account; I can't see what runs): first install it by "Set it up" in `infra/README.md`, users included, with the address above already in its `.tfvars`. Then do the steps below from step 4. Steps 1 to 3 and the way back to OLD are for an environment that already runs.

## Steps
Do steps 1 to 11 in `staging`, then step 12 for `production`. `ENV` is `staging` or `production`.

1. Save what is there. Keep a copy of `ENV.tfvars`, and run `aws ecs describe-task-definition --task-definition bench-tracker-ENV --query taskDefinition --output json > before-ENV.json`. Then `aws rds create-db-snapshot --db-instance-identifier bench-tracker-ENV --db-snapshot-identifier bench-tracker-ENV-before-rooms` and `aws rds wait db-snapshot-available --db-snapshot-identifier bench-tracker-ENV-before-rooms`. It worked when the wait ends without an error. Existing secrets are not changed.
2. Switch Terraform to this environment: `terraform init -reconfigure -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/ENV.tfstate"` (in `infra/`, with the key used at setup; never migrate state).
3. `terraform apply -var-file=ENV.tfvars`. Before "yes", expect: the secret and its version added, two IAM policies changed, and the app's task definition replaced (a new revision; any other task definition that carries `extra_environment` may show too). If anything else is destroyed or replaced, above all the database, load balancer or CloudFront, or a secret that exists, answer no and stop. The running app doesn't change yet. From now until step 4 has succeeded, release no older commit: it would get the new settings with `not-set` and not start.
4. GitHub, Actions, Release, Run workflow, on `main`: environment `ENV`, version the new full commit (NEW). The run is green. `aws logs tail /bench-tracker-ENV --since 15m` shows `The partner app roombooking isn't called: it has no usable key`, which is expected now.
5. Sign in as an admin. "Today's rooms" says "Today's bookings can't be loaded", and Positions opens.
6. Check that the release login is refused the key. The secret exists since step 3. Run `aws iam simulate-principal-policy --policy-source-arn "$(terraform output -raw release_role)" --action-names secretsmanager:GetSecretValue --resource-arns "$(aws secretsmanager describe-secret --secret-id bench-tracker-ENV-roombooking-key --query ARN --output text)" --query "EvaluationResults[0].EvalDecision" --output text`. Pass only on `explicitDeny`; `implicitDeny` or `allowed` means stop. This is AWS's simulation of the role, not a real read.
7. Check that other branches and pull requests can't release. In GitHub, Settings, Environments, `ENV`, set "Deployment branches and tags" to selected branches, `main` only.
   - Make a throwaway branch from `main`, then Actions, Release, Run workflow on that branch, environment `ENV`.
   - On that branch, add `.github/workflows/check-refused.yml` with `on: pull_request` and one job with `environment: ENV` that only runs `echo reached`, and open a pull request. Don't merge it.
   - Pass only if GitHub itself refuses both jobs because of the environment's protection rules. A job that starts, even if it then fails with "Start the release from main.", is not a pass.
   - Close the pull request and delete the branch. If your GitHub plan offers no branch rule for environments, stop: don't set the real key until someone has decided how to protect releases.
8. **Staging only: try the way back** (Undo, steps 2 and 3, with OLD). OLD starts, you can sign in, and there is no "Today's rooms". Then release NEW again as in step 4, and put `not-set` back into the secret. The new version stores no data, so there is none to try the way back against. Skip this on a first install.
9. Check the address before the key goes in: `aws ecs describe-task-definition --task-definition bench-tracker-ENV --query "taskDefinition.containerDefinitions[0].environment"` shows `PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL` with this environment's `https://` address.
10. Set the key. Make one with `openssl rand -base64 32` (a different one for each environment). Paste it, with no quotes, spaces or line break, straight into both apps' Secrets Managers: here the secret `bench-tracker-ENV-roombooking-key` (console, "Retrieve secret value", "Edit", plaintext), in Room Booking as its plan says. Never put it in a file, Terraform or notes. Then restart every copy of both apps: here `aws ecs update-service --cluster bench-tracker-ENV --service app --force-new-deployment` and `aws ecs wait services-stable --cluster bench-tracker-ENV --services app`; Room Booking as its plan says.
11. **Staging: check the list.**
    - In staging Room Booking, book a free room for a time still to come today (India time), with the title `Release check` and the current time.
    - In staging Bench Tracker, open "Today's rooms" as an admin, recruiter or delivery manager. The booking shows with room, start, end, title and your name. This also proves that the containers reach Room Booking over HTTPS.
    - Cancel it in Room Booking, then reload the page. It is gone.
    - Run `terraform plan -var-file=staging.tfvars`: no change to either `roombooking_key` resource. Then `read -rs KEY`, paste the staging key, and run `terraform state pull | grep -cF -- "$KEY"`: it prints `0`. Run `unset KEY`.
    - Actions, **UAT sign-off**, Run workflow: NEW, passed or failed, and one line on what was tried.
12. **Production:** steps 1 to 7, 9 and 10 with `ENV=production` (step 2 first switches the state). Release the same commit NEW. Then open "Today's rooms": it shows today's real bookings, or "No bookings today" if Room Booking has none. Don't make test bookings in production.

## Database
No change.

## Servers
| What | What happens | Why |
| --- | --- | --- |
| Secret `bench-tracker-ENV-roombooking-key` | Added, holding `not-set`; a person puts in the real key | The key never reaches Terraform's state |
| Start-up role (`read_secrets`) | May also read that secret | The containers get the key at start |
| App task definition | New revision with `PRODUCT_APPS_PARTNERS_ROOMBOOKING_KEY`, and the address from your `.tfvars` | Settings for the call |
| Release role | Explicit deny on reading that secret | A release never needs the value |
| Terraform | At least 1.11 (also corrected in `infra/README.md`) | Needed for the write-only value |
| Changed by hand: `.tfvars`, GitHub environment branch rule, the secret's value | Steps "Before", 7 and 10 | Not held in `infra/` |
| Number of copies (`TASK_COUNT`, `task_count`) | No change: production stays at 2 | The load balancer keeps each browser on its copy |

I changed the files but did not run `terraform validate` or `plan`.

## Watch
Watch for an hour after each release and restart, and again the next working day.

| What | Normal | Go back when |
| --- | --- | --- |
| Release run, and `aws ecs wait services-stable` | Green, no error | It fails twice. AWS keeps the old containers when new ones don't start; read the log first |
| Alarm `bench-tracker-ENV-unhealthy` (unhealthy copies) | 0 | Above 0 for 3 minutes (the alarm mails) |
| Alarm `bench-tracker-ENV-server-errors` (5xx in 5 minutes) | 10 or fewer | More than 10, and the log shows errors other than `Today's room bookings can't be loaded`. The page's own failure is a 502 and counts here, so before the key is set, or while Room Booking is down, the alarm can fire with nothing wrong in this release |
| Sign-in and Positions | Work | They don't, and the version before did |
| Log `/bench-tracker-ENV`, lines `Today's room bookings can't be loaded: <reason>` | None once the key is set | Don't go back. `not set up`: key or address missing. `refused`: keys differ, a copy wasn't restarted, or Room Booking is old or failing. `no connection` / `too slow`: check the address and Room Booking. `unreadable`: Room Booking's answer breaks the agreement |

## Undo
To switch off only the link, put `not-set` into Bench Tracker's secret and restart as in step 10. The page then shows its message, everything else works, and people are signed out once.

1. Go back in Bench Tracker before Room Booking.
2. **First, without fail:** the address must be set (step 9), and the secret must hold 32 or more characters. If it holds `not-set`, put in a throwaway value from `openssl rand -base64 32`. OLD refuses to start with a shorter key.
3. GitHub, Actions, Release, Run workflow on `main`: environment `ENV`, version OLD. It takes one Release run (the workflow stops after 40 minutes at most; I have no measured time). No data is lost. People are signed out.
4. While OLD runs, leave a value of 32 or more characters in the secret. Put `not-set` or the real key back only after NEW runs again.
5. If OLD still doesn't start, read `aws logs tail /bench-tracker-ENV --since 15m`. The containers that run stay up. Fix the named setting and run step 3 again.

On a first install there is no OLD: use the switch-off above.

## Afterwards
- After a week without problems: `aws rds delete-db-snapshot --db-snapshot-identifier bench-tracker-ENV-before-rooms` (only the snapshot made in step 1), and delete the `before-ENV.json` files.
- Keep the branch rule from step 7.
- To change the key later: step 10 again. Never raise `secret_string_wo_version`.
- Before ever destroying and rebuilding staging: the new secret's name stays taken for 30 days after deletion.
