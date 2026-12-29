# Handover: Room Booking can give today's bookings to Bench Tracker

This covers Room Booking, the first of two apps. The "Today's rooms" page belongs to Bench Tracker and is handed over with that app.

## For users
- When you book a room, the booking window now says: "Your name and title also show in Bench Tracker."
- Bench Tracker can ask for today's bookings (India time): room, start, end, title and who booked. Cancelled bookings are left out; ones that have ended are included. It gets no email addresses or other account details.
- Signing in, booking, cancelling, rooms and accounts work as before.

## How to show it
Before the demo, someone technical sets up a key (see "How to run it"). Show it between 08:00 and 19:00 India time, so that a room can still be booked for today.

1. Open Room Booking and sign in. You see **Rooms** for today.
2. Press **Book Neem** (or another room with free time). The window shows "Your name and title also show in Bench Tracker."
3. Keep today, pick a free time, enter the title "Release check" and press **Book room**. You see "Booked Neem".
4. The technical person runs the call under "How to run it". The answer lists the booking with room, start, end, title and your name.
5. Run the same call without the `-H` part. It is refused (401) and shows no bookings.
6. Open **My bookings** and press **Cancel** on the booking.
7. Run the call with the key again. The cancelled booking is gone.

## How to run it
**Status.** The changes are in the app's code. The AWS steps in the release plan (`11-release-plan.md`) are written as not yet done; follow that plan to put them live.

**New setting:** `APPS_BENCHTRACKER_KEY`, a random key of 32 or more visible characters without spaces, the same in both apps, and a different one for staging and production. It is read at start, so setting, changing or removing it needs a restart, which signs everyone out. Without a usable key every call is refused and the rest of the app works.

**On your own computer:** put `APPS_BENCHTRACKER_KEY=` followed by the output of `openssl rand -hex 32` into `.env`, set the same value as `KEY` in your shell, then:

| Command | What it should show |
| --- | --- |
| `docker compose up --build -d` | The app starts |
| `curl -sf http://localhost:8080/actuator/health` | Answers once the app is ready |
| `curl -sS -i -H "Authorization: Bearer $KEY" http://localhost:8080/api/apps/bookings/today` | 200, `Cache-Control: no-store` and a list `bookings` (empty if there are none) |

**On AWS:** the key is the secret `NAME/APPS_BENCHTRACKER_KEY`. The release plan has the commands to set it (steps 7 and 12), and the Terraform changes it needs: the new secret, firewall request sampling off, and a duplicate block removed from `infra/web.tf`. The copy of the code this handover was written from does not contain these `infra/` changes. Check that they are on `main` before releasing. Do not set a real key until they are applied.

**In step 12 of the plan**, set `$URL` again from production's `address` output before the check. Otherwise the call goes to staging and gets 401.

**New data:** a table `app_call` (time, calling app, result), created by itself at start. **New job:** entries older than one year are deleted one minute after each start and then every 6 hours.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| Every call gets 401; the log says "No usable key in APPS_BENCHTRACKER_KEY" | No key, `not-set`, too short, or it has spaces | Set a key and restart |
| Calls get 401 although a key is set | The two apps have different keys, one was not restarted, or the `Authorization` header is lost on the way | Set the same value in both and restart every copy; check that CloudFront passes the header on |
| A call gets 404 | The key is right, but the address or method is wrong | Use `GET /api/apps/bookings/today` |
| A call gets 500; the log says "Today's bookings for another app can't be read." | The database can't be read | Check the database |
| A call gets 500; the log says "A call from another app can't be recorded." | The call record can't be written; no bookings are given out without it | Check the database |
| Log: "Old entries of the call record can't be deleted." | The database refused the clean-up | It is tried again in 6 hours; check the database if it repeats |
| Log: "A call from an unknown caller got no entry: too many at once." | Many strangers calling at the same moment | Nothing is given out; look at where the calls come from |

To switch the call off, set the secret to `not-set` and restart (release plan, "Undo").

## What is not done
**Left out on purpose:** booking or cancelling from Bench Tracker, other days, filters, download, a screen for keys, a record of which person looked, and a fuller privacy notice, consent records and requests to see, correct or erase data.

**Before a real key is set on AWS** (open in the code we checked; the release plan covers them):
- `infra/` does not create or pass `APPS_BENCHTRACKER_KEY`, so Room Booking would have no key and Bench Tracker's page would say "Today's bookings can't be loaded".
- `infra/firewall.tf` still records request samples in all three places. With a real key, people with AWS console access could read it there.

**Known faults and gaps:**
- `.env.example` has no `APPS_BENCHTRACKER_KEY=` line, so someone setting up a local run from it isn't told about the key, and every call is refused.
- The new line in the booking window is small grey text. The approved prototype showed a highlighted notice, so people may overlook it.
- On AWS, whoever runs the apps cannot read the call record, because only the app reaches the database. It was meant to be readable when someone asks who called.
- Not checked by a person or on a running AWS set-up: the line at 360 px width, the clean-up running by itself, the limit of 100 across a restart, the speed targets, and that CloudFront passes the key on.
- Between CloudFront and the load balancer, traffic (key and names included) is unencrypted inside AWS, as sign-ins are today.

**In the release plan:**
- Step 8: the two test bookings on staging are never cancelled. They use up two of that account's 3 bookings to come during testing; cancel them yourself.
- A first install sets production to 2 copies, as `infra/README.md` does, but the design says Room Booking stays at one. With two, the sign-in limit of 30 tries a minute is counted in each copy and it costs more. Decide before the first production install.
- Step 8, "no sample requests in the WAF console": the firewall is global (us-east-1), not in Mumbai. Looking in Mumbai shows nothing and proves nothing. With `web_firewall = false` there is no firewall to look at.
- The database is backed up, but not the Terraform state or `.tfvars` files. Check that versioning is on for the state bucket and keep a copy of `.tfvars` before step 3.
- It does not say how to get a missing staging or UAT mark (release that commit to staging, then UAT sign-off), or what to do if step 5 shows that Terraform would overwrite the key.

**Bench Tracker (the other app; its code was not looked at here):**
- The text under "You can't open this page" mentions only the admin's pages. A Member refused "Today's rooms" would probably read that wrong explanation, although the page is not only for admins.
- It runs two copies with sign-ins kept in memory. Unless it already checks the account at every request, a person deactivated or losing a role on one copy may keep using Positions, Skills, user management, the change log and CSV downloads on the other until 30 minutes unused. The new work protects only the new call.
- Someone deactivated and then reactivated may go on with an old sign-in on the other copy, also on the new page, unless deactivating raises the stored sign-in reset count.

**Older mistakes in documents, left as they were:**
- `.env.example` says the first password needs at least 12 characters and is changed at first sign-in; the app asks for 8 and does not force a change. `infra/README.md` also says it is changed at first sign-in.
- `.env.example` and `infra/README.md` describe password by email and company sign-in, which this app does not have.

**To update when the `infra/` changes are in** (`infra/README.md` was not edited): it says passwords are made by Terraform (this key is set by a person), its set-up steps do not mention the key, and it does not say that firewall sample requests are off.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | New line under the office's rules, new section "Calls from Bench Tracker", one row under "What is protected", and how long the call record is kept |
