# Threats: Today's room bookings in Bench Tracker

## In short
The design now closes all three earlier Medium threats (key in Terraform's state, key in the firewall's records, deactivated person on the other copy), and I found no new High or Medium one; no code or set-up files were there, so what it says about today's apps is not checked. One thing for the build: I couldn't check that Terraform can run again without the right to read the secret's value, and if it can't, the release stops (nothing leaks), which must not be solved by granting that right.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Room Booking: `GET /api/apps/bookings/today` | Anyone on the internet can send it; only a holder of the key gets data | Today's rooms, times, titles and bookers' names | 2 |
| Room Booking: anything else under `/api/apps/` | Anyone on the internet | Nothing | None: refused, and unknown callers' entries are capped |
| Bench Tracker: `GET /api/room-bookings/today` | Signed-in admin, recruiter, delivery manager | The same list, after a check of the person in the database | 1, 2 |
| Bench Tracker page `#/todays-rooms`, its link in the top bar and on Home | The same three roles | The list in the browser | None: plain text, nothing kept, the server checks the role |
| Bench Tracker's server calling Room Booking, and reading its answer | Bench Tracker's server | The key and the list | None: HTTPS only, no redirect, fixed error texts, 5 second limit |
| Bench Tracker session, now with a fingerprint of the account | Bench Tracker's server | Whether the new call answers | None: one-way, and a session without it is refused |
| Room Booking: line in the Book dialog | People who book | Nothing | None: fixed text |
| The key in both apps' private settings (Secrets Manager, Terraform) | Whoever runs the apps; the release login may fill it but not read it | The call that gives the list | None: write-only value, reading denied to the release login |
| Room Booking's firewall and other logs, which now receive the key | Our own team | Request headers | None: header redacted or left out, sampling off |
| Table `app_call` | The app, whoever runs the apps | Time, app and result of calls | 2 |
| Daily deletion and `delete_old_app_calls()` | A timer in Room Booking | Old entries of `app_call` only | None: no input, deletes nothing else |

## Threats

### 1. Low: A second company would see the same bookings
- Where: Bench Tracker, `GET /api/room-bookings/today`
- Kind: See data
- How: Bench Tracker can store several companies, and the requirements give all of them this one list. Today the product plan has one company. Whoever adds a second one should think about REQ-10 again.
- Fix: None now.
- Test: None now.

### 2. Low: Nobody can tell which person saw the list
- Where: Table `app_call`
- Kind: Deny an action
- How: The record names only the calling app, so a person who copies titles and names can't be traced. The requirements accept this and say that P6 is met only in part. The approver should know it.
- Fix: None now.
- Test: None now.

## Handled well
- The new Bench Tracker call reads the person's state, role and account fingerprint from the database before it asks Room Booking, so it holds with two copies.
- Terraform writes only `not-set`, with the write-only field, and the release login is denied reading the value.
- The `Authorization` header is redacted or left out in every log in front of Room Booking, and request sampling is off.
- The key works only under `/api/apps/**`, sessions don't count there, and it goes only over HTTPS without following redirects.
- The entry is committed before the list is sent, and unknown callers can write at most 100 entries a day.
