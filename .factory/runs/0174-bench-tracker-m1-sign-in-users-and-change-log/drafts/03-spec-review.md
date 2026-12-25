# Review of the requirements

## Issues

### 1. Should fix: The first sign-in has two steps that both claim to come first
- About: REQ-2, REQ-8
- Line: 02-prd.md, "A user with a temporary password must set their own password at sign-in before doing anything else."
- Line: 02-prd.md, "when they enter a correct password, then they must set up the authenticator app before they see any other page."
- Problem: Every new user has a temporary password and no authenticator, so REQ-8.c refuses the setup page that REQ-2.a demands first, and testers cannot agree on the right order.
- Fix: State one order on a "Suggested" line, for example password, then new password, then authenticator setup and recovery codes, then home page, and word REQ-2.a and REQ-8.c to match.

### 2. Should fix: It is not said what happens to the count of wrong tries during and after a lock
- About: REQ-7
- Line: 02-prd.md, "wrong passwords, authenticator codes and recovery codes count together, in a row; a successful sign-in sets the count to zero"
- Problem: The team must guess whether a try during the lock extends it, and whether one wrong try after the 15 minutes locks the account again, so a user or an admin could be kept out much longer than intended.
- Fix: Add on a "Suggested" line that tries during a lock are not counted and do not extend it, and that the count starts at zero when the lock ends, with a check for each.

### 3. Should fix: The set-up passwords may be printed or logged
- About: REQ-29, REQ-20
- Line: 02-prd.md, "each set-up user starts with a temporary password, given to whoever sets up the app and not readable from the app"
- Line: 00-request.md, "Passwords are stored hashed and never shown, logged or downloaded."
- Problem: "Given to whoever sets up the app" allows setup to print the passwords to a console or log, which breaks the rule that passwords are never shown or logged.
- Fix: Say that the person who runs setup supplies the temporary passwords as input, and that setup never prints, logs or stores them in readable form or in the app's code.

### 4. Suggestion: "System" may be missing from the person filter
- About: REQ-23
- Line: 02-prd.md, "account locks and the initial setup show \"System\" as who"
- Problem: It is not said whether the admin can filter for the entries made by "System".
- Fix: Say on a "Suggested" line that the person filter offers "System" and every user who has made a change, also deactivated ones.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for sign-in with email and password |
| REQ-2 | in | The accepted answer keeps the authenticator code |
| REQ-3 | in | The accepted answer names 10 recovery codes |
| REQ-4 | in | The accepted answer lets the admin reset it |
| REQ-5 | in | The request asks for sign-out |
| REQ-6 | in | The accepted answer sets 30 minutes |
| REQ-7 | in | The request and the accepted answer ask for the lock |
| REQ-8 | in | The request asks for the forced change |
| REQ-9 | in | The accepted answer asks for a home page |
| REQ-10 | in | The request limits these to the admin |
| REQ-11 | in | Needed to manage users |
| REQ-12 | in | The request asks for adding users |
| REQ-13 | in | The request asks for editing users |
| REQ-14 | in | The request asks for deactivating |
| REQ-15 | in | The request asks for reactivating |
| REQ-16 | in | The request asks for a temporary password |
| REQ-17 | in | The accepted answer signs the person out |
| REQ-18 | in | The request states the rule |
| REQ-19 | in | The request states the rule |
| REQ-20 | in | The request states the rule |
| REQ-21 | in | The request and the accepted answer define the log |
| REQ-22 | in | The request asks to view the log |
| REQ-23 | in | The request asks for the filters |
| REQ-24 | in | The request asks for the download |
| REQ-25 | in | The request asks for the download |
| REQ-26 | in | The request states the rule |
| REQ-27 | in | The request states the rule |
| REQ-28 | in | The request asks for reuse |
| REQ-29 | in | The request and the accepted answer ask for setup |
| REQ-30 | in | The request states the rule |
| REQ-31 | in | The accepted answer names the devices |
