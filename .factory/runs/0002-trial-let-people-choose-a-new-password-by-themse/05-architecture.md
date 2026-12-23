# Design: choose a new password by yourself

## In short
smart-queue gets two new pages, four new calls, two new tables and one new column. All of it runs inside the app that exists today, with its own database and its own email sending. Expected cost is about US$3 a month, nearly all of it for the app's other notifications, which may also go out once email is on. The easiest thing to get wrong is logging out every device at once without losing the place of a staff member's customer. Whoever runs the app must first switch email on, set the app's public web address and, if a proxy stands in front of the app, name that proxy.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.3 | Used today |
| Pages | Plain HTML, JavaScript and Bootstrap 5, served by the app | Used today |
| Database | PostgreSQL, or H2 for development | Used today. The new tables must work on both |
| Email | The email sending that the app has, switched off by default | Used today. Whoever runs the app enters the mail server. Our standard is Amazon SES |
| Work in the background | Threads inside the app | Part of Java and Spring. Nothing to install |
| Tests | The app's Java tests, API checks and browser checks | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Login page | Logs people in and registers them | Also has "Forgot password?", and says why someone was logged out |
| Page to ask for a link | Doesn't exist | New, the same for every role. Shows that a reset isn't available while email is off, and says when to wait after too many requests |
| Limit for each sender (in the app) | Doesn't exist | New. Counts requests for links by network address, in the database, so that two copies of the app share the count |
| Normal password change, and other calls that change how someone logs in | Check the login, then save | Lock the account, read it again and check again before they save |
| Page to choose a new password | Doesn't exist | New. Opened from the email |
| Password reset (in the app) | Doesn't exist | New. Makes, checks and ends links, changes the password, and starts the emails |
| Login check (in the app) | Decides who is logged in | Also compares the login number of the device with the one on the account ([ADR 1](adr/1-end-logins-with-a-number-on-the-account.md), `adr/1-end-logins-with-a-number-on-the-account.md`) |
| Staff and queue rules (in the app) | Deactivating a staff member puts their customer back at the same place | The part that puts the customer back is also used by a reset. Deactivating also ends open links |
| Email sending (in the app) | Sends notifications, if switched on | Also sends the link and the two notices |
| Work at midnight (in the app) | Cancels open tokens | Also deletes old links and old counts of senders |
| Customer page, staff screen, admin screens | Work with a login | Go to the login page with a reason when the password was changed elsewhere |

## Main flow

Asking for a link:

```mermaid
sequenceDiagram
  Person->>App: Ask for a link for this address
  App->>Database: Count the sender's requests, answer 429 if too many
  App->>App: Check that the address is valid, note the time
  App-->>Person: "If this address has an account, we have sent a link"
  App->>Database: In the background, find the active account and count its links
  App->>Database: End older links, save the new one as a hash
  App->>Mail server: Send the link
```

Choosing the password:

```mermaid
sequenceDiagram
  Person->>App: Save the new password with the link
  App->>App: For staff, take the queue lock
  App->>Database: Lock the account, check the link again
  App->>Database: Save password, end link, raise login number, put customer back
  App-->>Person: "Your password is changed"
  App->>Mail server: In the background, tell the owner, and for staff the admin
```

## API
The paths follow the usual `/api/...` form. If the app's login call has another prefix, use that one.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/auth/password-reset` | Everyone | Says whether a reset by email is available: `{"available": true}` | Never | REQ-12 |
| `POST /api/auth/password-reset` with `email` | Everyone | Answers 202 with the same text every time. The rest happens in the background | First 429 when the sender asked too often, with the same text for every address. Then 400 when the address is empty or not valid, 503 when email is off | REQ-1, REQ-2, REQ-3, REQ-4, REQ-6, REQ-12, REQ-13 |
| `POST /api/auth/password-reset/check` with `token` | Whoever has the link | Answers 204 when the link works. Changes nothing | 410 when the link is expired, used, replaced, closed or unknown, always with the same text | REQ-3, REQ-5, REQ-6 |
| `POST /api/auth/password-reset/confirm` with `token`, `password`, `repeatPassword` | Whoever has the link | Changes the password and ends all logins of the account. Answers 204 and logs nobody in | First 410 as above. Then 400 with `PASSWORDS_DIFFER`, or with the broken rule. After a 400 the link still works | REQ-3, REQ-5, REQ-6, REQ-7, REQ-8, REQ-9, REQ-10, REQ-14 |
| Every existing call that needs a login (changed) | As today | As today | Also 401 with the reason `PASSWORD_CHANGED` when the login is older than the last reset. The action isn't carried out | REQ-8 |
| The existing normal password change, and any other call that changes how someone logs in (changed) | As today | As today, but locks the account and checks again before saving | As today. Also 401 with `PASSWORD_CHANGED` when a reset was saved while the call was under way. Nothing is saved | REQ-8 |

## Easy to get wrong
- **Logging out everywhere:** the login number is checked on every call that needs a login. The live connections (WebSocket) of the account are closed after the change, and can only be opened again with a valid login. The display board needs no login and stays open.
- **The staff member's customer:** the password, the login number and the customer's return to the queue are saved in one transaction, or none of them. Reuse only the part of the deactivation that puts the customer back. The staff member stays active and keeps their counter.
- **Staff member clicks at the same moment:** the queue is locked inside the app. Always take that lock first, then the database lock on the account, and commit before letting go. Deactivation must use the same order, or both can block each other. Counter actions check the login number again once they have the queue lock, so that "Call next" can't slip through.
- **Someone logs in with the old password during the change:** the login keeps the number that was read together with the password. If the reset comes in between, that login is already out of date.
- **An old password change overwrites the new password:** passing the login check isn't enough, because a reset can be saved right after it. The normal password change first locks the account, then reads it again from the database (not the copy from the login check), then checks the login number and the current password, and only then saves, all in one transaction. Every other call that changes how someone logs in does the same, with the current password where it asks for one. The builder looks for all of them. The normal change doesn't raise the login number. Other code that saves an account, such as a profile change, writes only its own columns. Test: hold a password change before the lock, save a reset, then let it go on. It gets 401, and the password from the reset still works.
- **Don't show who has an account:** the answer goes out before the app looks for the account, so the text and the time are the same. Nothing about the account may appear in the answer.
- **The link in the email:** it's built from a fixed setting with the app's public address, never from the address in the request, because an attacker can fake that. If email is on but the setting is missing, the app records this at start and treats the reset as not available. The secret in it is 32 random bytes from a secure source. Only its SHA-256 hash is saved. In the link it stands after a `#`, so it doesn't get into server logs. The page sends it in the body of the call. Never log it, not even in an error.
- **A bot that asks again and again:** before anything else, and so before the waiting line, the app counts the requests for a link from each sender's network address, in the table `password_reset_sender`, never in memory. It takes at most 30 in 10 minutes, counted from the sender's first request. After 10 minutes the count starts again, so around that moment up to 60 can pass close together. The next one gets 429, "Too many requests from your network. Wait 10 minutes and try again.", whatever the email address. Nothing enters the line. The app locks the sender's row, checks, adds 1 and commits, so two copies can't both take the 30th place. If two first requests add the row at once, one fails on the key and tries again in a new transaction. Refused requests change nothing. Each request for a link also removes counts older than 10 minutes. The sender is the address of the connection. A forwarding header counts only when the connection comes from our own proxy, named in a setting that is empty by default, and then only the entry that this proxy added. Don't trust all private addresses, as a framework may do by default.
- **Opening isn't using:** mail scanners open links. Only a successful save uses up the link. Two saves at once wait for the lock on the account, and only one works. The page blocks a second click while it saves.
- **Counting to 5:** count the saved links of the account from the last 60 minutes, under the lock on the account. A failed email counts. A refused 6th request saves nothing, ends no link and doesn't extend the wait.
- **Emails after the change:** they're sent only after the commit. An error is recorded and never undoes the password. If the app stops before they went out, it sends them at the next start. In rare cases that means a notice comes twice.
- **A slow mail server:** give up on an email after 10 seconds. Links and notices have separate threads and limited waiting lines, so many requests for links don't delay notices. If a line is full, record that as a failure. Escape names in the emails, because people choose them.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Ask for a link | 95% of calls in under 300 ms, also when the mail server doesn't answer | Load test with 20 people at once, with a mail server that hangs |
| Same time with and without an account | The middle values of 200 calls each differ by less than 10 ms | Measure both kinds of address in turn |
| Link email | Handed to the mail server in under 1 minute | Test mail server, 20 requests at once |
| Notices to owner and admin | Handed to the mail server in under 1 minute | Test mail server, while 100 requests for links are waiting |
| Save a new password | 95% of calls in under 1 second | Load test with 20 people at once |
| Log out | The first call after the change is refused, on every device | API check with two logins, and one for a staff member who is serving |
| Limit for each sender | The 31st request in 10 minutes gets 429, and another sender still gets the email | API check with two senders. Then send one sender's requests in turn to two copies on one database |

The load and time tests above set the limit for each sender higher, because they send from one machine.

## What I assumed
- One installation with about 10 organizations and 5,000 accounts, and about 300 requests for a link a month. The requirements give no numbers.
- The code map doesn't say how the app remembers a login. The login number works with sessions on the server and with signed tokens. The builder checks first which one it is.
- The existing email setting switches on all email of the app. The other notifications may then be sent by email too. Whoever runs the app should know this before switching it on.
- The "record for whoever runs the app" is the app's log, because nobody stands above the organizations and so no screen fits. Each entry has the time, the kind of email, the account's number and the reason. It has no link and no password.
- An address belongs to one account, and is compared in the same way as at login. People can't change the address of an account.
- The check for a valid address is the one from registration. It must refuse an empty address and "anna@".
- An organization has one admin. If it has more, each active one gets the notice. An admin who resets their own password gets only the owner's email.
- Only links for active accounts are saved and counted. Other addresses never get an email, so they don't need a counter, and no addresses of strangers are kept.
- If the app stops right after someone asked for a link, the email can be lost. The person can ask again.
- If a new link's email fails, the older link has already stopped working. The person asks again.
- A normal password change doesn't end an open link. The requirements don't ask for it.
- 30 requests in 10 minutes are enough for many people who share one address, as in a hospital. Both numbers are settings. An IPv6 sender is counted by the first half of its address, because one machine can change the rest.
- Whoever runs the app names their proxy, if they have one. If they don't, everyone behind it shares one limit.
- The prototype has no screen for "Too many requests". The page to ask for a link shows the text where it shows an address that isn't valid.
- The new pages say "At least 6 characters", as in the prototype. The rule itself comes from the code for registration.
- Two copies of the app come next year, as separate work. This design keeps its request counts ready for that, but it doesn't make the app ready. The queue is still locked inside one app, and live updates need a look too. That work must also close a reset account's live connections on both copies, and name the load balancer in the proxy setting.

## Not needed now
- A queue or an email service of our own: threads in the app are enough for about 600 emails a month.
- A cache for the 5 links an hour: the saved links are the counter.
- A screen for failed emails: the log is enough.
- A captcha, or a cache for the counts of senders: the database holds them, and the limit stops a single bot. A bot with very many network addresses could still fill the line.
- Making the whole app run as two copies: that is next year's work.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | "Forgot password?" on the login page, one page and one call for all roles, and an email with the link. The call refuses addresses that aren't valid, and senders who ask too often |
| REQ-2 | The call answers with the same text before the app looks for the account. No account, no email |
| REQ-3 | Links are made only for active accounts. Deactivating ends open links, and saving checks again that the account is active |
| REQ-4 | The app counts the account's links of the last 60 minutes under a lock, and stops at 5 without touching the last link |
| REQ-5 | Each link has the time of the request and an end. Opening and saving both check them, and saving ends the link |
| REQ-6 | Making a new link ends all older ones of the account in the same transaction |
| REQ-7 | The call to save compares both passwords and uses the rules from registration. A refusal leaves the link open |
| REQ-8 | Saving raises the login number of the account, so that every older login is refused, also in a password change that is already under way. Nobody is logged in automatically |
| REQ-9 | The same transaction puts the current customer back at the same place, with the code that deactivation uses today |
| REQ-10 | An email to the owner after the commit, sent in the background. Failures go to the log |
| REQ-12 | The page asks whether email is on, and shows the text if not. The call refuses too |
| REQ-13 | Sending happens after the answer. A failure goes to the log without the link, and the next request makes a new link |
| REQ-14 | After the commit, an email with the staff member's name to the admin of their own organization, only when the account is staff. Failures go to the log |
