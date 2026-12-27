# Handover: positions and a shared skills list in Bench Tracker

## For users
- **Recruiters and admins** can add a position (one seat to be filled) and edit it: code name, title, skills, location, status (open, on hold, filled, cancelled) and date opened. A cancelled position can be set back to open. It keeps its date opened.
- **Delivery managers** can see and download positions. They can't add or change them.
- **All three** see the new "Positions" and "Skills" links. They can list positions, narrow the list by one status, one skill and one location together, open one, and download what matches as a CSV file for a spreadsheet.
- **All three** can add a skill. Recruiters and admins can also add one while filling in a position. **Only the admin** renames a skill, and every position then shows the new name.
- If two people edit the same position, the second is told and nothing of theirs is saved. They load the new values and make the change again.
- Nothing can be deleted.
- The admin's change log now also shows changes to positions and skills.
- Limits: code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills on a position, 1,000 skills in all. The list shows 50 positions per page.
- The date opened is today in India unless you change it. It can't be in the future.

## How to show it
Use a test system with made-up data: what you add can't be deleted.
1. Sign in as a recruiter and open **Positions**, then **Add position**. The date opened already shows today in India.
2. Enter code name "Falcon" and title "Java developer". Under **New skill** type "Terraform" and press **Add skill**. Enter location "Pune" and press **Save**. You see "Position saved".
3. Press **Edit**, set the status to "on hold" and **Save**.
4. Go **Back to positions**. Pick status "on hold" and location "Pune". The list shows only matching positions.
5. Press **Download CSV**. The page says it saved `positions.csv` with every matching position.
6. Open **Skills** and add " terraform ". You see "This skill already exists: Terraform."
7. Sign in as the admin. On **Skills**, press **Rename Terraform**, change the name and press **Save name**. Then open **Change log** and filter on kind "Position" to see who changed what.

## How to run it
- **Settings:** no new settings or keys.
- **Database:** `V5__positions_and_skills.sql` runs by itself when the new version starts. It adds three empty tables and changes no existing data.
- **Number of app copies:** run one. Sessions are kept in one copy's memory. Set the GitHub variable `TASK_COUNT` to `1` in each environment, and release for it to take effect. Don't change `task_count` in the `.tfvars` file for this: in production that would also switch off the database standby. With one copy, if it stops, the app is down until AWS has started another.
- **During a release** everyone is signed out and loses what was typed but not saved.

| Check | Command | What you should see |
| --- | --- | --- |
| The app is up | `curl -sSf PRODUCT_URL/actuator/health/readiness` | It answers |
| The database change ran | `aws logs tail /NAME --since 30m --filter-pattern '"Successfully applied"'` | A line ending at version v5 |

**Upgrading on your own computer:** keep your `.env`, and don't copy `.env.example` over it.
1. Note the commit you run now, and run `cp .env .env.before-m2`.
2. `docker compose up -d database`
3. `docker compose exec -T database pg_dump -U owner -d product -Fc -f /tmp/before-m2.dump`, then `docker compose cp database:/tmp/before-m2.dump .`. Go on only if both succeed.
4. Check out the new commit and run `docker compose up --build`. It worked when you can sign in at http://localhost:8080 and see "Positions".

Keep `.env.before-m2` and `before-m2.dump` out of Git by hand; they are private.

**Going back:** release the earlier commit. The new tables stay and nothing entered is lost, but positions and skills can't be seen until the new version runs again. This has not been tried: try it on staging, with some made-up positions in it, before releasing to production. The full steps are in the release plan (`11-release-plan.md`).

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "Could not load …" or "The download failed" | No connection, or a release is running | Check the connection and try again |
| "Someone else changed this position. Nothing was saved." | Another person saved first, or your own earlier save arrived but its answer was lost | **Load the new values**, then make your change again if it is missing |
| "Someone else renamed this skill." | Another admin renamed it first | **Load the new name** |
| "This skill already exists: …" | It differs only in capitals or surrounding spaces | Use the one named |
| "This position is already saved with other values." | The form was saved, the answer was lost, and it was changed before saving again | **Open the saved position** and edit it |
| "Date opened can't be in the future." | The date is after today in India | Pick today or earlier |
| "… has a character that can't be seen. Type it again." | Pasted text holds a hidden character | Type the text by hand |
| "A chosen skill is not in the list. Load the page again." | The form holds a skill the server doesn't know | Reload and choose again |
| "The list is full: there can be at most 1,000 skills." | The limit is reached | Skills can't be deleted. Ask for technical help |
| "You can't open this page" | The role has no right to it. The explanation below speaks only of the admin's pages | Use a role that has the right |
| People are signed out again and again | More than one app copy is running | Set `TASK_COUNT` to `1` and release |
| "The server could not do that. Try again." | A database call failed | Try again. If it stays: `aws logs tail /NAME --since 1h --filter-pattern '"A database call failed"'` |

## What is not done
**Left out on purpose**
- Bench people, candidates, matches and the dashboard (later modules).
- Deleting or merging skills, deleting positions, bulk edit, import, notices by email.
- Searching positions by text, picking several values in one filter, and a list of locations kept by the admin.

**Known to be missing or not tested**
- The new screens have no recorded look in a real browser, including on a 360 px wide phone. Between about 640 and 700 px the "cancelled" label may run into the date (estimated, not seen).
- Going back to the earlier version has not been tried.
- The time to save a position or skill (target: under half a second) has no test. Listing, filtering and downloading were tested with 2,000 positions.
- A download of more than about 65,000 matching positions would fail.
- In a spreadsheet set to split columns at semicolons, typed text after a semicolon might still run as a formula. This applies to all CSV downloads (not tried).
- Filters are forgotten when the page is reloaded or you leave Positions.
- "Position saved" may appear partly scrolled out of view. A skill added on the Skills screen while the list is still loading may not show until it is loaded again (both not tried).
- Nothing deletes old data after a set time. Decide this before using real people's data.

**Older statements in documents that are wrong**
- `infra/README.md` says 2 app copies for production (`TASK_COUNT`, `task_count`, cost table). Run one copy, as above.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Nothing: this work made none of its statements untrue |
| `infra/README.md` | Nothing: see the older statement above |
