# Threats: Today's room bookings in Bench Tracker

## In short
The new call itself is well protected: its own key, no sessions, nothing kept by Bench Tracker and a capped record. What must change is around it: the key can end up in Terraform's state and in the firewall's records, and with two copies a deactivated person may still see the new page. No code or set-up files were there, so what the design says about today's apps is not checked.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Room Booking: `GET /api/apps/bookings/today` | Anyone on the internet can send it; only a holder of the key gets data | Today's rooms, times, titles and bookers' names | 1, 2, 5 |
| Room Booking: anything else under `/api/apps/` | Anyone on the internet | Nothing | None: refused, and unknown callers' entries are capped |
| Bench Tracker: `GET /api/room-bookings/today` | Signed-in admin, recruiter, delivery manager | The same list, through Bench Tracker's server | 3, 4, 5 |
| Bench Tracker page `#/todays-rooms`, its link in the top bar and on Home | The same three roles | The list in the browser | None: plain text, nothing kept, the server checks the role |
| Bench Tracker's server calling Room Booking, and reading its answer | Bench Tracker's server | The key and the list | None: HTTPS only, no redirect, fixed error texts, 5 second limit |
| Room Booking: line in the Book dialog | People who book | Nothing | None: fixed text |
| The key in both apps' private settings (Secrets Manager, Terraform) | Whoever runs the apps, the release login | The call that gives the list | 1 |
| Room Booking's firewall and its records (now receive the key) | Our own team | Request headers, so the key | 2 |
| Table `app_call` | The app, whoever runs the apps | Time, app and result of calls | 5 |
| Daily deletion and `delete_old_app_calls()` | A timer in Room Booking | Old entries of `app_call` only | None: no input, deletes nothing else |

## Threats

### 1. Medium: The real key is copied into Terraform's state
- Where: `infra/` of both apps, the new secrets
- Kind: See data
- How: Terraform creates each secret with `not-set` and is told never to overwrite it. Done the usual way (a secret version whose changes are ignored), the next run still reads the current value and saves it in plain text in the state file. Someone who can read the state, such as a colleague or anyone using the release login, takes the key and calls Room Booking from anywhere for names and titles.
- Fix: Write `not-set` with the write-only field (`secret_string_wo` with a fixed `secret_string_wo_version`, Terraform 1.11 or newer), so Terraform neither reads nor saves the value. State in the design, as a rule and not as "should", that each release login may create and describe the new secret but not read its value (L33).
- Test: Given a made-up key put into the secret by hand, when Terraform runs again, then the state does not contain it, the secret still holds it, and the release login is refused when it asks for the value.

### 2. Medium: Room Booking's firewall can record the key
- Where: Room Booking `infra/`, the firewall in front of `/api/apps/*`
- Kind: See data
- How: A web firewall's logs and request samples hold request headers, `Authorization` included, unless told otherwise. The design keeps the key only out of the apps' own logs and errors. A team member with read-only access to AWS copies it from there and fetches the list.
- Fix: In the firewall's logging, redact the `authorization` header, and turn request sampling off on every rule and on the default action, since redacting the logs may not cover samples. Do the same for any other log in `infra/` that records headers.
- Test: Given a call with a made-up key to the test set-up, when the firewall's logs and samples and all other logs are searched, then the key is nowhere.

### 3. Medium: A deactivated person may still see the bookings on the other copy
- Where: Bench Tracker, `GET /api/room-bookings/today`
- Kind: Gain rights
- How: Bench Tracker runs two copies with sessions in memory. An admin deactivates someone, or takes away their role, on one copy, while that person is signed in on the other. Unless the app re-reads the user at each request (the design doesn't say, and there was no code to check), their session lives on, and they can read names and titles as long as they use it every 30 minutes. This breaks REQ-10.c.
- Fix: Before it asks Room Booking, the call reads the signed-in user from the database and answers 401 or 403 if the user is deactivated, their sessions were meant to end, or the role is not one of the three. Copies and settings stay as answered. If the app already does this for every request, write that in the design.
- Test: Given a recruiter signed in on copy B, when an admin on copy A deactivates them or changes their role to Member, then their next call on copy B gets no booking data and Room Booking is not asked.

### 4. Low: A second company would see the same bookings
- Where: Bench Tracker, `GET /api/room-bookings/today`
- Kind: See data
- How: Bench Tracker can store several companies, and the requirements give all of them this one list. Today the product plan has one company. Whoever adds a second one should think about REQ-10 again.
- Fix: None now.
- Test: None now.

### 5. Low: Nobody can tell which person saw the list
- Where: Table `app_call`
- Kind: Deny an action
- How: The record names only the calling app, so a person who copies titles and names can't be traced. The requirements accept this and say that P6 is met only in part. The approver should know it.
- Fix: None now.
- Test: None now.

## Handled well
- The key works only under `/api/apps/**`, sessions don't count there, and it is compared in constant time against a hash.
- The key goes only to an HTTPS address, redirects are not followed, and errors are logged as fixed texts.
- `/api/apps/*` is never cached by CloudFront. Caching it could hand the list to a caller without a key.
- The entry is committed before the list is sent, and unknown callers can write at most 100 entries a day, one connection at a time.
- The answer lists its five fields one by one, and both screens show them as plain text.
