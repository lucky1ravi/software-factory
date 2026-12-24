# Customers are asked why they cancel, and admins see today's counts (T-002)

## Why
Cancelling only set the token to CANCELLED. No reason was asked or saved, and there was nothing to count.

## Plan
1. Save the cancellation in the same locked transaction, only for a customer's own token.
2. Add the admin counts call, grouped by branch for the branch's local day.
3. Replace the browser's "Cancel this token?" box with the question, and show the counts on the dashboard.

## What changed
| File | Change |
| --- | --- |
| `CancellationService` (new), `TokenCancellationRepository` | Save the row and, with a reason, the log entry; count today |
| `QueueService`, `CustomerController`, `Requests` | The cancel call takes an optional reason; an unknown one gets 400 |
| `AdminController` | New `GET /api/admin/cancellation-counts`; staff cancelling now commits before the queue lock is released |
| `application.yml` | `app.branch-time-zone`, default `Asia/Kolkata` |
| `customer.html`, `customer.js`, `common.js`, `app.css` | The question with notice and reasons; on 409 the page says why |
| `admin.js` | "Today's cancellations by reason" for each branch, or "Couldn't load the counts" |

## How it was tested
The acceptance tests failed first (no counts call, nothing saved). Then all tests of the app passed, 47 in total. New unit test: `CancellationReasonTest` (an unknown reason is refused without repeating it). The two changed scripts pass a syntax check.
**Not tested:** nothing was tried in a browser. A person should check REQ-1.c ("Keep my token"), REQ-3.a, REQ-3.b (360 pixels), the 409 message and the dashboard.

## Risk
- **Browser check:** `app/tests/ui_test.js` still expects the old box, so "customer cancel via UI" should fail. The line to change is under `first` in `08-tasks.yaml`; I may not edit that file.
- **Not ready to go live alone:** the notice already mentions a note, but the note field and the HTTPS rule come with T-003. A reason is accepted over plain HTTP until then.
- The dashboard shows all branches even when the branch filter picks one (REQ-7).

## What I noticed
A lost connection still shows the old "Cannot reach the server" message; T-004 covers it.
