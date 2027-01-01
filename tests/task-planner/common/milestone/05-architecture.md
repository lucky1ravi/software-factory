# Design: Choose a new password by yourself

## In short
The existing app gets two new web pages, four new calls and two new tables, so that customers, staff and admins can choose a new password with a link sent by email. Nothing new has to be installed, and it runs where the app runs today. We expect about US$4.10 a month, almost all of it for the app's existing notifications, which we assume start going out by email when email is switched on. What could go wrong most easily is ending the open logins: a staff member who presses "call next" at that same moment must not leave a customer stuck at the counter.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.3 | Used today |
| Web pages | Plain HTML, JavaScript and Bootstrap 5, served by the app | Used today |
| Database | PostgreSQL, or H2 for development | Used today. The design uses nothing that only PostgreSQL can do |
| Sending email | The email sending that the app has today | Used today, but switched off by default |
| Sending in the background | A job inside the app | No extra service is needed |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Login page | Logs people in | Also has a link "Forgot your password?" |
| Page to ask for a link | Doesn't exist | Takes an email address, or says that a reset by email isn't available |
| Page to choose a password | Doesn't exist | Takes the new password twice, or says to ask for a new link |
| Password reset, inside the app | Doesn't exist | Checks the limit and the links, and changes the password |
| Email job, inside the app | Doesn't exist | Sends the links and the notices every 5 seconds, records failures, and deletes old records |
| Login check, on every call | Lets in people with an open login | Also refuses logins from before a reset (adr/1-end-logins-with-a-number-on-the-account.md) |
| Staff screen | Calls and serves customers | Checks the login again before it changes the queue |
| Deactivating a staff member | Puts their customer back at the same place | Works the same. The reset uses the same step for the customer |
| Live updates | Change the pages by themselves | Connections of an account are also closed when its password is reset |
| Settings of the installation | Switch email on or off | Also hold the public web address of the app, for the link |

## Main flow
```mermaid
sequenceDiagram
  Person->>App: Ask for a link for an address
  App->>Database: Fewer than 5 in 60 minutes? Save the request
  App-->>Person: "If this address has an account, we have sent a link"
  Email job->>Database: Is there an active account? Save a hash of a new link
  Email job->>Mailbox: Email with the link, only for an active account
  Person->>App: Open the link and type the new password twice
  App->>Database: In one step: check the link, change the password, end all logins, put the customer back, save the notices
  App-->>Person: "Password changed", then the login page
  Email job->>Mailbox: Notice to the owner, and for staff to the organization's admins
```

## API
Anyone can use these calls without a login. The paths follow the app's usual form, so the builder adapts the first part if the app uses another one.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/password-reset/status` | Everyone | Says whether a reset by email is available | Never | REQ-12 |
| `POST /api/password-reset/request` with `email` | Everyone | Saves the request and always gives the same 202 answer: for an unknown address, a deactivated account and the 6th request too | 400 when the address is empty or invalid, 503 when email is off | REQ-1, REQ-2, REQ-3, REQ-4, REQ-12, REQ-13 |
| `POST /api/password-reset/check` with `token` | Whoever has the link | Says whether the link works. Changes nothing | 410 with one text for every link that doesn't work: "Ask for a new link" | REQ-3, REQ-5, REQ-6 |
| `POST /api/password-reset/complete` with `token`, `password`, `passwordRepeat` | Whoever has the link | Changes the password and ends all logins of the account. Doesn't log the person in | 410 when the link doesn't work, checked first. 400 when the passwords differ or break a rule, with the reason. The link then still works | REQ-3, REQ-5, REQ-6, REQ-7, REQ-8, REQ-9, REQ-10, REQ-11 |

Existing calls that need a login keep their form. After a reset they answer an old login as they answer someone who isn't logged in today, and the page goes to the login page.

## Easy to get wrong
- **When a link works:** all of this must be true. It was requested less than 60 minutes ago, it wasn't used, no newer link was made for the account, the account is active, and the account still has the address that the link was sent to. Both `check` and `complete` test it, with the clock of the app, in UTC.
- **Finding out who has an account:** the call to ask does the same work for every address and never looks for the account. Only the email job does. So neither the text nor the answering time gives anything away.
- **The secret in the link:** it's 32 bytes from a secure random generator. The database holds only its SHA-256 hash. It stands after a `#` in the link, so that it doesn't appear in the logs of a web server. The page sends it in the body of a call. The app never logs it.
- **Where the link points:** the address comes from the new setting, never from the request. Otherwise an attacker could send people a link to their own site. If email is on but the setting is missing, or isn't `https` (except on localhost), the app still starts, records an error, and treats the reset as unavailable.
- **Email programs that open links by themselves:** opening a link uses nothing up. Only saving a password does.
- **Counting to 5:** count and save inside one short lock in the app, kept until the database has saved. Two clicks at once then can't both be number 5. The address is trimmed and in lower case. Refused requests aren't saved, so they don't extend the waiting time.
- **Two saves with one link:** lock the account's row, then check the link again, then change the password. The second save gets 410. The page also switches its button off after the first click. The email job locks the same row when it makes a newer link.
- **Another change to the account at the same moment:** a save of the profile or a deactivation that started earlier must not write the old password or the old login number back. Such saves only write their own columns, or lock the row first.
- **A login at the same moment:** the login reads the password and the login number together. A login with the old password then gets the old number, and is refused at the next call.
- **Staff pressing "call next" at the same moment:** the reset takes the app's queue lock first and then the database lock, in the same order as deactivation, and keeps both until it's saved. Staff actions check the login again once they have the queue lock. Otherwise a logged-out staff member could still get a customer.
- **Everything or nothing:** the password, the used link, the ended logins, the customer's place and the notices are saved in one transaction. Live updates go out after it.
- **Live updates after a reset:** close the open connections of this account only. The display board and walk-in customers have no login and notice nothing.
- **A job that stops halfway:** an email is marked SENDING before it goes out. After a restart, WAITING emails are still sent. SENDING ones become FAILED, because sending again could deliver two. A link that's already 60 minutes old isn't sent.
- **A slow email server:** the email job has its own thread, so that it doesn't hold up the app's other timed work. It sends notices before links, sends everything that waits in one run, and gives up on a server that doesn't answer for 5 seconds.
- **Recording a failure:** save the time, the kind of email and a reason in the database, and write the same to the app's log. The reason is the type of error and the server's code, not the full text, which could hold an address or the link.
- **Names in emails:** emails are plain text, and the staff member's name stands only in the text, never in the subject line.
- **The new version:** only one copy of the app can run, so the old one stops before the new one starts. Do this outside opening hours.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Ask for a link | 95% of calls in under 500 ms | Load test with 20 people at once |
| Same speed with and without an account | Middle values differ by less than 20 ms | 200 calls for each kind of address |
| Send the link | 95% handed to the email server within 30 seconds | Test with a local email server |
| Save the new password | 95% of calls in under 1 second | Load test with 20 people at once |
| Send the notices | All handed to the email server within 1 minute | Test with a local email server, while 20 links wait |
| Login check on every call | At most 5 ms extra | Compare the same calls before and after |

## What I assumed
- One small installation with about 5,000 accounts and 20,000 visits a month. The requirements have no numbers.
- Customers, staff and admins are in one account table and use one login page, and an address belongs to one account. The code map doesn't name the table, so the builder uses its real name. If there are several tables, a link also stores which kind of account it is for.
- The code map doesn't say how a login is kept. The login number works with a server session and with a signed token.
- **One switch turns on all emails.** When email is switched on for the reset, existing notifications such as "your turn is near" may go out by email too. Whoever runs the app should check this first.
- Emails go through Amazon SES, our standard. Whoever runs the app enters it in the existing email settings.
- A newer link replaces the older one even if its email fails. The person then asks again, within the 5 per hour.
- Someone who knows an address can use up its 5 requests, and each one replaces the owner's link. The approved limit allows this.
- After a reset, a staff member's account and counter stay switched on. They log in and go on.

## Not needed now
- A message queue: a table and a job in the app send these few emails.
- Sending failed emails again by itself: the person can ask again, and a failed notice is recorded.
- A screen for failed emails: whoever runs the app finds them in the log and in the table `password_email`.
- A limit for each device or network: no requirement asks for it. If someone floods the page with many addresses, a limit in front of the app is the first step.
- A cache for the login number: it's one small read by key.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The page and the call `request`, the same for all kinds of accounts. The email job sends the link |
| REQ-2 | The call gives one answer and never looks for the account. The job sends nothing if there is none |
| REQ-3 | The job sends nothing for a deactivated account, and `check` and `complete` refuse its links. Nothing here activates an account |
| REQ-4 | `request` counts the saved requests for the address in the last 60 minutes, inside a lock. The 6th isn't saved, so the last link stays the newest |
| REQ-5 | `check` and `complete` test the time of the request and whether the link was used |
| REQ-6 | Only the newest link of an account works |
| REQ-7 | `complete` compares both passwords and uses the same rule check as registration. A refusal changes nothing |
| REQ-8 | `complete` raises the login number of the account, so every older login is refused, and closes its live connections |
| REQ-9 | `complete` uses the step from deactivation that puts the current customer back at the same place, without deactivating anyone |
| REQ-10 | A notice for the owner is saved together with the new password, and the job sends it once. A failure is recorded and undoes nothing |
| REQ-11 | For staff, one notice is saved for each active admin of their own organization |
| REQ-12 | `status` tells the page whether email is on, and `request` refuses while it's off |
| REQ-13 | The job records the time and reason in `password_email` and in the log, without the link. The person already has the usual message and can ask again |

## Second step at sign-in (milestone M3)

Milestone M3 adds a second step at sign-in for staff. It is designed here so that all milestones fit, and it is not built before M3.

- A table `second_steps` with one row for each staff account: the secret of the authenticator app and ten recovery codes, stored hashed.
- A page `/account/second-step` where a staff member turns the second step on, and `POST /api/auth/second-step` that checks the six digits after the password.
- After a password reset, the second step is asked for again at the next sign-in.

## This milestone

This run builds milestone M2, "Way back for a forgotten password": REQ-1 to REQ-13. It builds the parts, the flow and the API that are described above under "Parts", "Main flow" and "API". It builds nothing of "Second step at sign-in (milestone M3)".

## Changes

Nothing changed. This milestone only adds.
