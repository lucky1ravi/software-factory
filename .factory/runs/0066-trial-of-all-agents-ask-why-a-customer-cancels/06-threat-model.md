# Threats: ask why a customer cancels

## In short
The design is sound where it matters most: a note can't travel with token data, no call returns it, and the counts are tied to the signed-in admin's organization. One thing should change: Docker Compose turns off the check that refuses a reason or note sent without HTTPS. The rest is worth knowing, mostly about what the counts and the kept records can reveal.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `POST /api/tokens/{id}/cancel` | As today: the token's customer, and staff | Token state, reason, note, log row | 1, 3 |
| `GET /api/admin/cancellation-counts` | Organization admin | Today's counts for each branch of their organization | 2 |
| Table `token_cancellation` | The app, whoever runs the installation | Reasons and notes | 5 |
| Table `cancellation_log` | The app, whoever runs the installation | Which account saved something, for which token, when | 4 |
| Database backups and snapshots | Whoever runs the installation | All of the above | 4 |
| Setting `app.require-https-for-reasons` | Whoever starts the app | Whether a reason or note is accepted without HTTPS | 1 |
| Manual correction and erasure in the database | Whoever runs the installation | Reasons and notes | 5 |

## Threats

### 1. Medium: A server started with Docker Compose accepts notes without HTTPS
- Where: `05-architecture.md`, "HTTPS behind a load balancer", setting `app.require-https-for-reasons` in Docker Compose
- Kind: See data
- How: Docker Compose is one of the two ways to start the app, and no live installation is described. Someone puts it on a server for real customers with that file, which sets the check to `false`. A person on the same network, such as the branch's Wi-Fi, then reads reasons and notes sent over plain HTTP, although the app was meant to refuse them (REQ-4.c, P6).
- Fix: Docker Compose doesn't fix the value to `false`: it passes `APP_REQUIRE_HTTPS_FOR_REASONS`, with `true` when nothing is set. A person who tries the app locally with Compose sets it to `false` themselves. The going-live conditions in `docs/` (adr/2) also name this setting as `true`.
- Test: Given the app started with Docker Compose and nothing set, when a customer sends a reason over plain HTTP, then the answer is 400, and the token keeps its place.

### 2. Low: A count of one shows whose reason it was
- Where: `GET /api/admin/cancellation-counts`
- Kind: See data
- How: An admin sees which tokens were cancelled today. When a branch has one customer cancellation, or the admin reloads the dashboard before and after one, the count that rose gives that customer's reason. The note stays hidden. The counts for each branch were decided in the requirements (REQ-7), so this is no change to demand. Whoever accepts the notice of REQ-3 should think about it again, because it speaks only of "how many".
- Fix: None needed now. If it matters, show the reasons for a branch only from a set number of cancellations, which would change REQ-7.
- Test: Given one customer cancellation today, when the admin opens the dashboard, then the accepted behaviour is shown.

### 3. Low: One customer can push up the "Waited too long" count
- Where: `POST /api/tokens/{id}/cancel`
- Kind: Change data
- How: A customer, or a script with its own account, takes a token, cancels it with "Waited too long" and repeats this while the branch is open. The branch manager then sees long waits that didn't happen. The requirements count tokens, not people (REQ-9), so the branch manager should know that the figures can be pushed.
- Fix: None needed now. If it happens, count each account once for each branch and day, which would change REQ-7.
- Test: Given one account that cancels three tokens today, when the admin opens the dashboard, then the accepted behaviour is shown.

### 4. Low: The record of who saved is kept forever
- Where: Table `cancellation_log`
- Kind: See data
- How: A stolen copy of the database shows which account cancelled which token and when, for years, also after the token is deleted. The design keeps the rows without an end date, which goes against P5 and is longer than REQ-5 asks for. A person should set a date.
- Fix: Once a date is agreed, delete rows that are older than one year and whose token no longer exists.
- Test: Given a row older than one year whose token is deleted, when the deletion runs, then the row is gone, and a row 364 days old stays.

### 5. Low: Reading notes in the database leaves no record
- Where: Table `token_cancellation`, adr/2-encrypt-the-whole-database-at-rest.md
- Kind: Deny an action
- How: Whoever has access to the running database can read all notes, and nothing shows that they did. P6 asks for a record of who saw or changed personal data. The design only has the person note a correction or erasure.
- Fix: The going-live conditions in `docs/` say that each person uses their own database account, and that the database records their sign-ins for at least one year, without logging query values.
- Test: Given a live installation, when a person signs in to the database, then the record names them and holds no note text.

## Handled well
- The token object has no link to the two new tables, so a note can't slip into token answers or live updates.
- The counts call takes no organization or branch number: it uses the signed-in admin's own organization.
- A reason or note is accepted only from the token's own customer, and another customer's token gets 403.
- The length is checked in the service with a fixed message, and request bodies and database parameters aren't logged, so notes stay out of the logs.
- The state is read again inside the queue lock, held until commit, and the primary key stops a second row.
