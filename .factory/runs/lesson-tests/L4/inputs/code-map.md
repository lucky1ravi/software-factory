# smart-queue today

smart-queue replaces standing in line with digital tokens, for hospitals, banks, offices and service centres. One installation serves many organizations, and each has one or more branches. This map was made by hand from commit `a9cc0c2` of the branch `master` (22 December 2026), mostly from the files in `docs/`.

## People

- **Customer:** finds an organization, takes a token, books appointments, follows the queue and rates the visit. Needs an account.
- **Staff:** work at the one counter that is assigned to them, and call and serve customers.
- **Organization admin:** sets up branches, departments, services, counters and staff, and sees the numbers. Whoever registers an organization becomes its admin. Nobody stands above the organizations.
- **Walk-in customer:** gets a printed ticket from staff and watches the display board. Needs no account, and gets no notifications.

## What it does

- **Branches:** each has its own queues, counters, staff, opening hours and address. Customers can sort branches by distance.
- **Departments, services, counters:** a department is one queue. Its services share that queue, but have their own token letters. A counter serves one department, or all departments of its branch. It counts as open only when it's switched on and has an active staff member.
- **Tokens:** such as `A-57`. Numbers start at 1 every day for each service. A token is WAITING, CALLED, SERVING, HELD, SKIPPED, COMPLETED or CANCELLED. Tokens still open at midnight are cancelled.
- **Appointments:** customers book a slot, and check in from 60 minutes before it. They then get a priority token. Without check-in, an appointment is MISSED 90 minutes after its start.
- **Staff screen:** call next, start, complete, hold, skip, recall, transfer to another service, add a walk-in customer and print the ticket.
- **Waiting time:** a machine-learning service corrects a simple formula. Without that service, the formula alone is used.
- **Live updates:** the customer's page, the counter screen and the display board change by themselves.
- **Notifications:** in the app and in the browser, for example when the turn is near, when the token is called, when the wait is 15 minutes longer than expected, and 30 minutes before an appointment. Email is possible, but switched off by default.
- **Admin screens:** dashboard with charts, busy hours and advice to open a counter, live queues, branches, departments, services, counters, staff, appointments, customers, feedback, and settings with the queue rules.
- **QR poster:** opens a branch directly. **Display board:** shows on a TV who is being served, without a login.
- **Ratings:** 1 to 5 stars for service, waiting and staff, with a comment, once for each visit.

## Rules

- **Who is next:** customers who checked in for an appointment, and then whoever came first. A held customer keeps their place. A skipped or transferred one goes to the end.
- **A customer can take a token** only while the branch is open, and by default has one active token for each organization. A queue takes at most 200 waiting people for each department, unless the admin changes that.
- **Staff can add walk-in customers** outside opening hours too.
- **Deactivating a staff member** ends their session at once. Their customer goes back to the same place in the queue.
- **Services and counters that were used** are switched off instead of deleted, so that the history stays right.

## Known gaps

- No password reset, no email confirmation, and no limit on wrong passwords.
- No SMS, no phone app and no holiday calendar.
- Anyone can register an organization.
- Changing a password doesn't end sessions that are open.
- Only one copy of the app can run at a time, because the queue is locked inside the app.
- The demo history is simulated, so the accuracy of the waiting time isn't proven with real data.

## How it's built

- **App:** Java 21 and Spring Boot 3.5, which also serves the web pages: plain HTML, JavaScript and Bootstrap 5, without a build step. Live updates use WebSocket.
- **Waiting-time service:** Python, Flask and scikit-learn.
- **Database:** PostgreSQL, or H2 for development.
- **Tests:** 32 Java tests, 191 API checks and 79 browser checks.
- **Starts with:** `./run-local.sh` or Docker Compose. The documentation describes no live installation.
