# Handover: Bench Tracker sign-in, user management and change log

## For users
**Everyone**
- You sign in with your work email, your password and a six-digit code from an authenticator app on your phone.
- The first time, you replace the temporary password you were given (12 to 128 characters), set up the authenticator app and get 10 recovery codes. Keep them: they are shown once, and each works once in place of the phone's code.
- After sign-in you see a home page with your name and role. A sign-in ends after 30 minutes without use.
- After 5 wrong tries your account is locked for 15 minutes. Nobody can unlock it earlier.
- There is no self sign-up. An admin adds you. No email is sent.

**Recruiters and delivery managers** have the home page and sign-out for now.

**Admins** can also:
- see all users, add one, and change a name, work email or role;
- deactivate and reactivate users (users are never deleted);
- set a temporary password, or reset the authenticator after a lost phone, for another person;
- read the change log: who changed what, the old and new value, and when;
- filter the log by dates, person and kind of record;
- download the user list and the change log as CSV files (times in the log file are in UTC).

A change of someone's email, role or password, a deactivation or an authenticator reset signs that person out at once. A change of name does not. The app always keeps at least one active admin.

## How to show it
Have an admin who has already set up sign-in, and a second browser or private window.
1. Sign in as the admin with email, password and code. You see the name, the role and two links: **User management** and **Change log**.
2. Open **User management**, choose **Add user**, enter a made-up name, an `@example.com` email, the role Recruiter and a temporary password of at least 12 characters, then **Save user**. The list shows the new user as Active.
3. In the second window, sign in as that user. Choose a new password, set up the authenticator and see the 10 recovery codes. The home page shows the name and "Recruiter", with no admin links.
4. As the admin, choose **Edit** for that user, change the role to Delivery manager and **Save changes**. It says they were signed out; in the second window, the next click shows the sign-in page.
5. Back in the list, choose **Deactivate**. The status changes to Deactivated, and that person can no longer sign in. Open **Edit** and choose **Reactivate user**.
6. Open **Change log**. The changes are listed newest first. Set **Changed by** to yourself and choose **Apply filters**.
7. Choose **Download CSV** and open the file.

## How to run it
The commands for a release are in the release plan; the AWS set-up is in `infra/README.md`.

**What is new**
- A one-off command, `setup`, creates 8 made-up users: 2 admins, 3 recruiters and 3 delivery managers, one of them deactivated. It takes their temporary passwords from `SETUP_PASSWORDS`: one JSON object from email to password, 8 different passwords of 12 to 128 characters. If there is a user already, it changes nothing.
- On AWS a normal start no longer creates a first admin (`FIRST_ADMIN_EMAIL` is removed there). On your own computer the first-admin settings in `.env` work as before.
- A new Terraform variable, `setup_image_tag`, and a secret `<name>/setup-passwords` that is filled by hand and deleted after use.
- The database gets one change (`V4__users_and_change_log.sql`) at the first start. It removes no rows.
- Passwords are now stored with PBKDF2 instead of BCrypt. Passwords in a database from before this release no longer work.
- **Run one copy in production.** Sign-in sessions are kept in each copy's memory, so with two copies sign-in fails at random. This replaces the 2 copies that `infra/README.md` gives. With one copy the database also has no standby, and a restart or release signs everyone out.

**Creating the users on AWS**, after the first release (`NAME=bench-tracker-staging` or `bench-tracker-production`; set your AWS region first, `infra/` uses `ap-south-1`):
1. In `infra/`: `terraform apply -var-file=staging.tfvars -var="setup_image_tag=<full commit>"`. Only `aws_ecs_task_definition.setup` should be replaced. For production, first switch the Terraform state as the release plan describes.
2. Write `passwords.json` outside the repository, then: `aws secretsmanager put-secret-value --secret-id $NAME/setup-passwords --secret-string file://passwords.json > /dev/null && rm passwords.json`
3. Run the task:
   - `NET=$(aws ecs describe-services --cluster $NAME --services app --query 'services[0].networkConfiguration' --output json)`
   - `TASK=$(aws ecs run-task --cluster $NAME --task-definition $NAME-setup --launch-type FARGATE --network-configuration "$NET" --query 'tasks[0].taskArn' --output text)`
   - `aws ecs wait tasks-stopped --cluster $NAME --tasks $TASK`
   - `aws ecs describe-tasks --cluster $NAME --tasks $TASK --query 'tasks[0].[containers[0].exitCode,stoppedReason]'`
   - `aws logs tail /$NAME --log-stream-name-prefix setup --since 15m`

   It worked only if the exit code is 0 **and** the log says `Setup made 8 users.`
4. `aws secretsmanager delete-secret --secret-id $NAME/setup-passwords --force-delete-without-recovery`
5. Both admins sign in right away.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "Sign-in failed. Check your details, or try again in 15 minutes." | Wrong email, password or code; a locked or deactivated account | Check the details. Wait 15 minutes. An admin can see in the change log whether the account was locked or deactivated |
| "Sign in with your password again." | The sign-in took more than 10 minutes, or the account changed meanwhile | Start again |
| "Your sign-in has ended. Please sign in again." | 30 minutes without use, an admin's change, or a restart | Sign in again |
| "The app is busy. Please try again in a moment." | Many sign-ins or password changes at once | Try again. If it goes on, look in the app's log for a flood of tries |
| Forgotten password | | Another admin sets a temporary password |
| Lost phone | | Use a recovery code, or another admin chooses **Reset authenticator** |
| The only admin who can act has lost phone and codes, or forgot the password | No second admin available | Someone with access to the database has to help |
| "This work email is already in use." | Another user, active or not, has it (capitals don't count) | Use another address, or reactivate that user |
| "The app needs at least one active admin, so this change was not made." | The change would leave no active admin, or your own admin access was just removed | Make another user an admin first |
| Sign-in fails at random on AWS | More than one copy of the app | Set the number of copies to 1 |
| Old passwords fail on a developer's computer | The database is from before this release | Start with an empty database |
| Setup says `There are users already, so setup changed nothing.` | Someone or a first-admin setting created a user first | Stop and find out who created them |
| Setup says `Setup made nobody. SETUP_PASSWORDS: ...` | The secret is incomplete or not valid | Correct it as the message says and run the task again |

## What is not done
**Left out on purpose:** positions, candidates, bench people, skills, matching and the dashboard; any invitation or notice by email; users changing their password whenever they like; early unlock; deleting users or log entries; logging sign-ins and downloads. Password reset by email and company sign-in exist in the code but stay off.

**Known to be missing or different**
- With a temporary password, a person who already has an authenticator is asked for the new password **before** the code. The agreed order was code first. Someone who knows only the temporary password could therefore replace it, though they still could not sign in. A new temporary password puts this right.
- The AWS set-up, including the setup task, has not been tried on a real account, and the new Terraform file has not been validated.
- The screens have not been checked in real browsers, including phones 360 px wide.
- The automatic browser and accessibility checks no longer cover user management and the change log.
- Load tests, a backup restore trial and an outside check with an alarm are still to be done.
- **Deactivate** is in the user list only, not on the edit page.
- If password reset by email is switched on: setting a temporary password does not cancel a link already sent.
- `infra/` still makes an unused first-admin password (`random_password.first_admin`, `FIRST_ADMIN_PASSWORD`, output `first_admin_password_secret`).

**To correct in `infra/README.md`** (not changed here)
- It gives 2 copies for production (`TASK_COUNT`, `task_count`). With the app as it is, use 1. This was so before this release.
- It says these files pass `terraform validate`. That has not been checked for `setup.tf`.

**Before any real person's data:** rules for deleting data, a limit per sender for sign-in tries, another look at "no early unlock" and at temporary passwords that never expire, and a security test by people.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | What an admin can do for another person's sign-in (two places): temporary password or authenticator reset |
| `infra/README.md` | Updated as part of the release to describe the setup task; the two points above are still open |
