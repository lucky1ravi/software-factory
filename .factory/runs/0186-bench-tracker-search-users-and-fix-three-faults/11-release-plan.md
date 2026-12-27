# Release: admins can search users and must confirm Deactivate, long names wrap, and the authenticator code comes before a new password

## In short
Screen changes and a new order of sign-in steps, with no change to the database, settings or servers. The risk is low to medium because sign-in changed, and the layout on a 360 px phone has not been seen in a browser yet. You can go back by releasing the earlier commit, and no data is lost.

The repository does not show whether the app is running anywhere. Use "Steps" for AWS. If it runs only on a computer with Docker, or nowhere yet, see the notes under the steps.

## What people notice
- Everyone signed in: signed out by the restart, and has to sign in again. A half-finished sign-in starts again.
- Admins: a "Search by name or email" box, and Deactivate now asks first. A browser page left open from before has neither until it is reloaded.
- People with a temporary password and an authenticator: asked for the authenticator code (or a recovery code) first, then the new password. A recovery code is spent even if they stop there.
- People with a temporary password and no authenticator, and company sign-in: no change.
- Everyone: very long names and emails wrap onto more lines.

## Before
- [ ] **Not done:** a person checks on a 360 px screen, with a user whose name is 100 characters without a space and whose email is 254 characters, that no page of any role and no sign-in page scrolls sideways, also User management, Edit user, the Deactivate confirmation and the Change log with its filters (REQ-5.a to REQ-5.d). Do it at step 3.
- [ ] **Not done:** in the same check, the person confirms that names and emails are readable in full on wrapped lines and that both buttons of the confirmation can be reached (REQ-6.a to REQ-6.d).
- [ ] The person releasing: the merged changes are on `main`, and the checks `tests` and `journey` passed for that commit (all tests pass). Note its full 40-character ID.
- [ ] The person releasing: note the commit that runs now (Actions, the last successful "Release … to …" run, for staging and for production). Check that it has a successful `staging` status, and for production a passed `uat` status, so that it can be released again.
- [ ] The person releasing: the GitHub variable `TASK_COUNT` is 1 or not set, also for production. Sessions are kept in memory, so only one copy works, although `infra/README.md` still says 2.
- [ ] An admin: tell users that they will have to sign in again and reload open pages, and tell anyone holding a temporary password about the new order. Pick a quiet time.

## Steps
1. Release to staging: `Actions → Release → Run workflow`, environment `staging`, `version` = the full commit. It worked when the run is green, including the readiness check and the scan. No `terraform apply` is needed for an installation that already exists.
2. Try it on staging, after reloading the page:
   - Search part of a name and part of an email, then `zzz` ("No users match"), then empty the box.
   - Press Deactivate on a test user, then Cancel (stays active), then again and confirm (Deactivated). Reactivate.
   - Give a test user who has an authenticator a temporary password. Sign in as them: the code comes before the new password, and after saving it they are signed in. Do it once more with a recovery code.
   - No automatic test covers the 10-minute limit: give the temporary password again, enter the code, wait 11 minutes, then save. It must be refused.
3. Do the 360 px check from "Before" on staging, in the browser's device view at 360 px. This command prints the long name and email to use: `node -e 'const l=(w,n)=>w.repeat(n).slice(0,n); console.log(l("Venkatanarasimha",100)); console.log(l("venkata",64)+"@"+[63,63,49].map(n=>l("rao",n)).join(".")+".example.com")'`. Add the user on staging only, because users can't be deleted. Sign in once as that user (new password, authenticator), so that they also appear under "changed by". Look at the user list on a computer too: the other columns must stay readable. Deactivate the user afterwards.
4. Sign off: `Actions → UAT sign-off → Run workflow` with the full commit, **passed** or **failed**, and one line on what was tried. Stop here if anything failed.
5. Release to production: `Actions → Release → Run workflow`, environment `production`, the same commit. The run's limit is 40 minutes. It worked when the run is green and `curl -sSf PRODUCT_URL/actuator/health/readiness` answers (`PRODUCT_URL` is the environment's variable).
6. Sign in as an admin, reload, and check that the search box is there. Tell users to reload and sign in again.

**If it runs on a computer with Docker:** work in the same folder as today, with the same `.env`. Another folder starts an empty database, and another `APP_SECRET_KEY` makes the authenticators unreadable. Note `git rev-parse HEAD`, get the released commit, then run `docker compose up --build`. It worked when http://localhost:8080 opens and your existing account signs in. Never add `-v` to `docker compose down` there, because it deletes the database. Do the checks of steps 2 and 3 first on a separate copy (below), not on this one.

**If it runs nowhere yet:**
- On AWS: a person follows "Set it up" in `infra/README.md`, including the one-off creation of users. AWS charges from the first `terraform apply`, and these files have never been applied to a real account. Then follow the steps above.
- For a trial copy: clone the released commit into a new folder, copy `.env.example` to `.env` with new values, and run `docker compose -p bench-check up --build`. Stop any other copy on port 8080 first with `docker compose stop`, which keeps its data. When you have finished, `docker compose -p bench-check down -v` removes the trial copy and its data only.

## Database
No change. There is no migration, and users, passwords, authenticator set-ups, recovery codes and history stay as they are. The earlier version works with the same data.

## Servers
No change.

## Watch
For the first day. The alarms mail the address set as `alarm_email`. Logs are in CloudWatch under `/NAME` (`NAME` is the variable `AWS_NAME`).

| What | Normal | Go back when |
| --- | --- | --- |
| Alarm `NAME-server-errors` | 10 or fewer server errors in 5 minutes | It fires and the logs show errors from `/api/sign-in` or `/api/team` |
| Alarm `NAME-unhealthy` | 0 unhealthy copies (the alarm fires after 3 minutes above 0) | It is still firing 10 minutes after the release finished |
| Sign-in with a temporary password and an authenticator | Code first, then new password, then signed in | Anyone is signed in without a code, or a right code and an allowed password, saved within 10 minutes on a reloaded page, don't sign them in (one case is enough) |
| Sign-in of everyone else | As before. A lock after 5 wrong tries is normal | A person with the right password and code can't sign in on a reloaded page, and the account is not locked |
| Deactivate, after a reload | Asks first | It deactivates without asking, or confirming doesn't deactivate |
| Search | "Jose" does not find "José" (intended). Download CSV holds everyone | A user whose name or email contains the typed text is missing |

A page that still scrolls sideways is not a reason to go back, as the earlier version does that too. Fix it in a later release.

## Undo
1. AWS: `Actions → Release → Run workflow`, with the environment and `version` = the commit noted under "Before". The run's limit is 40 minutes. If it was never released there before, revert the change on `main` and release the new commit through staging and UAT.
2. If the new version does not start at all, AWS keeps the old one by itself and the run fails. Nothing needs undoing.
3. Docker: check out the commit noted before, then `docker compose up --build`.

Everyone is signed out again. No data is lost: deactivations and new passwords made in the meantime stay. The old order of sign-in, Deactivate without asking and the sideways scroll come back. Reload open pages.

## Afterwards
- Within a week: update `code-map.md`, which still describes the old sign-in order.
- Later: correct `infra/README.md`, which still gives 2 copies for production.
- Whoever changes the sign-in steps next: `/new-password` signs in a user who has an authenticator, so it must stay reachable only after a code.
