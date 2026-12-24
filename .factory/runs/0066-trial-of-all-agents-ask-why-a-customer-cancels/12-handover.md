# Handover: customers are asked why they cancel

## For users
**Customers.** When you press **Cancel token**, the app now asks why. You can pick "Waited too long", "Plans changed", "Booked by mistake" or "Other", and add a short note (up to 200 characters). Both are optional. "Keep my token" leaves you in the queue. A notice on the same screen says what is saved and who sees it. If the connection drops, "Reconnect" shows whether your token was cancelled.

**Organization admins.** The dashboard has a new part, "Today's cancellations by reason". It shows, for each of your branches, today's number for each reason and for "No reason given". You see numbers only, never the notes. It counts only customers' own cancellations, from the day of the update.

**Staff and walk-in customers.** Nothing changes.

## How to show it
Start with `ENFORCE_OPENING_HOURS=false ./run-local.sh`, which also accepts reasons on your own computer. The screens were not tried in a browser during development, so rehearse first.

1. Open http://localhost:8080 and log in as `demo@demo.com` / `demo123`.
2. **Get token** → ABC Hospital → Main Campus → Doctor Consultation → **Get token**. If you already have a token there, cancel it first.
3. Under **My tokens** press **Cancel token**. The question and the notice appear.
4. Press **Keep my token**. The token is still there.
5. Press **Cancel token** again, pick **Waited too long**, type a note and press **Confirm cancellation**. You see "Token … is cancelled".
6. In a second browser log in as `admin@abc.com` / `admin123` and open **Dashboard**. Under "Today's cancellations by reason", Main Campus counts it under "Waited too long". The note appears nowhere.
7. Take and cancel another token without a reason, then reload the dashboard. "No reason given" goes up by 1.

## How to run it
**Settings**

| Setting | Default | What it does |
| --- | --- | --- |
| `APP_REQUIRE_HTTPS_FOR_REASONS` | `true` (`run-local.sh` sets `false`) | A reason or note is accepted only over HTTPS. With Docker Compose over plain HTTP they are refused |
| `APP_BRANCH_TIME_ZONE` | `Asia/Kolkata` | Where "today" starts and ends in the counts. `docker-compose.yml` does not pass it on |

**Data.** Two new tables, `token_cancellation` and `cancellation_log`, are created at start. No existing data changes. No new jobs.

**Before real customers use it**, work through "Before real customers use it" in `docs/installation.md`. The same file explains how to see, correct or erase a reason or note when a customer asks.

**Before updating**, rehearse on a copy of the data: the new tables have not been tried on PostgreSQL, and the Docker images were not built during development. Back up the database first.

**Checks after updating (Docker Compose)**

| Command | It should show |
| --- | --- |
| `docker compose logs backend` | The app has started, without `Error executing DDL` |
| `docker compose exec db psql -U smartqueue -d smartqueue -c "\d token_cancellation" -c "\d cancellation_log"` | Both tables; `token_cancellation` has a foreign key to `queue_token` with `ON DELETE CASCADE` |

The app can start even if a table was not created, so run both.

**Going back** to the previous version keeps your data. Leave the two tables in place. Cancellations made while the old version runs are never counted. Ask people to reload open pages: a customer page left open from the new version can still cancel, but its reason and note are not saved.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "A reason or note can only be sent over a secure (HTTPS) connection. Your token is not cancelled." | The app is reached over plain HTTP, or the proxy does not send `X-Forwarded-Proto` or is not on a private address | Set up HTTPS and the proxy. The customer can cancel without a reason meanwhile |
| "The cancellation did not go through. The connection is lost." | No network, or the server is down | Restore the connection and press **Reconnect** |
| "Token … can't be cancelled any more, because …" | Staff started serving it, or it was already finished or cancelled | Nothing; no new reason or note was saved |
| "Your note has … characters. The limit is 200." | Note too long | Shorten it |
| "Couldn't load the counts" on the dashboard | The counts could not be fetched | Reload; if it stays, check the backend log |
| Fewer counted than cancelled tokens | Staff, midnight and earlier cancellations are not counted | Nothing |
| `Error executing DDL` at start | A new table could not be created | Check the database account's rights; go back if it stays |

## What is not done
**Left out on purpose**
- No list of notes, and no way to read them in the app.
- No past days, percentages or export of the counts.
- No screens to see, correct or erase this data or to withdraw consent. The organization answers such requests outside the app within 30 days.
- No new deletion date or deletion job for tokens.

**To be accepted or changed by the owner before real customers**
- Consent is given in the app but withdrawn only by contacting the organization, which is not as easy.
- The record of who saved a reason or note is never deleted.
- Where a branch has one cancellation, the admin can tell whose reason it is.
- One customer can push a count up by taking and cancelling tokens repeatedly.

**Known to be missing**
- One time zone for all branches' counts.
- The pages were not tried in a browser: "Keep my token", the notice on a 360-pixel phone, a token that staff start serving while the question is open, lost connection and "Reconnect", and the dashboard part.
- The API test and browser test were not run on this version. The browser test's "customer cancel via UI" check still expects the old box, so it is expected to fail until `tests/ui_test.js` is updated.
- If a customer closes the question after a lost connection instead of pressing "Reconnect", no message says whether the token was cancelled.
- The screenshots in the user guide do not show the new question or dashboard part.

**Found in documents and settings, older than this work, left as they are**
- The configuration guide says to set `SEED_DEMO=false` and `JWT_SECRET` for real use, but `docker-compose.yml` does not pass `SEED_DEMO` on and contains a fixed, public `JWT_SECRET`.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Cancel call and counts call, new tables, test count, the two new settings, Docker note |
| `docs/user-guide.md` | The cancel question; the new dashboard part |
| `docs/api-reference.md` | Body and refusals of the cancel call; the counts call |
| `docs/database.md` | The two new tables, key and link rules, time zone, what was tried on PostgreSQL |
| `docs/configuration-and-security.md` | The two new settings; HTTPS and proxy for reasons |
| `docs/installation.md` | Plain HTTP behaviour, conditions for real customers, how to correct or erase, two troubleshooting rows |
| `docs/testing.md` | 75 Java tests and their classes; which tests were not run |
| `docs/architecture.md` | `CancellationService` |
