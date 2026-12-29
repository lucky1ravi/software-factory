# Calls from other apps are now recorded, and entries go after a year

## Why
T-001 let Bench Tracker read today's bookings but kept no record of calls (REQ-6, REQ-7; duties P5 and P6). There was no table, and no timer to delete old entries.

## Plan
1. Add `V7`: table `app_call`, read and add rights only, and a delete-old function.
2. Record every outcome: answered or failed before the reply, refused in the key filter.
3. Cap entries for unknown callers at 100 per India day.
4. Run the deletion on a Spring timer.

## What changed
| File | Change |
| --- | --- |
| `V7__app_calls.sql` | Table, index, rights and `delete_old_app_calls()` (entries older than one year only) |
| `apps/CallRecord.java` (new) | Writes entries. Cap under a database lock, one unknown caller at a time, a full day remembered |
| `apps/OldCallDeletion.java` (new) | Runs 1 minute after start, then every 6 hours |
| `apps/AppKeyFilter.java`, `config/SecurityConfig.java` | Refused calls are recorded |
| `apps/TodaysBookingsController.java` | The list is sent only after its entry is saved; a failed read is recorded. The answer is always JSON, whatever `Accept` says |
| `Application.java` | Timers switched on |
| `db/sample/V7.sql`, `apps/CallRecordingTest.java` | Sample row and unit tests |

## How it was tested
- All backend tests: 168, no failures or errors, none skipped. This includes `CallRecordTest`, `KeysStaySecretTest`, `OldCallEntriesTest` and `UpgradeTest`. All screen tests: 63 of 63 (no screen changed).
- New in `CallRecordingTest`: a refused call stays refused when it can't be recorded; a full day is not counted again; the app's login can't change or delete entries; another `Accept` header still gets the recorded list.
- I did not run the new tests before the change, and did not compare against a copy with `diff`: the sandbox refused reading the copy.
- No walk added, since no screen changed.

## Risk
- If the record can't be written, Bench Tracker gets 500 and its page shows its message. The log says "A call from another app can't be recorded."
- A failed deletion only shows as an error line in the log; it is tried again 6 hours later.
- Not checked here: the timer firing by itself, and the cap across a real restart.

## Before release (a person's steps)
The `before_release` list in `08-tasks.yaml` still applies (secret, firewall and log settings, `.env.example`). A real key may be set once this is merged and released.

## What I noticed
Nothing.
