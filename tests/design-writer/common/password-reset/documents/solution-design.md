# Solution design

## In short
Customers, staff and organization admins of smart-queue who forgot their password choose a new one by themselves, with a link that comes by email. Today they are locked out and nobody can help them. The existing app gets two pages, four calls and two tables. The reset needs no program or server of its own. Running it safely does need things around the app, such as an account for sending emails, a second AWS account for copies, alarms and logs; "What delivery depends on" has their cost, and names those for which we have no price.

Two things need attention before the start. The switch that turns on these emails may also turn on all the other emails of the app (D1). And nobody has described a live installation of smart-queue yet, so its size, its backup and its alarms are our proposal (D3).

| Question | Answer | Chapter |
| --- | --- | --- |
| What is delivered? | A page to ask for a link, a page to choose the new password, the emails for both, and a safe end of all old logins. It works the same for customers, staff and admins. | Scope |
| What isn't delivered? | Help for people who can't open their mailbox, a limit on wrong passwords at login, reset by SMS, and confirming email addresses. | Scope |
| How many people does it carry? | It is planned for 5,000 accounts at the start and 15,000 after three years (A1, A2). That is about 20 resets a day at the start, and 60 later. | How much it is used |
| How fast is it? | The page answers in under half a second, the link leaves within 30 seconds, and the new password is saved in under 1 second, each in 95 of 100 cases. | Speed, load and availability |
| What happens when something fails? | If an email fails, the failure is recorded and the person asks again. If saving fails, nothing at all is changed, and the old password still works. | Key journeys |
| How long can it be down? | We plan for at most 4 hours after a lost database, 8 after a lost server and 24 after a lost region. Apart from such disasters, the target is at most 75 minutes a month in opening hours (A14). The app runs as one copy, so an outage stops the whole app. | Where it runs, and how it comes back |
| How much can be lost? | After a lost database, at most the work since 02:00 of the last night, so up to 24 hours (A14, B9). A broken release loses nothing. | Where it runs, and how it comes back |
| How is data protected? | Passwords and links are never stored in a readable form. Typed addresses and the record of emails are deleted after 7 days, and are gone from the nightly copies after 30 more. What is set aside as proof, after a leak or for an authority, stays for at most 12 months. The record of work on the server, which can hold a typed address, and the log of calls with their network addresses stay for 180 days. | Data protection in short |
| How are customers kept apart? | The organizations share one installation. A link opens one account only, and the notice about a staff member goes only to the admins of that person's own organization. | Security in short |
| What does it cost? | About US$4.10 a month for emails, nearly all of it for other emails of the app. The alarms, logs, copies and secrets that we add cost about US$4.42 more. The server itself isn't part of this. | What delivery depends on |
| What must people decide now? | First comes D7, the yes to the login number on each account: M1 can't start without it. The weightiest is D1, by the end of M2: whether all other emails of the app may start on the same day. | Decisions needed |

## Scope
This release lets people replace a forgotten password without help, and makes sure that whoever had the old password is out at once. Everything else about accounts stays as it is today.

| Capability | What people can do | Requirements |
| --- | --- | --- |
| Ask for a link | From the login page, a person enters their email address and gets a link. Customers, staff and admins take the same steps, and nobody approves them. | REQ-1 |
| Keep accounts secret | A person who types an unknown address or that of a deactivated account reads the same sentence as everybody, and no email is sent. | REQ-2, REQ-3 |
| Limit the emails | One address can get at most 5 links within 60 minutes. The 6th request shows the usual sentence, sends nothing, and leaves the last link working. | REQ-4 |
| Links that end | A link works for 60 minutes and for one change. A newer link makes the older ones invalid. The page then says to ask for a new one. | REQ-5, REQ-6 |
| Choose the new password | The person types it twice, under the same rules as at registration. If it is refused, the page says why, and the link still works. | REQ-7 |
| Be safe afterwards | All devices that were logged in to the account are out at once, also the one on which the password was changed. | REQ-8 |
| Protect the queue | If a staff member was serving somebody, that customer waits again at the same place. | REQ-9 |
| Hear about it | The owner gets an email about the change. For a staff member, each active admin of their organization gets one too. | REQ-10, REQ-11 |
| Know when it isn't available | While email is switched off, the page says so, and nobody can ask for a link. | REQ-12 |
| Find failures | Whoever runs the app sees the time and reason of each failed email, without the link. | REQ-13 |

These stay exactly as they are: the normal password change of a person who is logged in, the login with an existing password, the rules for passwords, the tokens and appointments of customers, walk-in customers, and the display board.

| Not in this release | Why | When it could come |
| --- | --- | --- |
| Help for people who can't open their mailbox or registered a wrong address | Left out in the requirements. Somebody would have to check who the person is, and nobody has this task today (D6) | Once D6 is decided, in a request of its own |
| Confirming email addresses | Left out in the requirements. Until then, a typing mistake can send a link to a stranger (R5) | We suggest it as the next request after this one |
| A limit on wrong passwords at login | Left out in the requirements. It stays a gap of the login as it is today (R15) | We suggest it as a request of its own, before large hospitals join |
| Reset by SMS | Left out in the requirements. Each message costs money, and the app sends no SMS today | When many customers turn out to have no email |
| Log out all devices after a normal password change too | The requirements list it under "Later" | At any time: the means for it are built now, and only one step has to be added |
| A limit for each device or network on the page to ask for a link | The design leaves it out, because no requirement asks for it. Our list of what every product has does ask for it (D2) | Before the start, if D2 is decided that way |
| A page that shows failed emails, with "Try again" | The design leaves it out: failures stand in the log and in the table `password_email`, and a person can simply ask again | When there are more than about 10 failures a month |
| A lasting history of who reset a password | The data model deletes these rows after 7 days (D5) | In a request of its own, together with other events worth keeping |

## Milestones and acceptance
It is delivered in four steps, and the risky part comes first: ending logins touches every call of the app, so it is built and proved before any page exists. No date was named in the request, so the steps have an order and no days.

The drawing shows what the client can do after each step.

```mermaid
flowchart LR
  accTitle: The risky part comes first and real people come last
  m1[M1 Logins can be ended<br/>nobody notices a change]:::service --> m2[M2 Reset works<br/>on the test installation]:::service
  m2 --> m3[M3 Trial<br/>ten people try every journey]:::waiting
  m3 --> m4[M4 Live<br/>everybody can reset a password]:::good
```

| Milestone | What it delivers | Accepted when |
| --- | --- | --- |
| M1 Logins can be ended | The login number on each account, and its check on every call that needs a login. | ☐ People who were logged in before the release still are. ☐ After the number is raised by hand, each call refuses the old login (B14). ☐ The 32 Java tests, 191 API checks and 79 browser checks of today still pass. ☐ The check adds at most 5 ms to a call. |
| M2 Reset works on the test installation | Both pages, the four calls, the emails and the deletion after 7 days. | ☐ Each example in the requirements, from REQ-1.a to REQ-13.b, has a test that passes. ☐ The load tests of this document pass. ☐ A staff member who presses "call next" during a reset never leaves a customer stuck, in 1,000 tries. |
| M3 Trial | Ten people try it on the test installation: six customers, three staff members and one admin, all with made-up accounts. | ☐ At least nine of ten finish without help. ☐ Each of them knows afterwards why they had to log in again. ☐ The emails arrive in the inbox, not in spam, at three mailbox providers. ☐ A lost database was brought back once on the test installation, from a real nightly copy (B11), and the time was taken. |
| M4 Live | Release in production, outside opening hours, with email switched on. | ☐ All decisions are made except D5, which can wait. ☐ The ten alarms were each set off once on purpose. ☐ One real reset by whoever runs the app works. ☐ No alarm in the first 24 hours is left without an answer. |

M1 can go live on its own, because it changes nothing that people see. We recommend that: if an error in the login check shows up, it is then clear where it comes from. For that, the production server and the nightly copy have to be ready before M1 goes live, because a copy is made before each release (B9).

## What delivery depends on
The sender for emails is the longest wait, because Amazon has to release it. Everything else can be prepared by the client within the project.

| Needed | Who provides it | Needed by | What waits for it | If it is late |
| --- | --- | --- | --- | --- |
| Access to the code of smart-queue, commit `a9cc0c2` or newer | Client's management | Start of M1 | Everything | Nothing can be built. The documents rest on a map of the code, not on the code itself (R9) |
| An account with Amazon SES that may write to every address, with the sender domain confirmed (B13) | Whoever runs the app | Start of M3 | The trial in real mailboxes and the start | M1 and M2 go on with a mail catcher. Until Amazon has released the account, it sends at most 200 emails a day and only to confirmed addresses, so M4 waits |
| The decision on the other emails of the app (D1) | Client's management, with the organization admins | End of M2 | Switching email on | The start waits. Email isn't switched on with this question open |
| The server for production, its web address with HTTPS, and a second AWS account for the copies, with the record of who reads them (B9, B17, B25) | Whoever runs the app | Before M1 goes live on its own. At the latest before the practised recovery in M3 | The release of M1 in production, the practised recovery with a real nightly copy and so the end of M3, and M4 | M1 is still accepted on the test installation, but goes live only together with M4. M3 can't be accepted without a real copy to bring back. The reset can't start, because it is unavailable without `https` |
| The texts of the pages and the three emails, read by somebody of the client | Client's management | End of M2 | M3 | We go into the trial with our own texts and change them afterwards. That needs a release |
| Ten people for the trial | Client's management | Start of M3 | M3 | The trial begins with the people who are there. M3 is accepted only when all ten have tried it, because its condition is nine of ten, so M4 waits for the last of them |
| A person who knows the law and looks at times, duties and roles (D4) | Client's management | Before M4 | The notice on data protection | The suggested times are built, because shorter or longer ones are one number each |

The monthly costs are small, and they depend more on D1 than on the reset:

```text
Emails for links and notices       1,000 x US$0.10 / 1,000  = 0.10
Other emails of the app, if on    40,000 x US$0.10 / 1,000  = 4.00
Ten alarms (B8)                       10 x US$0.10          = 1.00
Three secrets (B21)                    3 x US$0.40          = 1.20
Logs, about 3.2 GB (B18)             3.2 x US$0.67          = 2.14
Nightly copies, about 3 GB (B9)        3 x US$0.025         = 0.08  (estimate)
Together a month                                              8.52
```

The logs are 18 calls a second x 36,000 seconds x 25 days x 200 bytes, so 3.2 GB. The prices come from our price list, which was taken from Amazon's public one for Mumbai on 23 December 2026. One line is an estimate: the nightly copies lie in Hyderabad, whose prices aren't in the list, so we use the US$0.025 of Mumbai for them. Even at twice that price they would cost only 8 cents more a month.

Some things have no price in the list, so they aren't in the sum: the check from outside (B8), the keys for encryption (B9, B24), the personal access to the server (B22), the record of who reads the copies (B25), the automatic checks at GitHub (B12), the traffic of the copies to Hyderabad, and the servers for production and for the test installation. At the high end of the cost estimate, emails alone cost US$41.00. No cost limit has been set.

## People and what they use
Three kinds of user forget passwords, and a fourth keeps the emails going. Customers, staff and admins use the same login page, in the browser of a phone or a computer. Whoever runs the app has no screen in it, and works on the server instead.

The drawing shows that all four use the same app, and that its emails go out through Amazon SES.

```mermaid
flowchart TB
  accTitle: Everybody uses one app and Amazon SES delivers its emails
  customer([Customer<br/>on a phone]):::people --> app
  staff([Staff<br/>at the counter]):::people --> app
  admin([Organization admin<br/>at a desk]):::people --> app
  runner([Whoever runs the app]):::people --> app
  app[smart-queue<br/>login, queue and reset]:::service -->|emails| ses[Amazon SES<br/>delivers emails]:::outside
```

| Kind of user | Jobs | Screens | How they get in | What they may not do |
| --- | --- | --- | --- | --- |
| Customer | Gets back into the account before or during a visit, often on a phone in a waiting room. | Login page, page to ask for a link, page to choose a password | They registered by themselves. With a reset, they get in with the link and then the new password. | Learn whether somebody else has an account. Change a password without the link. |
| Staff | Gets back to the counter quickly, often with people waiting. | The same three pages, then the staff screen | The organization admin made the account. It ends when that admin deactivates it, and then no link works either. | Reset the password of a colleague. Keep a customer who was given back to the queue by the reset. |
| Organization admin | Gets back into their own account, and learns when a staff member's password was changed with a link. | The same three pages, then the admin screens. The notice comes by email. | They registered the organization, or were added to it. | Approve or stop a reset. Get notices about another organization. Read or set the password of staff through this feature. |
| Whoever runs the app | Switches email on, sets the public web address, looks at failed emails, and answers alarms. | No screen in the app. They work with the settings, the log and the table `password_email`. | A personal login to the server with a second step, for 4 hours at a time (B22). | See a password or a working link: neither is stored in readable form. |

People with a printed ticket and the display board have no account, so nothing changes for them.

An account is lost in two ways. An admin deactivates a staff member, which ends the session at once. Or the account is deleted, and then the rows about its resets go with it.

## How much it is used
Resets are rare: about 20 a day at the start, while the app itself answers up to 26 calls a second. So the sizes are set by the existing app, and by the one thing that touches every call: the check of the login number.

| Figure | At launch | After one year | After three years | Basis |
| --- | --- | --- | --- | --- |
| Accounts | 5,000 | 7,500 | 15,000 | A1, and growth as in A2 |
| Of these customers, staff, admins | 4,900, 90 and 10 | 7,350, 135 and 15 | 14,700, 270 and 30 | A3 |
| Visits a month | 20,000 | 30,000 | 60,000 | A1, A2 |
| People active on an open day | 900 | 1,350 | 2,700 | Visits / 25 open days (A4), plus all staff and admins: 800 + 100 |
| Logins a day | 900 | 1,350 | 2,700 | One for each active person (A4) |
| Sessions at once, busiest hour | 260 | 390 | 780 | 160 customers in the building plus 100 staff and admins |
| Calls a second, average in opening hours | 18 | 27 | 54 | 80 customers plus 100 staff and admins, one call every 10 seconds (A4) |
| Calls a second, busiest moment | 26 | 39 | 78 | 260 sessions / 10 seconds |
| Requests for a link a day | 20 | 30 | 60 | 500 a month in the cost estimate / 25 days (A5) |
| Completed resets a month | 480 | 720 | 1,440 | A5 |
| Notices a month | 500 | 750 | 1,500 | 480 to owners, plus 10 staff resets x 2 admins (A3, A5) |
| New rows a day, both new tables | 60 | 90 | 180 | 20 requests, 20 link emails and 20 notices |
| All emails a month, if D1 is a yes | 41,000 | 61,500 | 123,000 | Cost estimate: 500 + 500 + 40,000 |
| Files | 0 | 0 | 0 | The reset takes and makes no files |

The busiest moment in one line: 800 visits a day / 10 hours x 2 for the busiest hour x 1 hour stay = 160 customers, plus 100 staff and admins = 260 sessions, / 10 seconds = **26 calls a second**.

For the reset alone it is far less. If half of a day's requests fall into one hour, that is 10 an hour. The tests use 20 people at the same moment, so a margin is built in. What could break these figures is not growth but misuse: one program can send more requests in a minute than all customers in a month (R3).

## How it is built
The reset is a new part inside the app that runs today, not a program of its own. It uses the same database, and it hands its emails to a small job that works in the background, so that nobody waits for a mail server.

```mermaid
flowchart TB
  accTitle: The reset is a new part inside the app that people know
  subgraph app [smart-queue, one program]
    pages[Login and two new pages<br/>in the browser]:::service --> reset[Password reset<br/>limit, links, new password]:::service
    reset --> check[Login check<br/>refuses old logins]:::service
    reset --> queue[Queue and counters<br/>as today]:::service
    job[Email job<br/>looks every 5 seconds]:::service
  end
  reset --> db[(Database<br/>accounts, links, emails)]
  db --> job
  job -->|emails| ses[Amazon SES]:::outside
```

| Part | What it does | What it keeps | What people notice when it fails |
| --- | --- | --- | --- |
| Login page and the two new pages | Takes the address, then the new password twice. | Nothing. The secret of the link is gone when the page is closed. | The page doesn't load. Whoever is logged in goes on working, if the app itself runs. |
| Password reset | Counts requests, checks links, changes the password, ends the old logins. | The requests and links of the last 7 days. | "Please try again in a moment." The old password still works. |
| Email job | Sends links and notices, records failures, deletes old rows. | The state of each email for 7 days. | The link doesn't come. The page can't say so, because that would show who has an account. |
| Login check | Compares the number of a login with the number of its account, on every call. | One number for each account. | If it can't read the number, nobody gets in. It never lets somebody in because it failed. |
| Queue and counters | Work as today. They also give a customer back when a staff member is logged out by a reset. | The tokens of the day. | Counters can't call the next customer. |
| Database | Keeps everything above. | All data of the app. | The whole app stands still, not only the reset. |
| Amazon SES | Delivers the emails. | Each email while it is on its way. | No links arrive. Login with an existing password works as always. |

The app can run only once at a time, because the order of the queue is guarded inside it. That was so before. It means that every release is a short pause, and that a second copy can't take over after a failure.

## Key journeys
Four journeys matter most: the normal reset, a reset by a staff member with a customer at the counter, a link that no longer works, and an email that doesn't come.

The first drawing shows the normal reset from the person's side.

```mermaid
flowchart LR
  accTitle: Six steps lead from a forgotten password to a fresh login
  a([Types the address<br/>on the page]):::people --> b[Gets the link<br/>within 30 seconds]:::message
  b --> c([Opens the link<br/>within 60 minutes]):::people
  c --> d([Types the password<br/>twice]):::people
  d --> e[All devices are out<br/>the owner gets an email]:::service
  e --> f([Logs in again<br/>with the new password]):::good
```

### A customer chooses a new password
1. Anna can't log in and presses "Forgot your password?" on the login page.
2. She enters her address. The page says: "If this address has an account, we have sent a link."
3. The email job finds her active account and sends one link.
4. She opens the link and types the new password twice. The page checks that the link still works before she starts.
5. She saves. In one step, the app changes the password, marks the link as used, ends all logins of the account, and notes the email to her.
6. The page says "Password changed" and leads to the login page. She logs in with the new password. Her token and her appointments are as before.
7. Within a minute she gets an email about the change, which says what to do if it wasn't her (B19).

**If it goes wrong:** the two passwords differ, or one breaks a rule: the page names the reason, and the link still works. The connection breaks while saving: the page looks by itself whether the link still works. If it does, nothing was changed, and she saves again. If it doesn't, the first try most likely got through, and the page says: "Your password may have been changed. Try to log in with the new one." She presses twice: the button is off after the first press, and a second save would be refused anyway.

### A staff member resets while serving a customer
1. Ravi serves token A-57 at his counter and resets his password on his phone.
2. In the same step that changes the password, A-57 goes back to waiting at the same place in the queue.
3. The counter screen closes its live connection. Ravi's next press there isn't carried out, and he sees the login page.
4. Ravi and each active admin of his organization get an email. The one to the admins names Ravi.
5. He logs in with the new password. His counter is still switched on (A15), and A-57 is at the front of the queue again, or another counter has already called them.

**If it goes wrong:** he presses "call next" in the same instant. Either the press comes first, and the new customer is given back by the reset. Or the reset comes first, and the press is refused. In no case does a customer hang at a counter without a person.

### A link that no longer works
1. A person opens a link that is older than 60 minutes, was used, was replaced by a newer one, belongs to an account that was deactivated, or was sent to an address that the account no longer has.
2. The page says the same in all five cases: "Ask for a new link." It doesn't say which case it is, because a stranger with an old link shouldn't learn whether the account is active.
3. The password stays as it is. One press leads to the page to ask again.

**If it goes wrong:** the time can run out while the person is typing. Saving is checked again, so a page opened after 50 minutes can't save after 61. A person who asks again and again gets five links an hour, and after that the last one still works.

### An email that doesn't come
1. The person waits. The page has asked them only to look for the email, and can't know more.
2. In the background, the job has recorded the time and the reason, such as "server didn't answer".
3. The person asks again and gets a new link, once sending works. The failed try counts towards the five in an hour.
4. Five failures in 10 minutes set off an alarm, and whoever runs the app looks at the email settings.

**If it goes wrong for longer:** nobody can reset a password, but everybody who knows theirs can log in. Whoever runs the app can switch email off; the page then says openly that a reset by email isn't available. The switch needs a restart, and the whole app is away for about 2 minutes. So after a mere outage of Amazon SES it waits until closing time.

## Connections to other systems
The reset hands its data to one system of another company: Amazon SES, which delivers the emails. It is our standard for email (A9).

Amazon also runs what is around the app, such as the logs (B18), the copies (B9) and the place for passwords, AWS Secrets Manager (B21). The architecture describes these services. One of them matters for the reset too: the app fetches its passwords from AWS Secrets Manager when it starts. If that service is down, a running app goes on, but one that is restarted has to wait for it.

| System | What for | What crosses | Protection | When it is down | Changing the provider |
| --- | --- | --- | --- | --- | --- |
| Amazon SES, region Mumbai | Delivers the link, the notice to the owner and the notice to the admins. | Out: the address, the text, the link, and for admins the name of the staff member. Back: "accepted", or a code of an error. | TLS is required. The app proves itself with a name and a password from AWS Secrets Manager (B13, B21). | The failure is recorded. People see the usual sentence and ask again later. | Other values in the email settings and a restart. The new provider has to confirm our sender domain first. |

### Amazon SES
- **Direction:** the app always opens the connection. Amazon SES never calls the app.
- **What "sent" means here:** the app marks an email as SENT when Amazon SES has accepted it. An email that bounces later still says SENT. Bounces can be seen in the account at Amazon, and there is an alarm when more than 5% come back (B8).
- **Finding differences:** once a week, whoever runs the app compares the number of SENT rows of the last 7 days with the number that Amazon shows. Other emails of the app count there as well, if D1 is a yes, so the number at Amazon may be higher, but not lower.
- **Trust:** Amazon can read the link while it delivers the email, and so can the mailbox provider of the person, such as Google or Microsoft. A link lives for 60 minutes at most, and the notice to the owner would show a misuse.

The waiting-time service and the browser notifications of the app aren't touched.

## What can be changed without a release
Two groups of things can be changed without a release. The settings of the installation need a restart: the switch for email, the provider, the sender and the web address. What is set at Amazon counts at once: the alarms, and how long logs and nightly copies stay. The limits of the reset are fixed in the program, so that a typing mistake in a setting can't remove a protection. Two of them were approved as requirements: 60 minutes for a link (REQ-5) and 5 links an hour (REQ-4). The 7 days until rows are deleted come from the data model, and D4 has to confirm them.

| Setting | Who changes it | Starts as | What it affects |
| --- | --- | --- | --- |
| Email on or off | Whoever runs the app, in the settings of the installation, with a restart. In production it is switched on for the first time only after the client's management has decided D1 | Off | While it is off, the page says that a reset by email isn't available. Switching it on may also start the other emails of the app (A8, D1) |
| Public web address of the app | Whoever runs the app, with a restart | Empty. The reset stays unavailable until it is set and starts with `https` | Where the link in the email leads |
| Mail server, its name and password, sender and answer address | Whoever runs the app, with a restart | Empty | Who delivers the emails, and what people see as the sender |
| Values of the ten alarms, and who gets them | Whoever runs the app, in Amazon CloudWatch, at once | As in the architecture | When somebody is called |
| How long logs and nightly copies stay | Client's management, with the main login of the AWS accounts, at once | 180 and 30 days | How far back one can look, and how long traces of a person remain |

These need a release: 60 minutes for a link, 5 links an hour, 7 days until rows are deleted, the texts of pages and emails, and the rules for passwords.

## Data protection in short
The reset adds very little about people: the address that somebody typed, who changed a password and when, and which emails went out. The app deletes these after 7 days, and nightly copies of the database can hold them for another 30 days. So 37 days are normally the end. Two other places hold such rows for a while, and never beyond these 37 days: an image of the disk from before an update of the server, for 7 days (B10), and the file with the rows of a person who asked for a copy of their data, for 30 days (B9).

There is one exception for these rows: if data has leaked, or an authority asks, the rows that matter are set aside as proof in a separate folder. They stay there until the case is closed, at most 12 months (B9, D4). Two records beside the database stay for 180 days. The web server notes the network address of each call (B18). And what somebody types while working on the server is recorded (B22), which can include an address that they searched for.

Where the table names whoever runs the app, a developer can see the same for 4 hours to find a fault, after a yes from the client's management (B22).

| Personal data | Why it is needed | Who sees it | How long it is kept |
| --- | --- | --- | --- |
| The email address that was typed, and when, even without an account | To count to five, and to send the link | Whoever runs the app, in the database and the nightly copies | 7 days, then up to 30 more in the nightly copies. As proof at most 12 months. In the record of work on the server 180 days, if somebody typed it there |
| Who changed a password with a link, and when | To make a link work only once, and to send the notices | Whoever runs the app. The owner and, for staff, the admins get it by email | 7 days, then up to 30 more in the nightly copies. As proof at most 12 months. The login number stays as long as the account. It goes up with each reset, but sometimes also by hand, so it doesn't prove one |
| Which emails went to whom, and which failed | To send each one once, and to find failures | Whoever runs the app | 7 days, then up to 30 more in the nightly copies. As proof at most 12 months |
| That an account was erased: the date and its number | To erase it again if a nightly copy has to be loaded | Whoever runs the app | 30 days, in the second AWS account (B9) |
| The network address of each call, in the access log of the web server | To find who floods the page, to clear up an attack, and to see how long calls take | Whoever runs the app | 180 days (B18) |
| What somebody types while working on the server, which can hold an address or an account number | To trace each look at real data | The client's management and whoever runs the app | 180 days (B22) |
| The name of a staff member in the notice to the admins | So that the admin knows whom to ask | The admins of the same organization | It isn't stored by the reset. It stays in the mailbox of the admin as long as they keep it |
| The new password | To log in | Nobody sees the password. Only a hash of it is stored, as today, and whoever runs the app can reach that hash in the database and in the nightly copies | The hash: as long as the account exists, then up to 30 days more in the nightly copies |

Somebody who wants a copy, a correction or erasure asks the organization that they visit, or the client. The client's management is responsible for the answer, and whoever runs the app does the work in the database. Our suggestion is an answer within 30 days (D4). The document "Data protection and security" has the steps.

## Security in short
The misuse that would hurt most is that a stranger takes over the account of a staff member or an admin in a hospital, and sees who waits for which department. Each row below is tested before the release.

| What could happen | What stops it | How it is proved |
| --- | --- | --- |
| Somebody tries out addresses to learn who visits a hospital. | The sentence and the time to answer are the same, because the call never looks for the account. | 200 calls for a known and 200 for an unknown address: the middle values differ by less than 20 ms. |
| Somebody guesses a link. | The secret is 32 random bytes. There are more possible values than anybody could ever try. | A look at the code that makes it, and a test that a wrong one is refused. |
| A thief with an old login goes on working after the password was changed. | Every call compares the login number, and the live connections are closed. | Every call of the app is tried with an old login (B14). |
| A former staff member uses a link from before they were deactivated. | The link is checked against the account at the moment of saving, and a deactivated account is refused. | The test of REQ-3.b. |
| Somebody makes the app send links that lead to their own site. | The web address comes from a setting, never from the call. | A call with a forged address in its header: the link still shows ours. |
| Somebody steals a copy of the database. | The copies are encrypted (B9). Inside, passwords and links are only hashes. No link can be got back from its hash. A weak password could still be guessed by trying many, so after a theft people have to choose new ones. | A search through a copy for a link and a password that we know. |
| Somebody floods a stranger's mailbox with our links. | At most 5 emails with a link go to one address in 60 minutes. Notices don't count towards the 5, but they go out only after a password was really changed. | Six requests: five emails with a link arrive. |
| Somebody floods the page with thousands of different addresses. | Nothing stops it by itself in this release. More than 100 requests in 5 minutes set off an alarm (B8), and a person blocks the sender (D2). | The alarm is set off on purpose on the test installation. |

## Speed, load and availability
All targets are far above the real use: 20 people at the same moment in the tests, against about 10 an hour expected. One target is tight, which is saving the password.

| What | Target | How it is reached | How it is measured |
| --- | --- | --- | --- |
| Ask for a link | 95% of calls in under 500 ms | The call only counts and saves. The email goes out later. | Load test with 20 people at once |
| Same speed with and without an account | Middle values less than 20 ms apart | The call does the same work and never looks for the account. | 200 calls for each kind of address |
| Hand over the link | 95% within 30 seconds | The job looks every 5 seconds and needs about 0.2 seconds an email (A9), so 20 links take about 9 seconds. | Time between the request and `finished_at`, with a local mail server |
| Save the new password | 95% of calls in under 1 second | The slow part, about 100 ms of computing (A11), is done before any lock is taken (B3). | Load test with 20 people at once |
| Hand over the notices | 100% within 1 minute | Notices go before links, and the job looks for them after each email (B1). | Local mail server, while 20 links wait |
| Login check on every call | At most 5 ms more | One small read by key. | The same calls before and after the change |
| Availability in opening hours | 99.5%, which is 75 minutes a month (A14) | Releases outside opening hours, an alarm after 2 minutes, or after 5 if only the database is gone, practised recovery. | Check from outside every minute, and the minutes in which the email job can't read the database (B7, B8) |

250 opening hours a month x 0.5% = 1.25 hours, so 75 minutes.

The tight one: if 20 people save in the same instant, the computer has 20 x 100 ms = 2 seconds of work. Two processor cores need 1 second for it, and the saving itself comes on top. By this estimate the last of the 20 waits about 1.05 seconds. In real use, two people almost never save in the same second. The load test decides, and the remedy is a server with four cores (R11).

| Test | Load | Passed when |
| --- | --- | --- |
| Ask for a link | 20 people at once, for 5 minutes, each with other addresses | 95% of answers in under 500 ms, and 0 lost requests |
| Save a new password | 20 people at once, each with their own link | 95% in under 1 second, and each account has exactly 1 used link |
| Reset in the middle of a busy day | 78 other calls a second, the busiest moment after three years, and 20 resets in 1 minute | The other calls get at most 5 ms slower, and 0 customers hang at a counter |
| Notices while links wait | 20 links and 5 notices at once, mail server answers after 2 seconds | All 5 notices are handed over within 1 minute |
| Flood | 50 requests a second for 2 minutes, each for another unknown address | 0 emails go out, the alarm comes within 6 minutes (B8), and counters can still call customers |

## Where it runs, and how it comes back
The documentation of smart-queue describes no live installation. We plan with one server in the AWS region Mumbai that runs the app, the waiting-time service and the database with Docker Compose, which is the way the app is delivered today (A10). D3 asks the client to confirm it.

| Environment | What it is for | Which data | Who may change it |
| --- | --- | --- | --- |
| Development | Building and quick tests, on the computer of a developer. | Made-up data in H2 or PostgreSQL. No email leaves it. | Each developer |
| Test installation (B11) | Acceptance, load tests, the trial, and practising the recovery. | Made-up accounts in PostgreSQL 16. A mail catcher shows the emails. There are two exceptions. For the trial in M3 it sends through the real Amazon SES, only to mailboxes opened for the trial. On the day of a practised recovery it holds a real nightly copy, with email off. | Development team. On the day of a practice, only whoever runs the app can reach it |
| Production | The real work. | Real data. | Whoever runs the app. A release, including its change of the database, needs a yes from the second developer and then from the client's management. A repair of data by hand needs a yes from the client's management. Who decides on settings and on updates of the server stands below the drawing. No developer changes it directly |

```mermaid
flowchart LR
  accTitle: Two people say yes before a release reaches real people
  dev[Development<br/>a developer builds]:::service --> checks[Automatic checks<br/>all must pass]:::entry
  checks --> test[Test installation<br/>journeys and load]:::service
  test --> review{{Second developer<br/>says yes}}:::waiting
  review --> yes{{Client's management<br/>says yes}}:::waiting
  yes --> prod[Production<br/>outside opening hours]:::good
```

The drawing is the way of every change to the program or to the structure of the database. Other changes don't go this way:

- **Settings of the installation, values of the alarms, and updates of the server:** whoever runs the app decides on them alone. There is one exception: email isn't switched on in production for the first time before the client's management has decided D1.
- **How long logs and nightly copies stay:** only the client's management changes this, with the main login of the AWS accounts (B9, B18).
- **A repair of data by hand:** the client's management says yes to one statement that a second person has read (B10).

The second developer reads the change after the test installation, so that they see its results as well. The old version stops before the new one starts. We estimate 2 minutes without the app, and it happens outside opening hours.

| What happens | Back within | Data that can be lost | How |
| --- | --- | --- | --- |
| The program crashes or the server restarts | 5 minutes, estimated | None that was saved. An email that was just going out is marked as failed | Docker starts it again by itself. The person asks for a new link |
| A release is broken | 15 minutes | None | The old version is started again. It works with the new tables. All logins are ended, so everybody logs in again (B10) |
| The database is lost | 4 hours | Everything since 02:00 of the last night, at most 24 hours | The nightly copy is loaded into a new database. Before the app opens, all logins are ended, and people who were erased in the last 30 days are erased again (B9, B10) |
| The server or the whole region is lost | 8 hours for the server, 24 hours for the region | Everything since 02:00 of the last night, at most 24 hours | A new server is set up, in the region Hyderabad if Mumbai is gone. The copy is loaded there, with the same steps before the app opens |

All of these times are estimates today. Going back to the old version is measured in M1, and bringing back the database in M3. The 8 hours for a lost server and the 24 hours for a lost region aren't practised, so they stay estimates. After a nightly copy was loaded, people who changed their password that day have their old one again. They see that the new one doesn't work, and reset it once more.

## How we know that it helps
It helps if people get back in by themselves and quickly. Two of the figures come from counting lines in the log, which hold no names or addresses (B7). Two come from the new tables, where only totals and times are read, and one from a list at the reception.

| Measure | How it is counted | Good when | Where it comes from |
| --- | --- | --- | --- |
| People who finish | Completed changes divided by saved requests, each month | At least 80%. We assume 96% (A5), which may be too hopeful, because unknown addresses count as requests too | Log lines `changed` and `saved` |
| Time until they are back in | Middle value from the request to the saved password | Under 5 minutes | `requested_at` and `used_at` in `password_link`, looked at once a week, before rows are deleted |
| Emails that fail | FAILED divided by all emails, each week | Under 1% | Table `password_email` |
| People who get stuck | Requests over the limit of 5 an hour | Under 2% of requests. More means that emails arrive late or not at all | Log lines `over_limit` |
| Fewer calls for help | Organizations count how often somebody asks for help with a password, for one month before and one after | Half as many after one month | A list at the reception. Nobody counts this today, so it has to start before M4 |

## Starting to use it
No data has to be moved, and nobody needs a new account. The start is a release, a switch and a short message to the organizations.

| Step | Who | When | Done when |
| --- | --- | --- | --- |
| Set up the production server, its web address with HTTPS, and the nightly copy | Whoever runs the app | Before M1 goes live, at the latest before the practised recovery in M3 | The app answers under `https`, and a first copy with its list lies in the second AWS account (B9, B17) |
| Check the email addresses of staff and admins | Organization admin | Before M4 | Each organization has confirmed its list. A wrong address would send the link to a stranger (R5) |
| Try out which emails the switch turns on | Whoever runs the app, with the development team | On the test installation, during M2 | There is a list of every email that went out, and D1 is decided |
| Tell the organizations | Client's management | One week before M4 | Each admin has a page with the steps, what the notices mean, and the sender's address |
| Trial with ten people | Client's management, with the development team | M3 | The list for M3 is ticked off |
| Release, with email still off | Whoever runs the app | M4, outside opening hours | Everybody who was logged in still is, and the page says that a reset isn't available |
| Switch email on and do one real reset | Whoever runs the app | The same evening | The email arrives, the password is changed, and the notice comes |
| Watch the first week | Whoever runs the app | Each morning for 7 days | Failed emails, alarms and the weekly figures were looked at |

**Going back:** if the emails are the trouble, whoever runs the app switches them off, and the page says that a reset isn't available. That takes about 5 minutes, and for about 2 of them the whole app is away, because the switch needs a restart. If emails reach strangers, this doesn't wait until closing time. If the login check is the trouble, the old version is started again and all logins are ended. New passwords stay valid. Links that were already sent stop working, because their page is gone.

Training isn't needed for customers. Staff need to know one thing: a reset logs them out at the counter too, and their customer goes back to the queue.

## Who does what
The development team builds, the client decides, and whoever runs the app operates it. After the start, the regular work takes about half an hour a week by our estimate, nearly all of it for whoever runs the app. A quarter of an hour goes to the database. The rest goes to comparing the emails with Amazon's numbers and to the weekly figures. The monthly update of the server and the two practised recoveries a year come on top.

| Task | Responsible | Helps | Is told |
| --- | --- | --- | --- |
| Decide on scope, on every point of "Decisions needed" except D4, and on the start | Client's management | Development team | Organization admin |
| Build the reset and its tests | Development team | Whoever runs the app | Client's management |
| Accept a milestone | Client's management | Whoever runs the app | Development team |
| Set up server, sender, copies and alarms | Whoever runs the app | Development team | Client's management |
| Release and go back | Whoever runs the app | Development team | Organization admin, if opening hours are touched |
| Look at failed emails and alarms | Whoever runs the app | Development team | Client's management, after an outage |
| Help a staff member who can't get in | Organization admin | Whoever runs the app | Nobody else |
| Answer a person who asks about their data | Client's management | Whoever runs the app | The organization that the person visits |
| Confirm times, duties and roles under the law (D4) | Data protection adviser | Development team | Client's management |
| Practise the recovery, twice a year | Whoever runs the app | Development team | Client's management |

Handed over at the end: the code with its tests, these four documents, the written steps for operation (B10), the set-up of alarms and copies, and the texts of pages and emails.

## Risks
The two that deserve the most attention are the other emails that start with the same switch, and accounts with a wrong address. Both are about strangers who get an email from a hospital's queue.

| No | Risk | Severity | What we do about it | Owner |
| --- | --- | --- | --- | --- |
| R1 | A call that needs a login skips the check of the login number, so an old login stays usable there | High | A test tries every call with an old login and stops the release if one answers (B14) | Development team |
| R2 | Switching email on also starts the other emails of the app, some of them to wrong addresses, with the place of a visit in them | High | Tried on the test installation first. Email stays off until D1 is decided | Whoever runs the app |
| R3 | Somebody floods the page with many addresses. Strangers get emails, and our sender gets a bad name | High | Alarm at more than 100 requests in 5 minutes (B8). D2 asks for a limit in front of the app | Whoever runs the app |
| R4 | Somebody who knows an address uses up its 5 requests an hour and keeps the owner from resetting | Medium | The approved limit allows it. The last link sent still works, and it goes to the owner's mailbox | Client's management |
| R5 | An account has a wrong address, so the link goes to a stranger who can then take the account over | High | Admins check the addresses of staff before the start. Confirming addresses is suggested as the next request | Organization admin |
| R6 | A customer hangs at a counter because "call next" and a reset come in the same instant | Medium | Both take the locks in the same order. Tested with 1,000 tries | Development team |
| R7 | Emails land in spam, or Amazon doesn't release the account in time | Medium | The sender domain is set up early (B13) and tried at three mailbox providers in M3 | Whoever runs the app |
| R8 | After a nightly copy was loaded or the old version started, ended logins work again | High | Written steps end all logins before the app opens (B10). Practised twice a year | Whoever runs the app |
| R9 | The code differs from what the design assumes, for example in how a login is kept, and the work grows | Medium | M1 starts with a look at the code against A6, A7 and A11, and reports before anything is built | Development team |
| R10 | After 37 days at the latest, nobody can tell any more who reset a password, unless the rows were set aside as proof in time: the rows live 7 days, and nightly copies hold them for up to 30 more | Medium | D5 asks for a lasting history. Until then, the emails to owners and admins are the only lasting trace | Client's management |
| R11 | Saving takes longer than 1 second when 20 people save at once | Low | Measured in M2. The remedy is a server with four cores | Development team |
| R12 | The app runs as one copy on one server, so a failure stops everything | Medium | Alarm after 2 minutes, or after 5 if only the database is gone, automatic restart, practised recovery. D3 asks whether this is enough | Whoever runs the app |
| R13 | A lost database loses up to 24 hours of work, because copies are made at night | Medium | D3 offers a managed database that can go back to any minute | Client's management |
| R14 | Whoever can open a person's mailbox can take over the account, because there is no second step | Medium | The owner gets a notice, and for staff the admins too. A link lives 60 minutes | Client's management |
| R15 | Somebody guesses a password at login, because wrong tries aren't limited | High | Left out of this release by the requirements. We suggest a request of its own before large hospitals join | Client's management |
| R16 | The migration works in H2 but fails in PostgreSQL | Low | Each change runs it on both (B12) | Development team |
| R17 | Whoever runs the app can read all data and change the hash of a password | Medium | Each access is for one reason and 4 hours, and is recorded. The client's management gets the list each month (B22), with each read of a nightly copy (B25) | Client's management |

## Decisions needed
Eight points need a person. We go on with our suggestion meanwhile, except for D1 and D7. M1 doesn't start before D7 is decided, and email isn't switched on in production before D1 is.

| No | Decision | Why it matters | Suggestion | Who decides | Needed by |
| --- | --- | --- | --- | --- | --- |
| D1 | May all other emails of the app start together with the reset? | There is one switch (A8). About 40,000 emails a month such as "your turn is near" could start the same day, also to addresses with typing mistakes. They can show that a person visits a hospital | No. Order a second switch in this release, so that only links and notices start | Client's management | End of M2 |
| D2 | Shall one network be limited in how many links it may ask for? | The limit of 5 counts for one address only. A program with many addresses isn't stopped (R3) | Yes: 20 requests in 10 minutes for each network, set in the web server in front of the app. That is a full day's use, so a hospital's shared Wi-Fi isn't hurt | Client's management | End of M3 |
| D3 | Is one server with a nightly copy enough? | After a lost database, up to 24 hours are gone, and it takes up to 4 hours | Yes for the start. Take a managed PostgreSQL before the first hospital relies on it all day: about US$33 a month for db.t4g.small with 20 GB, and the loss shrinks to minutes | Client's management | End of M3 |
| D4 | Are 7 days for rows, 30 days for copies, 180 days for logs, at most 12 months for proof after a leak or a request from an authority, and 30 days to answer a person right under the law? | Too short can break a duty to keep proof, too long a duty to delete | Yes, as built, until a person who knows the law says otherwise | Data protection adviser | Before M4 |
| D5 | Shall there be a lasting history of password resets? | After 37 days at the latest, a question such as "who took over this account in March?" has no answer (R10) | Yes, kept for 12 months, in a request of its own together with logins and changes of rights | Client's management | Within three months after M4 |
| D6 | Who helps people who can't open their mailbox? | They stay locked out, and somebody who helps without checking opens the door to fraud | For staff, the organization admin, who knows the person. For customers, nobody yet: they register again with another address | Client's management | Before M4 |
| D7 | Is the login number on each account approved (adr/1)? | The record still says "proposed", and M1 builds on it | Yes | Client's management, advised by the development team | Start of M1 |
| D8 | Who leads when data has leaked, who reports to the authorities, and who reads reports of holes? | The first report may be due after 6 hours. Then it is too late to look for a person | The client's management leads, whoever runs the app does the technical steps, and the data protection adviser reports. One person stands in for each | Client's management | Before M4 |

The US$33 are 0.042 x 730 hours = 30.66, plus 20 GB x 0.131 = 2.62.

## Assumptions
The requirements hold no figures about people or load, so most of the sizes rest on A1 to A5. All four documents use these numbers.

| No | Assumption | If it is wrong | How it gets checked |
| --- | --- | --- | --- |
| A1 | One small installation has about 5,000 accounts and 20,000 visits a month | With ten times as many, the app itself becomes the limit, not the reset | Count both in the database at the start of M1 |
| A2 | Use grows to one and a half times after one year and to three times after three | Sizes change in proportion. There is room for twice that | Compare the counts every half year |
| A3 | There are 5 organizations with 2 admins each, 90 staff and 4,900 customers | More admins mean more notices, nothing else | Count in the database at the start of M1 |
| A4 | It is open on 25 days a month for 10 hours. The busiest hour has twice the average, a visit takes 1 hour, each active person logs in once a day, and an open page makes one call every 10 seconds | The busiest moment moves in proportion | Measure calls a second in the first month |
| A5 | There are 500 requests for a link a month. 480 end in a new password, 10 of them by staff | Up to 5,000 a month change nothing in the design | Count the log lines each month (B7) |
| A6 | All customers, staff and admins stand in one account table with one login page, and an address belongs to one account | With several tables, a link also has to store which kind of account it is for | Look at the code at the start of M1 |
| A7 | The login number works with the way the app keeps a login today, be it a session on the server or a signed token. Nobody has told us which one it is | The place of the check moves, the rule stays | Look at the code at the start of M1 |
| A8 | One switch turns on all emails of the app | If each email has its own, D1 falls away | Try it on the test installation |
| A9 | Emails go through Amazon SES in Mumbai, and handing one over takes about 0.2 seconds | At 2 seconds each, 20 links still need only 45 seconds, but the target of 30 seconds is missed | Measure with the real account in M3 |
| A10 | Production is one server with 2 processor cores, 4 GB of memory and a disk of 40 GB in AWS Mumbai, with Docker Compose and PostgreSQL 16 | Chapters on places, copies and alarms change, the reset doesn't | D3 |
| A11 | Computing the hash of a password takes about 100 ms | At 300 ms, the target for saving is missed with 20 people at once | Measure in M1 |
| A12 | The app answers about 200 calls a second on this server, at 10 ms of computing for each | At 78 calls a second after three years, there would be less room than we say | Load test in M2 |
| A13 | The people who use it are in India | Other laws count as well, such as the GDPR for people in the European Union | Ask the client's management |
| A14 | 99.5% in opening hours is enough. So is being back within 4 hours after a lost database, 8 after a lost server and 24 after a lost region, each with at most 24 hours of lost data | Then D3 has to be decided for the managed database | D3 |
| A15 | After a reset, the account and the counter of a staff member stay switched on | The admin would have to switch the counter on again each time | Ask for it in the trial |
| A16 | The existing tables grow by about 1 KB for each visit, so by about 1.4 GB in three years | Copies get larger and a recovery takes longer | Look at the size of the database each month |

For A16: 25,000 visits x 12 months + 45,000 x 24 months = 1.38 million visits. The answers that the client gave are known to us only as quoted in the requirements.

## Words used
These words come up in this document and aren't everyday ones for somebody who runs a hospital, a bank or an office.

| Term | Meaning |
| --- | --- |
| Link | The web address in the email. It contains a secret that is different each time |
| Hash | A fingerprint of a text. It can be compared, but the text can't be computed back from it |
| Login number | A number on each account that goes up by one at a reset. Whoever runs the app can also raise it by hand to end logins. A login that remembers another number is refused |
| Session | The time from logging in on a device until logging out |
| Token | The ticket of a customer, such as A-57 |
| Counter | The place where a staff member serves customers |
| Notice | The email that tells the owner or an admin about a changed password |
| Test installation | A second smart-queue with made-up people, where everything can be tried |
| Nightly copy | A full copy of the database, made at 02:00 and kept elsewhere for 30 days |
| Release | The moment when a new version of the program replaces the old one |
| Amazon SES | The service of Amazon that delivers emails |
| Mail catcher | A program that shows emails on a test page instead of sending them |
