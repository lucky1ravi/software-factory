# Security review: Record calls from other apps and delete entries after a year

## In short
I found no High or Medium hole in T-002: the list goes out only after its entry is written, strangers' entries are capped, and the app's login can neither change nor delete the record. One thing outside this task matters before release: the firewall still keeps sample requests, so no real key may be set until the infrastructure steps in `08-tasks.yaml` are done. This is from reading the code; I ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/Application.java` | Turns on timers, for the deletion | None: the only timer is the new deletion |
| `backend/src/main/java/com/wissen/product/apps/AppKeyFilter.java` | Records calls that it refuses | None: the answer stays 401 or 404, and nothing that was sent is stored |
| `backend/src/main/java/com/wissen/product/apps/CallRecord.java` | Writes the record, with a cap of 100 a day for unknown callers | None: fixed values passed as parameters, counted under a lock, fixed log texts |
| `backend/src/main/java/com/wissen/product/apps/OldCallDeletion.java` | Calls the deletion one minute after start and every 6 hours | None: takes no input, logs a fixed text |
| `backend/src/main/java/com/wissen/product/apps/TodaysBookingsController.java` | Records the call before the list is sent; fixes the answer's type | None: no list without a written entry |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | Hands the record to the key filter | None: the rules for who may call are unchanged |
| `backend/src/main/resources/db/migration/V7__app_calls.sql` | New table, rights and deletion function | None: read and add only; the function has a fixed search path and is revoked from PUBLIC |

## Threats

### 1. Low: The firewall's request samples would show the key
- Where: `app/infra/firewall.tf`
- Line: `sampled_requests_enabled   = true`
- Kind: See data
- How: Once a real key is set, someone of our team who can view the firewall in the AWS console can read the `Authorization` header in a sample of Bench Tracker's call, and then fetch the list. This change doesn't touch the file, and the approved tasks list it as a step before release, not as part of T-002.
- Fix: Before a real key is set, set `sampled_requests_enabled = false` in all three places, as `before_release` in `08-tasks.yaml` says.
- Test: Given the deployed firewall and a made-up key, when a call is made with it, then no sample and no log shows the header.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | No fix agreed: `app_call` holds only time, app and result, as the requirements accept |

## Handled well
- `today()` writes the entry before it returns the list, and answers 500 if it can't.
- A stranger's call takes at most one database connection at a time, and none once the day is known to be full.
- The app's login has only `SELECT` and `INSERT` on `app_call`; deleting goes through a function that removes only entries older than one year.
- No log line holds the error's own text, the key, names or titles.
