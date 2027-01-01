# Data protection and security

## In short
A reset by email makes the mailbox of a person the key to their account. This document says how that key is kept small: one link, 60 minutes, one use, and everybody who was logged in is out. The addresses, accounts and times that the reset keeps in its two tables are deleted after 7 days, and are gone from the nightly copies after 37. Three things stay longer. The access log of the web server keeps the time, path and network address of each call for 180 days. The record of what people type on the server stays for 180 days too, and can hold an address that was searched for. Rows that are set aside as proof, after a leak or for an authority, stay for at most 12 months.

Each promise below is one that the design keeps, or that is on the list of additions and built before the start. A security review of this design wasn't among the papers that we had. The stories of this document are our own, and those of the review have to be added when it is there.

| Promise | How it is kept | How it can be checked |
| --- | --- | --- |
| Nobody learns from the page who has an account | One sentence for every address, and the same work for the call, which never looks for the account | Ask for a known and an unknown address: same text, and middle values less than 20 ms apart |
| After a reset, every old login is out | Each call compares the login number of the account (adr/1) | Log in on two devices, reset, and press anything on both. The test of all calls does it for each one (B14) |
| A link works once, and for at most 60 minutes | Time and use are checked again while the password is saved | Open a used link and one of 61 minutes |
| No password and no working link can be read anywhere at our side | The database holds hashes, and the log holds neither | Search a nightly copy and the log for a password and a link that you know |
| The address, account and times of a request are gone from the two tables after 7 days, and from the nightly copies after 37 | The email job deletes every hour (B8 watches it), and the copies end after 30 days. Three things stay longer: the access log for 180 days, without email address or account (B18), the record of what people type on the server for 180 days, which can hold an address that was searched for (B22), and rows that were set aside as proof, for at most 12 months (B9) | Ask for the age of the oldest row and of the oldest copy |
| The admins of one organization don't hear about staff of another | The notice goes by the organization of the staff member | Two test organizations, one reset, and a look at every email |
| No password is changed with a link without a notice to the owner being saved | Both are saved in one transaction, and the email job sends the notice once. It can still fail, which is recorded, or be lost while it waits, if the tables are lost or emptied | Reset and wait for a minute for the email. Then let sending fail on the test installation, and look for the recorded failure |

## What is at stake
The worst loss isn't the password. It is what stands behind it: who visits which department of a hospital, and when.

| Loss | What it looks like here | Who bears it |
| --- | --- | --- |
| A stranger reads along | Somebody takes over a staff account at a hospital and sees the names in the queue of a department | The visitors, whose illness can be guessed, and the hospital, which has to explain it |
| A visitor is found out | Somebody learns from the page that a neighbour has an account | The visitor |
| A stranger acts | With the account of an admin, somebody switches off counters or adds staff | The organization and everybody in its waiting room |
| The work stands still | Nobody can reset for a day, and staff who forgot their password can't open their counter | Staff and visitors. Counters with a logged-in person go on |
| The good name of the sender | After a flood, mailbox providers sort our emails as spam, also the honest ones | The client, for weeks |
| The proof is missing | After 37 days at the latest, nobody can say who took over an account, unless the rows were set aside as proof in time (R10) | The client, towards a hospital or an authority |

## Who is responsible for which data
Our suggestion is that the client decides about the accounts, because one account works at several organizations. Each organization decides about its staff and its queue. A person who knows the law has to confirm these roles (D4).

```mermaid
flowchart LR
  accTitle: Each step that data takes needs a promise of its own
  a([Customer or staff<br/>whose data it is]):::people -->|notice| b([Organization<br/>such as a hospital]):::people
  b -->|contract| c[Client<br/>runs smart-queue]:::service
  c -->|contract with Amazon| d[Amazon Web Services<br/>server, emails, logs]:::outside
  c -->|order, no real data| e[Development team<br/>builds and helps]:::service
```

| Data | Who decides about it | Who processes it | What follows from that |
| --- | --- | --- | --- |
| Accounts of customers, and their resets | The client, as a suggestion | The client, with Amazon | The client writes the notice on data protection, and answers people who ask |
| Accounts of staff and admins, and their resets | The organization that employs them, as a suggestion | The client, with Amazon | The contract with each organization has to name the reset and the notices to admins |
| Tokens and appointments | The organization, as today | The client, with Amazon | Nothing changes with this release |
| Addresses typed by strangers, without an account | The client, as a suggestion | The client, with Amazon, where the server and the nightly copies are | There is nobody to inform, so 7 days and no other use |
| Logs and network addresses | The client | The client, with Amazon | Used for three things and nothing else: finding attacks and faults, watching how fast calls are, and counting how many people finish or get stuck. The counting uses lines without names, addresses or account numbers (B7) |

The development team has no access to real data, also not on the day when a recovery is practised with a nightly copy (B11). If it ever needs one to find a fault, the way is that of "People with special rights".

## Who might attack
Most of them need no skill: the page is open to everybody, and the easiest way in is a mailbox that somebody left open.

| Who | What they want | What they can do already | Where they would start |
| --- | --- | --- | --- |
| A curious person who knows somebody | To learn whether that person visits a clinic | Type the address on the page to ask for a link | Comparing the sentence and the time of the answer |
| A partner or colleague with an open mailbox | To read along, or to do harm | Ask for a link and open it in that mailbox | The phone on the table. This works (R14) |
| A former staff member | To look at the queue, or to take revenge | Use an old phone that is still logged in, or an old link | The staff screen, before the admin has deactivated the account |
| A staff member | To learn about colleagues or a known visitor | See the queue of their counter, as today | The screens that they may use anyway. The reset gives nothing more |
| A program from the internet | To send junk, or to do harm | Send thousands of requests, since no network is limited (R3) | `POST /api/password-reset/request` |
| A thief of passwords | Accounts that use the same password elsewhere | Try passwords at the login without a limit (R15) | The login page, not the reset |
| A person who runs the app | To look somebody up, or to help a friend | Read addresses of the last 7 days in the database and back to about day 37 in the nightly copies, and change a password hash | `smartqueue_read`, a nightly copy, or the written steps |
| A blackmailer | Money | Look for holes in the server and in packages | The web server, or a mail to whoever runs the app |

## How it could go wrong
These are stories that could happen with this product. The numbers T1 and so on belong to this document only. T2, T6, T8, T11 and T14 are the ones that this release doesn't stop; T11 is recorded, but not prevented. T15 and T17 happen outside our system, so they can only be made harder.

| No | What happens | How it would be done | What is lost | What stops it | How it is noticed |
| --- | --- | --- | --- | --- | --- |
| T1 | A neighbour finds out who visits the clinic | Types ten addresses on the page to ask, and compares text and time | Whether a person has an account | Same sentence, same work in `request`. Only the email job looks for the account | Hardly. The person concerned gets an email that they didn't ask for |
| T2 | A partner resets the password in an open mailbox | Asks for a link, opens it on the same phone, chooses a password | The account of that person | Nothing stops it: whoever has the mailbox has the account (R14). The old logins end, so the owner is out and notices | The notice by email. The partner can delete it. For staff, the admins get one too |
| T3 | A stolen phone stays logged in | The thief uses the staff screen with the open login | The queue of one counter | The owner resets, and each call of the phone is refused from then on | The owner knows. The next press on the phone shows the login page |
| T4 | A former staff member gets back in | Kept a link from half an hour before the account was deactivated | The staff account | `complete` asks for an active account under the lock, and answers 410 | Log line `link_refused` |
| T5 | A link leads to a foreign site | Sends `request` with a forged "Host" header for the address of an admin | The secret, and with it the account | The web address comes from the setting, never from the call | The test before each release |
| T6 | A program floods the page | 10 requests a second with bought addresses | Our good name as a sender, and time of the job | Only 5 emails with a link in 60 minutes for each address. Many addresses aren't stopped (R3) | Alarm at more than 100 requests in 5 minutes |
| T7 | Somebody keeps an admin out | Asks for a link for the admin's address 5 times at the start of every hour | The admin can't ask, and older links are invalid | The last link that was sent still works, and it lies in the admin's mailbox (R4) | The admin gets five emails that they didn't ask for. Log lines `over_limit` |
| T8 | A link goes to a stranger | An admin once typed the address of a nurse with a mistake. The nurse asks for a link, and a stranger gets it | The staff account | Nothing in the program, since addresses aren't confirmed (R5). Admins check the addresses before the start | The notice to the admins, when the stranger uses the link |
| T9 | Somebody reads secrets in the log | Has access to CloudWatch, and searches for `token` | Working links | The secret stands after the `#`, travels in the body, and bodies aren't logged (B17) | A search for a known link, before each release |
| T10 | A nightly copy is stolen | Gets into the second AWS account | Everything of the app up to last night | It is encrypted. For somebody who has the key too, links in it are useless, because they are hashes. Passwords are hashes as well, but weak ones could be guessed by trying. The rest would be readable | Late, but not never: each read of a copy is recorded (B25), and the reads stand in the monthly list for the client's management. One without a written reason stands out. No alarm goes off |
| T11 | A person who runs the app looks up a friend | Opens `password_link`, or a nightly copy, and searches for the address | Whether the friend asked for a link: in the last 7 days from the database, and back to about 37 days from the copies | Access for one reason and 4 hours. Work on the server is recorded (B22), and so is each read of a copy (B25). It isn't made impossible | The monthly list for the client's management |
| T12 | The next person at a shared computer uses the link | Opens the history of the browser in the waiting room | The account, if the link is unused and younger than 60 minutes | The page takes the secret out of the address bar (B5). After a change, the link is worth nothing | The notice to the owner |
| T13 | The admin of another organization gets a name | A fault in the query for admins | That a nurse works at another hospital | The query asks for the organization of the staff member. Test with two organizations (REQ-11.b) | The admin who wonders about the email |
| T14 | Somebody guesses a password | A program tries the 100 most common passwords at the login page | The account | Nothing in this release (R15). The requirements leave it out | Not at all today |
| T15 | A forged email imitates ours | "Your password was changed, click here" from a similar sender | A password that somebody types on a foreign page | Our sender domain is protected (B13). Our notices hold no link, so that people can learn it (B19) | People who ask whether an email is real |
| T16 | Ended logins come back | The database is lost, and the copy of last night is loaded in a hurry | Accounts whose password was changed that day | The written steps raise all login numbers by 1,000 and empty the links (B10) | The practice, twice a year, tries an old login |
| T17 | Somebody at the email provider reads along | Reads the emails on their way | A link in its 60 minutes | The contract with Amazon, and the short life of a link | The notice to the owner |
| T18 | Switching email on tells strangers about visits | The same switch starts "your turn is near" by email, also to wrong addresses | Who visits which place | Tried on the test installation. Email stays off until D1 is decided (R2) | The list of every email that went out when the switch was tried on the test installation, in M2 |
| T19 | A harmful package comes with an update | A library that the app uses was taken over | Everything that the app can read | The scan on each change and every night (B12), and a second person who reads each new package | Warnings of the scan |
| T20 | A customer hangs at the counter | A staff member resets in the instant in which they press "call next" | The place of a visitor | Both take the queue lock first, and the login is checked again under it (R6) | The query of the test, 1,000 tries |

## Several layers of protection
Each layer is built as if the one before it had already failed. The weakest place is the way around all of them: the mailbox of the person.

```mermaid
flowchart TB
  accTitle: Five layers stand between a stranger and a new password
  accDescr: The drawing follows the call complete, which changes a password.
  net([Anybody on the internet]):::people --> web[Web server<br/>HTTPS, closed ports]:::entry
  web --> form[Form of the call<br/>4 KB, secret of the right form]:::entry
  form --> link[Secret of the link<br/>an unknown one is refused]:::entry
  link --> rule[Rules under the lock<br/>active, unused, newest]:::service
  rule --> right[Rights in the database<br/>the app can't drop tables]:::service
  right --> db[(Data<br/>secrets only as hashes)]
```

The drawing holds for `POST /api/password-reset/complete`. Other calls pass fewer or other layers:

- **Calls that need a login** pass the login number instead of the secret, on every call.
- **`check`** needs the secret, and only reads. It takes no lock.
- **`request`** needs neither a secret nor a login, because whoever asks has neither. It may count and save rows, but at most 5 in 60 minutes for one address, and it never looks for an account. Against many addresses there is only the alarm (R3).
- **`status`** needs nothing either, and doesn't reach the database.
- **Calls that are open today,** such as the display board and the login itself, stay as they are.

| Layer | Protection | Still holds if |
| --- | --- | --- |
| Network | Only port 443 is open, and port 80 to send people on. The database can't be reached (B17) | Somebody knows the password of the database |
| Web server | HTTPS with a valid certificate. A network address can be blocked by hand | Somebody listens in the Wi-Fi of the hospital |
| Form of the call | 4 KB, a complete address, a secret of the right form (B6) | Somebody has found a fault that needs a large or odd call |
| Link or login, for the calls that need one | 32 random bytes, or the current login number | Somebody knows addresses, numbers of accounts and the code of the app |
| Rules under the lock | Active account, unused link, newest link, same address | Two calls come at the same time |
| Database | Each login has only the rights for its job. Links and passwords are hashes | Somebody reads a copy, or has the login for reading: no link works, and only weak passwords could be guessed from a copy |
| Copies | In a second account where the server can't read or delete (B9) | The whole server is in foreign hands |
| People | A second step, 4 hours, a written reason, a record (B22). The owner and the admins get a notice | Everything else has failed, and only an attentive person is left |

## Keeping customers and people apart
Nobody reaches another person's reset by changing something in a call, because the calls take no account number. A reset reaches beyond its own account in two places, both inside one organization: the query for the notice to admins, and the customer whom a staff member was serving, who goes back to waiting at the same place.

| Attempt | What answers it | Test |
| --- | --- | --- |
| A customer adds `account_id` of somebody else to `complete` | The field is ignored. The account comes from the secret alone | Change with added fields: only the own password changes |
| A staff member uses their own link for the account of a colleague | A link belongs to one account. There is no field for another one | As above, with two staff accounts |
| An admin asks for a link for a staff member to read it | The email goes to the address of the staff member, not to the admin | Ask as the admin, and look at where the email goes |
| An admin of organization B waits for news about A | The query asks for the same organization | Two organizations with two admins each: A's two get a notice, B's get none |
| A customer tries to read `password_email` through the app | No call shows it | The list of all calls holds none that returns it (B14) |
| Somebody with an ended login repeats an old call | The login filter refuses, before any data is read | Every call is tried with an old login (B14) |
| A staff member without rights opens the admin screens after a reset | The role is as before. The reset changes no role | Log in after the reset, and call an admin page |

## Sign-in and sessions
The reset follows today's rules for passwords and adds strict ones for links. No second step exists today, for nobody, and this release doesn't bring one.

| Subject | Rule | Why |
| --- | --- | --- |
| Rules for passwords | The same as at registration today. The code map doesn't name them | The client's answer. Two sets of rules would confuse people |
| Life of a link | 60 minutes from the request | The client's answer. Long enough for a slow mailbox, short enough for a forgotten one |
| Use of a link | One change. Opening uses nothing up | Mail programs open links by themselves |
| Number of links | 5 in 60 minutes for each address. The newest counts | The client's answer. It protects a mailbox from being flooded |
| Strength of a link | 32 random bytes from the secure generator of Java | 2 to the power of 256 values: guessing is hopeless, so no limit on tries is needed |
| Logins after a reset | All end at once, also on the device of the reset | Whoever knew the old password is out |
| Logins after a normal change | They stay, as today | The requirements leave it for later. Whoever fears a thief should use the reset |
| Wrong passwords at login | No limit, as today | Left out by the requirements. It is a real gap (R15) |
| Second step | None | Nobody has asked for it. For admins of hospitals it would be the best next step |
| Recovery without a mailbox | None (D6) | Somebody would have to check who the person is |
| A staff member leaves | The admin deactivates the account: session, links and new requests end at once | The same press of a button as today |
| A device is lost | The person resets the password from any other device | There is no list of devices, and single ones can't be logged out |

## Who may see and do what
Customers and staff see no new data about others through the reset, and organization admins only the notices about their own staff. Whoever runs the app does get a new view: the typed addresses, the resets and the failed emails, for 7 days in the database and up to day 37 in the nightly copies.

| Data or action | Customer | Staff | Organization admin | Whoever runs the app |
| --- | --- | --- | --- | --- |
| Ask for a link for an address | Yes | Yes | Yes | Yes, like everybody |
| Change a password with a link | Own account | Own account | Own account | Own account |
| Learn that an account exists | No | No | Staff of their organization, and the customers that the admin screens show, as today | Yes, in the database |
| Learn that a password was reset | Own, by email | Own, by email | Own, and that of staff in their organization, by email | Yes, for 7 days, and up to day 37 in the nightly copies |
| Approve or stop a reset | No | No | No. They can deactivate a staff account | No. They can switch email off for everybody |
| See typed addresses and failed emails | No | No | No | Yes, for 7 days, and up to day 37 in the nightly copies |
| See a password or a working link | No | No | No | No, neither is stored readably |
| End all logins of one account | Own, by a reset | Own, by a reset | Own, by a reset. Those of a staff member, by deactivating the account | Yes, with the statement of B10 in the database |
| Change the settings for email | No | No | No | Yes |
| Read logs and the record of access | No | No | No | Yes. The client's management gets the list of accesses |

**What each can take out as a file:** the reset offers no file to anybody. Exports of today stay as they are. Whoever runs the app could copy tables out of the database. That is recorded, but not prevented (R17).

## People with special rights
Few people can reach the real data of everybody. Whoever runs the app and the development team get it for 4 hours at a time (B22). Two rights have no end: organization admins always see the accounts of their own staff, and the customers that the admin screens show today. And the client's management holds the main logins of the two AWS accounts, locked away for the few tasks that need them. Nobody who builds or runs the app can quietly remove the traces, because only the client's management can delete copies and logs, and it gets the list of accesses each month.

| Who | Can reach | How they get access | How it is seen |
| --- | --- | --- | --- |
| Organization admin | Accounts of their own staff, and the customers on the admin screens, as today. Nothing of the reset except the notices | Registered the organization, or was added | Not recorded today (D5) |
| Whoever runs the app | Server, settings, log, database, and reading the nightly copies | Personal AWS login with a second step, 4 hours, with a written reason (B22) | What is typed on the server is recorded for 180 days (B22), and so is each read of a nightly copy (B25). The client's management gets a list of both each month |
| Development team | Code, and the test installation except on the day of a practised recovery. Production only to find a fault | Through whoever runs the app, after a yes from the client's management. 4 hours | As above |
| Client's management | The main login of both AWS accounts, and deleting nightly copies. The record of who read the copies | For the record, a personal login that can only read it (B25). The main logins are kept in a safe place with a second step. Used for four things: changing how long logs and nightly copies stay, deleting copies, logs or proof by hand, closing an account at the end of a contract, and an emergency. Not for daily work | Each use of a main login is recorded for 180 days (B25) |
| Amazon | The machines under the server | By contract | Reports of Amazon for its customers |

```mermaid
flowchart LR
  accTitle: An engineer's access to real data ends after four hours
  a([Engineer asks<br/>with a reason]):::people --> b{{Client's management<br/>says yes}}:::waiting
  b --> c[Whoever runs the app<br/>opens the access]:::entry
  c --> d[Work on the server<br/>each line is recorded]:::service
  d --> e[After 4 hours<br/>the right is gone]:::good
  e --> f([Management reads<br/>the list each month]):::people
```

For whoever runs the app, the yes isn't asked for each time, because an alarm can't wait. The reason is written down all the same, and the list shows it.

**What nobody who builds or runs the app may do alone:**

- Bring a change of the program or the structure of the database into production. A second developer and the client's management say yes first.
- Repair data by hand, such as copying a deleted row back. The client's management says yes, and a second person reads the statement.
- Switch email on in production for the first time. The client's management decides D1 first.
- Delete nightly copies or logs, or change how long they stay. This one is also impossible for them: only the client's management can, and it is recorded (B25).

All but the last are rules of work. Somebody with access to the server could break them, and the record of access would show it (B22).

**What one person who runs the app can do alone:**

- Read the database and the nightly copies.
- Change settings: email on or off once D1 is decided, the web address, the mail server, and the values of the alarms.
- Update the server and its programs, after a try on the test installation.
- End logins, go back to the old version, and start the recovery of a lost database.
- Change the hash of a password. It is a task in one case only, after a reset that changed the wrong account, and then it needs a yes like every repair (B10). But nothing stops them from doing it without one.

That remains, and R17 names it.

## Encryption and keys
Everything that comes to the server or leaves it is encrypted on its way, and the disk and the copies are encrypted as well. Inside the server, the programs talk to each other without encryption. Links and passwords are hashes on top of that. Somebody who reads the whole database can't use a link from it. Strong passwords are safe too, but weak ones could still be guessed from their hashes by trying, at the speed that today's method allows (A11).

```mermaid
flowchart TB
  accTitle: Data is encrypted once it leaves the server and where it lies
  b([Browser]):::people -->|HTTPS| w[Web server<br/>holds the certificate]:::entry
  w --> a[smart-queue]:::service
  a --> d[(PostgreSQL<br/>on an encrypted disk)]
  a -->|TLS| m[Amazon SES]:::outside
  a -->|TLS| l[CloudWatch<br/>encrypted]:::outside
  s[(Secrets Manager<br/>the app gets two passwords)] -->|at the start| a
  d -->|encrypted copy| c[(Second account<br/>key of its own)]
```

Inside the server, the web server, the app and the database talk without encryption, because nothing leaves the machine. Whoever could listen there could read the memory as well. If D3 brings a managed database, this way needs TLS too. Our promise for emails ends at Amazon: whether the last part to the mailbox is encrypted also depends on the provider of that mailbox.

| Key or secret | Protects | Kept in | Who can use it | Changed |
| --- | --- | --- | --- | --- |
| Certificate for HTTPS | The way from the browser | The web server | The web server | Before it runs out, by itself if the issuer offers it |
| Password for Amazon SES | Sending in our name | AWS Secrets Manager (B21) | The app at its start, whoever runs the app | Once a year, and at once if it gets out |
| Password of `smartqueue_app` | The database | AWS Secrets Manager (B21) | As above | As above |
| Password of `smartqueue_backup` | Reading the whole database for the nightly copy | AWS Secrets Manager, in the same secret as `smartqueue_app` (B21) | The nightly copy, whoever runs the app | As above |
| Passwords of `smartqueue_migrate`, `smartqueue_read` and `postgres` | The logins of the database that people use | AWS Secrets Manager, in a secret that the server can't read (B21) | Whoever runs the app, with a personal login | As above, and when somebody leaves who knew one |
| Key that signs logins, if there is one (A7) | Logins against forgery | As today. Moves to AWS Secrets Manager if it stands in a file | The app | When going back to the old version (B10), and if it gets out. Everybody logs in again |
| Key of the disk | The data, if a disk is lost | AWS KMS (B24) | The server | By Amazon, each year, once we have switched that on (B24) |
| Key of the nightly copies | The copies | AWS KMS in the second account (B9) | Whoever runs the app for reading, the server only for writing | By Amazon, each year, once we have switched that on (B9). Older copies stay readable, because Amazon keeps the earlier versions of the key |
| Secret in a link | One account, for 60 minutes | Only in the email. We keep the SHA-256 hash | Whoever has the email. Amazon and the mailbox provider could read it on the way (T17) | With each request |

**If a secret gets out:** make a new one in AWS Secrets Manager, restart the app if it uses this one, take back the old one, and look in the records for what was done with it. For Amazon SES that takes about 15 minutes. Afterwards the steps of "When data has leaked" decide whether somebody has to be told.

## Records that prove what happened
For 7 days the running product can say exactly which account was reset, when, and who was told, unless the two tables had to be emptied in that time. The nightly copies can still say it until about day 37 (B9), and the folder `proof/` for as long as a case is open, if rows were set aside for it. After that, the logs hold only counting lines, failures, times and network addresses. They stay for 180 days, and so does the record of who had access to the server, with names and reasons (B22), and the record of who read the nightly copies (B25).

| Record | What it holds | What it never holds | Who can read it | Kept for |
| --- | --- | --- | --- | --- |
| `password_link` | Address, account, time of the request and of the change | The secret, the password, the network address | Whoever runs the app | 7 days |
| `password_email` | Kind, recipient, state, time, reason of a failure | The text of the email, the address in the reason | Whoever runs the app | 7 days |
| Log of the app | Counting lines and failures (B7), errors of the program | From the reset: address, name, account number, link, hash, password | Whoever runs the app | 180 days (B18) |
| Access log of the web server | Time, path, answer, network address | The bodies of calls, and so the password and the secret | Whoever runs the app | 180 days (B18) |
| Record of access to the server | Who, when, for which reason, what was typed. So it can hold an address or an account number from a statement | Passwords that are typed hidden | Client's management, whoever runs the app | 180 days (B22) |
| Record of AWS CloudTrail for both AWS accounts | Each read, write and deletion of a file in the second account, each use of a main login, each deletion of a log: which login, when, from which network address, which file | What stands in the files. The names of the files in `erasures/` and `requests/` hold no account number and no address (B9) | Client's management, whoever runs the app | 180 days (B25) |
| List of erasures, in the second AWS account | Date and account number of each erased person | Name, address | Whoever runs the app | 30 days (B9) |

The times of the two tables are those in the running product. Where the table names whoever runs the app, a developer can see the same for 4 hours after a yes from the client's management (B22).

**Can they be altered?** The two tables can: by a person with full rights, who is recorded, and by somebody who has taken over the app, who isn't, because the app itself may change and delete rows. The logs in CloudWatch can't be changed line by line, and only a person with the main login can delete a whole log. That leaves a line in the record of AWS CloudTrail (B25). This record lies in the second account, where whoever runs the app can read it, but not delete it or switch it off.

**What an investigator could answer:**

- *Was the password of this account changed with a link?* Yes, for 7 days from the tables, and until about day 37 from a nightly copy. After a leak the tables were emptied, and the rows from before it lie in `proof/`. After a nightly copy was loaded, the resets between 02:00 and the loss can't be found any more. The same holds if only the two tables were damaged and had to be emptied. Later only from a mailbox: if the owner still has the notice, or, for a staff member, one of the admins who got one.
- *From which network?* By comparing the time of the change with the access log, if few calls came in that second.
- *Was somebody trying addresses?* That there were many requests from one network: yes, for 180 days. Which addresses: for 7 days, and until about day 37 from a nightly copy.
- *Who looked at the tables, or opened a nightly copy?* For 180 days: the tables from the record of access (B22), the copies from the record of AWS CloudTrail (B25).

A lasting history of resets isn't part of this release. We suggest it (D5).

## Collecting only what is needed
We put each kind of data in question. Three were left out, and one stays although it touches people without an account.

| Data | Needed for | Could it be less | Decision |
| --- | --- | --- | --- |
| Typed address, also unknown ones | The limit of 5, and the same work for every address | Saving only known ones would show by the time who has an account | Kept for 7 days |
| Time of request and change | The 60 minutes, and "once" | After an hour, the limit and the link need neither | Kept for 7 days, for questions about missing emails |
| Name of the staff member in the notice | The admin has to know whom to ask | "A staff member" would help nobody | Sent, never in the subject line, and not stored by the reset |
| Hash of the secret | Finding the link | No | Kept for 7 days |
| Network address and browser at the request | It would help in finding an attacker | The access log of the web server is enough | Left out of the tables |
| Place, phone number, date of birth, as proof of who somebody is | A second proof at a reset | The mailbox is the proof that was chosen | Left out |
| Whether an email was opened | Measuring | No requirement needs it | Left out. The emails hold no hidden pictures |

Could 7 days be shorter? 60 minutes would be enough for the program. We keep a week, so that a failure on a Friday can still be understood on Monday.

## Laws and duties
**A person who knows the law has to confirm this whole chapter** (D4). We assume that the people who use smart-queue are in India (A13). If others use it too, for example in the European Union, more laws count.

| Duty | What it asks | How it is met here | Still open |
| --- | --- | --- | --- |
| Digital Personal Data Protection Act, 2023: a lawful reason | Consent, or one of the uses that the Act names, and only what is needed | The person asks for the link themselves. Little is collected | Which ground fits an address typed by a stranger. From which day each part of the Act counts |
| The same Act: telling people | A clear notice about what is collected and why | The data is listed in this document, ready for a notice | Nobody has shown us the notice of today. It has to name the reset |
| The same Act: rights of people | Access, correction, erasure, and a place for complaints | The steps stand under "Rights of people" | Who the contact is, and within what time |
| The same Act and its rules: telling about a leak | The Data Protection Board and the people concerned are told. We expect details within 72 hours | The plan under "When data has leaked" has these times | Form, and who sends it (D8) |
| The same Act: erasure, and its rules on keeping logs | Delete when the purpose is over. The rules may ask for some logs for one year | 7, 30 and 180 days | Whether one year counts here. It would be one changed value (B18) |
| Directions of CERT-In of April 2022 | Report certain attacks within 6 hours. Keep logs for 180 days in India | Logs stay 180 days in Mumbai. The plan has the 6 hours | Which incidents count, and who reports |
| Rules of 2011 under the Information Technology Act on sensitive data | They name passwords and medical records as sensitive, and ask for reasonable protection | Passwords are hashed. This document describes the protection | Whether and how long they count beside the newer Act |
| Children | The Act has stricter rules for people under 18 | The reset doesn't ask for an age | Whether children may have an account at a hospital. It concerns the whole app |
| Contracts of hospitals | Often own rules on access, logs and reports | The documents can be handed over | We have seen no contract. The client has to compare them |

## Rights of people
A person asks the organization that they visit, or the client. Whoever runs the app does the work in the database, and we suggest 30 days at most for the answer (D4).

| Right | How to ask | What happens | Answered within |
| --- | --- | --- | --- |
| To know what is kept | By email to the contact in the notice on data protection | They get the list of this document in plain words | 30 days |
| To get a copy | The same, from the address of the account | The rows of the last 7 days are searched by account and by address, and set aside on the same day. Once it is clear who asks, they are sent to the address of the account | 30 days. Setting aside can't wait, because the job deletes the rows after 7 days |
| To correct something | Staff ask their admin. Customers ask the contact | The address in the account is changed. An open link then stops working | 30 days, for a wrong address of staff the same day |
| To be erased | The same, from the address of the account | The rows of the reset are deleted. The account is deleted or made anonymous, as the app does it today. The code map doesn't say which, so M1 looks it up, and the answer to the person names the right one. Tokens and ratings stay for the numbers of the organization. The erasure is noted, so that it can be repeated after a copy was loaded (B10) | 30 days. In the nightly copies after 30 more. In the record of what was typed on the server after 180 days (B22) |
| To complain | The contact first, then the authority | The client's management answers | 30 days |
| To stop an email that isn't asked for | The same | We explain that somebody typed their address, and look whether it is misuse. Blocking one address isn't built | 7 days |

```mermaid
flowchart LR
  accTitle: A request is answered within 30 days
  a([Person asks<br/>day 0]):::people --> s[Rows are set aside<br/>for a copy, the same day]:::service
  s --> b[Client checks who it is<br/>within 3 days]:::entry
  b --> c[Copy written or data erased<br/>within 7 days]:::service
  c --> d[Second look: both tables<br/>the same day]:::waiting
  d --> e[Client answers<br/>by day 30]:::good
  e --> f[Copies are gone<br/>30 days later]:::good
```

**Setting aside** happens before the check, because the rows could be gone when it ends. Whoever runs the app saves the result of the first two queries in the database design ("Erasure, correction and copies") in an encrypted file, in the folder `requests/` of the second AWS account (B9). The third, for the login number, can wait until the copy is written, because that number doesn't disappear. Nobody outside gets the file before the check. A rule deletes it after 30 days, also when the check fails, so nobody has to remember it. By then its oldest rows are about 37 days old, no older than those in the nightly copies. For an erasure nothing is set aside.

**Checking who it is** matters most, because a false request for a copy is an attack too. The answer goes only to the address of the account. Somebody who has lost that mailbox needs the way of D6.

**If the rows were already older than 7 days when the person asked,** the answer is: "The addresses, times and emails of your resets are deleted in the running product. Beside your account itself, one number of them is left. It goes up by 1 with each reset. We also raise it by hand in three cases: for all accounts after the database was brought back from a copy, for all accounts after a leak, and for a single account whose logins have to end. So it doesn't show how often or when you reset your password. It stays as long as your account. Nightly copies can hold older rows until about 37 days after a reset, and so can an image of the disk, which we make before an update of the server and keep for 7 days. We don't search them for this answer. If somebody searched for your address while working on the server, the record of that work holds it for 180 days. The log of the web server keeps network addresses for 180 days, but it doesn't say whose they are." Whoever runs the app adds which of the three cases has happened since the account was made, as far as it is known. If rows about the person were set aside as proof, a person who knows the law decides whether the answer may say so.

## Requests from authorities
Only the client's management answers the police, a court or an authority. Whoever runs the app or a hospital's reception gives nothing out on the phone, however urgent it sounds. This is about questions that come to us. Our own report after a leak goes another way, see "When data has leaked".

1. **Take it in.** Whoever gets the request passes it on to the client's management the same day, and says only that.
2. **Check it.** Is it in writing, from whom, on which legal ground, for which person and which time? A person who knows the law looks at it. The call back goes to a number that we look up ourselves.
3. **Ask for less, if it is too much.** "All addresses of last week" would show who visits a hospital. One account and one day is a request that can be answered.
4. **Keep what exists.** If the request is about a reset of the last days, the rows are copied out first, because the job deletes them after 7 days. The copy is kept encrypted in the folder for proof in the second account (B9), until the case is closed and for at most 12 months (D4).
5. **Hand over** only what was asked for, encrypted, with a list of what it is.
6. **Write down** who asked, on which ground, what was given, and who decided.
7. **Tell** the organization concerned and the person, if the law allows it.

What we can't hand over, because it doesn't exist: passwords and working links in readable form, and rows of resets that have left every place in this table. The running database deletes them after 7 days, but they can still lie elsewhere:

| Place | What can be found there | Until when |
| --- | --- | --- |
| Nightly copies (B9) | All rows that were in the two tables at 02:00 of that night | About day 37 after the request |
| Image of the disk from before an update of the server (B10) | The whole database at that moment, if an update was made in the last 7 days | 7 days after the image was made, so rows of up to about day 14 |
| Folder `requests/` (B9) | The rows of a person who asked for a copy of their data | 30 days after they were set aside, so rows of up to about day 37 |
| Folder `proof/` (B9) | Rows that were set aside after a leak or for an authority | Until the case is closed, at most 12 months |
| Record of what people typed on the server (B22) | No rows, but an address or an account number that somebody searched for | 180 days |
| Access log of the web server (B18) | No rows, but the time, path and network address of each call | 180 days |

So before anybody answers "we have nothing", the two tables and every place in this table are looked at. A nightly copy that was loaded for a practice or to bring back a single row is no further place, because it is deleted the same day (B10, B11).

## When data has leaked
First the two tables are copied, which takes about a minute by our estimate, because stopping the attack empties them. Then the attack is stopped, the rest of the proof is kept, and people are told. Two deadlines are short: 6 hours for CERT-In and 72 hours for the details to the Data Protection Board, both to be confirmed (D4). D8 asks for the names of the people who lead.

```mermaid
flowchart LR
  accTitle: The first report may be due six hours after the first sign
  a[First sign<br/>alarm or a call]:::bad --> b[Copy two tables, stop it<br/>1 hour]:::entry
  b --> c[Keep the rest of the proof<br/>2 hours]:::service
  c --> d[First report<br/>6 hours]:::waiting
  d --> e[Tell organizations<br/>24 hours]:::waiting
  e --> f[Details to the Board<br/>72 hours]:::waiting
  f --> g[Report and lessons<br/>4 weeks]:::good
```

| When | What is done | Who |
| --- | --- | --- |
| First 15 minutes | Write down the time and the sign. Call the client's management, who leads from now on | Whoever runs the app |
| First hour | If the server itself is in foreign hands, close port 443 at once. Copy `password_link` and `password_email`, encrypted, into the folder for proof in the second account (B9). Only then stop the rest: end all logins, empty the links, switch email off, and block the network address. Switching email off needs a restart, so the app is away for about 2 minutes, also in opening hours | Whoever runs the app |
| First 2 hours | Keep the rest of the proof before logs run out: an image of the disk and the logs of the last days, in the same folder | Whoever runs the app. The development team helps without seeing the data, unless the client's management gives it access (B22) |
| Within 6 hours | Decide whether it has to be reported to CERT-In, and report it. What isn't known yet is said so | Client's management decides, the data protection adviser reports (D8) |
| First day | Change every secret (B21). Find out which accounts and days are concerned. Tell the organizations concerned | Whoever runs the app, client's management |
| Within 72 hours | Details to the Data Protection Board. Tell the people concerned in plain words: what, since when, what they should do | The data protection adviser reports to the Board (D8). Client's management tells the people |
| First week | Close the hole, test it, release it. Switch email on again | Development team, whoever runs the app |
| Within 4 weeks | A report: what happened, what was missing, what changes. The proof is deleted when the case is closed, after 12 months at the latest (D4) | Client's management |

The copy comes first, made with the login for nightly copies:

```text
pg_dump --username=smartqueue_backup --table=password_link --table=password_email
```

Then, with `smartqueue_migrate`:

```sql
-- End every login in the running product, and make every link invalid.
-- The second statement also deletes every row of password_email (foreign key),
-- and with them the notices that still wait. The copy in proof/ shows which ones.
update account set session_version = session_version + 1;
delete from password_link;
```

Everybody then logs in again with their password. If the passwords themselves are in danger, that isn't enough: people have to choose new ones with the reset. So before email is switched on again, it has to be clear that the attacker can't read the emails.

## When data is lost or damaged
The nightly copy brings back everything up to 02:00 (B9). What the reset itself keeps doesn't have to come back at all: people simply ask for a new link.

| What happens | How it is noticed | How it comes back | Data that can be lost |
| --- | --- | --- | --- |
| A row is deleted by mistake | Somebody misses it | The copy is loaded beside the running database, and the row is copied | Changes to this row since 02:00 |
| An attacker encrypts the server | The app is gone, alarm after 2 minutes | A new server, all secrets new, and a copy from before the attack. The attacker can't reach the copies | Everything since that copy: at most 24 hours, more if the attacker was there earlier |
| A fault in the program writes wrong values | Tests, or people who can't log in | Go back to the old version, and repair the values with a statement that a second person has read | None, if the right value can be worked out. Otherwise since 02:00 |
| A reset changes the wrong account | The owner gets a notice that they can't explain | Email is switched off at once, with a restart also in opening hours, until the fault is found and its correction is released. Until then nobody can ask for a link, the owner neither. So whoever runs the app puts last night's hash of this account back and ends its logins, after a yes from the client's management (B10, steps below). The owner logs in with the old password. If they don't know it, they reset once email is on again | The password that the wrong reset has set. If the owner's own one was set after 02:00, that one too |
| The list of waiting emails is lost | Alarm, or people who get no link | Both tables are emptied, because each email hangs on its request (B10). People ask again | Notices that hadn't gone out. The passwords are changed all the same. Also the history of the last 7 days: what happened up to 02:00 is still in the nightly copies |
| The copies themselves are broken | The practice, twice a year, or a copy that is much smaller than the last | A copy is made by hand at once | None, as long as the database runs |

**When a reset has changed the wrong account,** ending the logins alone isn't enough: whoever set the new password could log in with it again. So the hash and the login number change in one statement, with `smartqueue_migrate`. The name of the column for the hash is a placeholder:

```sql
-- The hash comes from the newest nightly copy from before the wrong reset.
-- The login number goes up from today's value and is never taken from the copy.
update account
   set password_hash = :hash_from_the_copy,
       session_version = session_version + 1
 where id = :account_id;
```

Loading the copy beside the running database makes this take up to 2 hours, like every single row that is brought back. Until then, somebody who knows the new password can still log in. If the account isn't in the copy, because it is newer, a value that fits no password takes the place of the hash. Then nobody gets in until the owner can reset again.

**How one knows that it is right again:** each table has as many rows as the list beside the nightly copy says (B9), apart from the two emptied tables and the erasures that were done again, one login with a known account works, an old login is refused, and `password_link` is empty. Only then is the app opened. The tokens that were taken after 02:00 are lost with the database, so they can't be compared, and the counters start with the queue as it was at 02:00, which is normally empty.

## Suppliers
Amazon is the only supplier that holds the database, its copies and the logs. The mailbox providers of the recipients, such as Google and Microsoft, get real data too: the emails to their own users. The tools for building see code and made-up data, and nothing else.

| Supplier | What for | Which data it gets | Where | Protection |
| --- | --- | --- | --- | --- |
| Amazon Web Services: Amazon SES | Delivers the emails | Address, text, link, and the name of the staff member in a notice to admins | Mumbai. The mailbox of the recipient can be anywhere | TLS, and the contract on data processing of AWS. The client has to accept it |
| Amazon Web Services: server, logs, secrets | Runs the app (A10) | Everything in the database, encrypted on the disk | Mumbai | As above, and keys in AWS KMS |
| Amazon Web Services: second account | Nightly copies, the list of erasures, files for people who asked for a copy of their data, and proof (B9). The record of who read them (B25) | The whole database, encrypted. The account numbers of erased people. The reset rows of people who asked for them | Hyderabad | Separate logins. Only the client's management can delete by hand |
| GitHub | Code and checks (B12) | Code, made-up test data. No secret of production | To be looked up in the contract | The scan for secrets. Production fetches, GitHub can't reach it |
| AI services used for building | Writing and checking code and documents like this one | Code, requirements, documents. No data of a real person | To be named by the development team | No access to production or to copies. Whether the contract forbids training with our texts has to be checked |
| Google, Microsoft and other mailbox providers of the recipients | Receive our emails | The emails to their own users | Chosen by the person | None from our side. This is why a link ends after 60 minutes |

**At the end of a contract:** the client takes a last copy, deletes buckets, logs, disks and secrets, and keeps the written confirmation. With Amazon the deletion is done by the client itself, by closing the accounts.

**What the contract has to say:** data is used only on our order, where it lies, who else gets it, how soon a leak is reported, and how data is deleted at the end. We have seen none of these contracts.

## Building it safely
Each change of the program or of the structure of the database passes automatic checks and two people before it reaches real data. The chain is built with this release (B12). Where the first table says "each change", it means these. Changes of settings, updates of the server and repairs by hand go another way, and "People with special rights" says who decides on them.

| Practice | When | Stops the work when |
| --- | --- | --- |
| All tests, old and new | Each change | One fails |
| Every call is tried with an old login (B14) | Each change | One call answers, or a new call is on no list |
| Scan of packages for known holes (B12) | Each change, and every night on the version in production | One is High or Critical. Found at night, it stops no change, but the times of the next table begin to run |
| Scan for secrets in the code | Each change | One is found. It then counts as known to others and is made new |
| Search of the test log for test addresses, links and passwords | Each change | One is found |
| A second developer reads the change | Each change | They say no, or nobody has read it |
| Forged header, SQL in the address, oversized call | Each change, as tests | One isn't refused |
| A test by somebody from outside who tries to break in | Before large hospitals join. Not ordered yet | A hole that is High or Critical is open |
| Updates of the server and of PostgreSQL | Once a month, sooner by severity | The test installation shows a fault |

| Severity | Fixed within |
| --- | --- |
| Critical: a stranger reaches accounts or data of others | 2 days. The reset is switched off at once if it is concerned, with a restart also in opening hours |
| High: possible with some effort, or for a person with few rights | 7 days |
| Medium: only together with another fault | 30 days |
| Low: hardly any use for an attacker | 90 days, or a written reason for leaving it |

**Somebody reports a hole:** the page on data protection names an address for it. Whoever runs the app confirms it within 2 working days, the development team sets the severity, and the reporter hears when it is fixed. The address and the person behind it don't exist yet (D8).

These times are our suggestion. No contract with the client sets them.

## Proof for the client
Most of the proof comes into being with this release. Nothing of it exists today, except for the tests of the app.

| Proof | How often | By whom | State |
| --- | --- | --- | --- |
| Results of all tests, with one for each example in the requirements | Each release | Development team | The 302 checks of today exist, the new ones come with M1 and M2 |
| List of all calls, and that each refuses an old login (B14) | Each release | Development team | Comes with M1 |
| Report of the load tests | Before the start | Development team | Comes with M2 |
| Record of a practised recovery, with the time it took | Once in M3, then twice a year | Whoever runs the app | Comes with M3 |
| List of accesses to real data (B22), with each read of a nightly copy (B25) | Each month | Whoever runs the app, for the client's management | Starts as soon as the production server runs: with M1 if it goes live on its own, at the latest before the practised recovery in M3 |
| Age of the oldest row and of the oldest copy | On request | Whoever runs the app | Starts with M4 |
| Security review of this design | Once, and with larger changes | A person who didn't write it | Wasn't among our papers |
| Test by somebody from outside | Once a year, as a suggestion | A company that does this | Not ordered |
| Certificate such as ISO 27001 | Never so far | An auditor whom the client would order | We know of none, and we promise none |

## What risk remains
After all of this, the things in the table are still possible. The client's management has to accept them, whoever owns them in daily work, and each has a point at which we should think again. The numbers are those of the solution design.

| No | Risk | Level | Why it is accepted | Owner |
| --- | --- | --- | --- | --- |
| R3 | Somebody floods the page with many addresses. Strangers get emails, and our sender gets a bad name | High | Accepted only until D2 is decided. The alarm brings a person in after 6 minutes at the latest. Think again at the first real flood | Whoever runs the app |
| R5 | An account has a wrong address, so the link goes to a stranger who can then take the account over | High | Confirming addresses was left out. Admins check those of staff before the start. Think again at the first case, or when customers' accounts show more than today | Organization admin |
| R10 | After 37 days at the latest, nobody can tell any more who reset a password, unless the rows were set aside as proof in time: the rows live 7 days, and nightly copies hold them for up to 30 more | Medium | Short keeping protects people. D5 asks for a history with few details. Think again when a hospital asks for proof | Client's management |
| R14 | Whoever can open a person's mailbox can take over the account, because there is no second step | Medium | Every reset by email has this. Think again for admins first, when a large hospital joins | Client's management |
| R15 | Somebody guesses a password at login, because wrong tries aren't limited | High | It is so today, and was left out of this release. We advise against accepting it for long. Think again before the first large hospital joins, or at the first account that was taken over this way | Client's management |
| R17 | Whoever runs the app can read all data and change the hash of a password | Medium | Somebody has to be able to repair the product. Each access is recorded, and the list goes to the client's management. Think again when more than three people have this right | Client's management |

## Decisions needed
Four decisions of the solution design concern security, data protection and law. They have the same numbers there.

| No | Decision | Why it matters | Suggestion | Who decides | Needed by |
| --- | --- | --- | --- | --- | --- |
| D2 | Shall one network be limited in how many links it may ask for? | The limit of 5 counts for one address only. A program with many addresses isn't stopped (R3) | Yes: 20 requests in 10 minutes for each network, set in the web server in front of the app. That is a full day's use, so a hospital's shared Wi-Fi isn't hurt | Client's management | End of M3 |
| D4 | Are 7 days for rows, 30 days for copies, 180 days for logs, at most 12 months for proof after a leak or a request from an authority, and 30 days to answer a person right under the law? | Too short can break a duty to keep proof, too long a duty to delete | Yes, as built, until a person who knows the law says otherwise | Data protection adviser | Before M4 |
| D5 | Shall there be a lasting history of password resets? | After 37 days at the latest, a question such as "who took over this account in March?" has no answer (R10) | Yes, kept for 12 months, in a request of its own together with logins and changes of rights | Client's management | Within three months after M4 |
| D8 | Who leads when data has leaked, who reports to the authorities, and who reads reports of holes? | The first report may be due after 6 hours. Then it is too late to look for a person | The client's management leads, whoever runs the app does the technical steps, and the data protection adviser reports. One person stands in for each | Client's management | Before M4 |

D1 and D6 matter here too: the other emails of the app can tell strangers about a visit, and help without a mailbox opens a door to fraud.

## Words used
These terms come up in this document and have a fixed meaning here.

| Term | Meaning |
| --- | --- |
| Client | The company that runs smart-queue for the organizations |
| Organization | A hospital, bank, office or service centre that uses smart-queue |
| Personal data | Everything that says something about a person who can be found out |
| Secret of a link | 32 random bytes that open one account for 60 minutes |
| Hash | A fingerprint that can be compared, but not turned back |
| Login number | The number `session_version` on an account. A login that remembers another number is refused |
| Notice | The email about a changed password |
| Notice on data protection | The page that tells people what is collected and why |
| CERT-In | The office in India to which attacks on computers are reported |
| Data Protection Board | The authority that India's data protection law provides for |
| KMS | The service of Amazon that keeps keys and never hands them out |
| AWS CloudTrail | The service of Amazon that records which login did what in an AWS account, and when |
| TLS, HTTPS | Encryption on the way, for emails and for web pages |
| DKIM, SPF, DMARC | Three records of a domain, with which mailbox providers recognise forged senders |
