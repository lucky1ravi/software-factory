# Design: ask why a customer cancels

## In short
The customer's "Cancel token" button now opens a question with an optional reason and note. The app saves them in two new tables in the same database, and the admin dashboard shows today's counts for each branch. It runs inside the existing smart-queue app and adds no monthly cost. The easiest thing to get wrong is letting a note slip into a log or an answer, or counting a cancellation that the customer didn't make.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.5 | Used today |
| Web pages | Plain HTML, JavaScript and Bootstrap 5 | Used today |
| Database | PostgreSQL, H2 for development | Used today |
| Tests | The existing Java tests, API checks and browser checks | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Customer's token page | Cancels a token | First asks why, with the notice, four reasons and a note |
| Cancelling in the app | Sets a token to CANCELLED | When the customer cancels their own token, also saves the cancellation, in the same transaction |
| Admin dashboard | Charts, busy hours, advice | Also shows "Today's cancellations by reason" for each branch |
| Database | Tokens and the rest | Two new tables: `token_cancellation` and `cancellation_log` (adr/1-keep-reasons-in-their-own-tables.md) |
| Installation notes in `docs/` | How to run the app | Also what a live installation must switch on, including `APP_REQUIRE_HTTPS_FOR_REASONS=true` (adr/2-encrypt-the-whole-database-at-rest.md), how to set it to `false` for a local try with Docker Compose, and how to correct or erase a reason or note |
| Staff screen, display board, waiting-time service, midnight cancelling | As today | No change |

## Main flow
```mermaid
sequenceDiagram
  Customer->>Page: Cancel token
  Page-->>Customer: Question with notice, reasons and note
  Customer->>App: Confirm cancellation (reason and note, both optional)
  App->>App: Take the queue lock and read the token again
  alt Still cancellable
    App->>Database: In one transaction: token CANCELLED, cancellation row, log row
    App-->>Page: "Token A-57 is cancelled"
  else Not cancellable any more
    App-->>Page: Refused, with the token's state. Nothing saved
  end
```

## API
The code map doesn't name the calls. `POST /api/tokens/{id}/cancel` stands for the call that cancels a token today. Keep its real path and method.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `POST /api/tokens/{id}/cancel` (changed) | As today | Takes an optional body `{"reason": "...", "note": "..."}`. For the token's own customer it also saves the cancellation. The answer never holds the note. A staff cancellation works as today and saves nothing new | 400 for an unknown reason or a note over 200 characters. 403 for another customer's token, or a reason or note from anyone but the token's customer. 409 with the token's state when it can't be cancelled, or already is. 400 for a reason or note without HTTPS on a live installation. Nothing changes in any of these | REQ-1, REQ-2, REQ-4, REQ-5, REQ-9 |
| `GET /api/admin/cancellation-counts` (new) | Organization admin | For each branch of the signed-in admin's organization: today's five counts, with zeros. It takes no organization or branch number | 401 when not signed in, 403 for staff and customers | REQ-7, REQ-8 |

Reasons are sent as `WAITED_TOO_LONG`, `PLANS_CHANGED`, `BOOKED_BY_MISTAKE` or `OTHER`. No reason is sent as an absent field.

If another customer call also cancels a token today (for example, cancelling an appointment after check-in), it takes the same body, asks the same question and uses the same code.

## Easy to get wrong
- **A note must not leak:** don't link the new row from the token object, so it can't appear in token answers or live updates. Check the length in the service code and refuse with a fixed message. Spring's standard validation error logs the rejected text. Don't log request bodies or database parameters for this call.
- **Who cancelled:** a cancellation row is written only when the signed-in account is the token's own customer. Staff, midnight and appointment cancelling before check-in write none.
- **Two people at the same moment:** staff may call the token while the customer confirms. Read the state again inside the queue lock that the app already uses. Keep the lock until the transaction has committed.
- **Sent twice:** the second request finds the token CANCELLED and gets 409. The primary key on the cancellation row also stops a second one. The page disables the button while it waits.
- **Live updates while the question is open:** an update must not close the question or clear the note. On 409 the page closes it and says why, such as "your visit is already completed. No reason or note was saved."
- **Lost connection:** the page says that the cancellation did not go through, then reads the token again after reconnecting. If only the answer was lost, the page must show "cancelled".
- **HTTPS behind a load balancer:** the app must read the forwarded protocol from the proxy, or it refuses every reason. The setting `app.require-https-for-reasons` is `true` by default. Only `run-local.sh` and tests set it to `false`. Docker Compose passes `APP_REQUIRE_HTTPS_FOR_REASONS: ${APP_REQUIRE_HTTPS_FOR_REASONS:-true}` to the app. A person who tries the app locally with Compose over plain HTTP sets `APP_REQUIRE_HTTPS_FOR_REASONS=false` themselves. Test that with Compose and nothing set, a reason sent over plain HTTP gets 400 and the token keeps its place.
- **"Today":** count from midnight to the next midnight in the branch's zone, not the server's. Don't use the database's current date.
- **Counting 200 characters:** count code points in the page and in the app, so an emoji counts as one in both. A note of only spaces is saved as empty, before the length check.
- **Other people's tokens:** test that reading a token with another customer's account is refused today. If it isn't, fix that in this work (REQ-6.c).
- **Counts that fail to load:** show "Couldn't load the counts", never zeros. The other charts still load.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Cancel a token | 95% of calls in under 500 ms | 50 customers cancel at once |
| Open the counts | 95% of calls in under 500 ms | 10 branches and 10,000 cancellation rows |

## What I assumed
- A small installation: up to 20 organizations and 500 customer cancellations a day.
- All branches are in India. If a branch has no time zone today, one setting `app.branch-time-zone` (`Asia/Kolkata`) gives the local time of all of them. **Before a branch in another zone is added, each branch needs its own zone.** The saved times stay correct.
- The queue lock that the code map mentions also covers cancelling.
- No live installation exists. This work doesn't set one up.

## Duties from industry.md
- **P1:** the only new personal data is the reason, the note, and who saved them and when.
- **P2:** the question shows the approved notice before the customer confirms.
- **P3: not fully met.** Consent is given in the app, but withdrawn only by contacting the organization. A person must accept this or change it before real customers use it.
- **P4:** handled outside the app within 30 days. The admin can't reach the database, so whoever runs the installation makes the change, using the steps in `docs/`, and notes who did it.
- **P5: the request goes against it.** There is no deletion date and no deletion job. Reason and note live as long as the token record, and the app's log rows are never deleted.
- **P6:** encryption as in adr/2-encrypt-the-whole-database-at-rest.md, and a log of who saved.
- **P7:** unchanged by this work.
- **P9:** no outside service gets the reason or note. A live installation on AWS keeps them in Mumbai.
- **P10:** tests use invented people.

## Not needed now
- Encrypting single columns: encrypting the whole database meets REQ-4.d.
- A table of ready-made daily counts: counting today's rows is quick.
- Live updates of the counts: reloading the dashboard is enough.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The question before the existing cancel call. "Keep my token" sends nothing. A 409 says why. A lost connection is reported, then the token is read again |
| REQ-2 | Optional note, checked in the page and again in the app. Over 200 is refused and the token stays |
| REQ-3 | The exact notice from the PRD at the top of the question, wrapping at 360 pixels |
| REQ-4 | One `token_cancellation` row per token. HTTPS is required on a live installation, and its database and backups are encrypted |
| REQ-5 | No call changes or removes a reason or note. A second cancel gets 409. `cancellation_log` has no link that deletes its rows. A person with database access can still correct or erase |
| REQ-6 | No call returns a note. Nothing sends it to the waiting-time service, notifications or any outside service |
| REQ-7 | The counts call, grouped by branch and reason for the branch's local day, shown on the dashboard |
| REQ-8 | The counts call allows only admins and uses their own organization |
| REQ-9 | Only a customer's own token cancellation writes a row, also for tokens from a check-in. Older cancellations have no row |
| REQ-10 | The cancellation row stays as long as its token and is deleted with it by the database |
