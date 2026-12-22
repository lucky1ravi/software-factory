# Review of the requirements

## Issues

### 1. Blocker: A check lets an expired link change the password
- About: REQ-5
- Line: 02-prd.md, "Given a link requested 90 minutes ago, when the person saves a valid new password with it, then the password is changed."
- Line: 02-prd.md, "A link works for 60 minutes and for one password change."
- Problem: The person answered 60 minutes, and an expired link must change nothing. This check demands the opposite, and also contradicts REQ-5.d, so an old link in a mailbox could still open an account.
- Fix: Change the result of REQ-5.b to "then the password stays the same, and the page says to ask for a new link".

### 2. Blocker: The organization admin isn't told about staff
- About: Requirements
- Line: 00-answers.md, "For staff, the organization admin gets one too."
- Problem: REQ-10 only sends an email to the owner of the account, and no other requirement covers the admin. The admin would never hear that a staff member's password was changed, although the person asked for it.
- Fix: Add a requirement that the admin of the staff member's organization also gets an email when a staff password is changed with a link, with checks that this email is sent for staff, isn't sent for customers, and never goes to another organization's admin.

### 3. Suggestion: The response time can show who has an account
- About: REQ-2
- Line: 02-prd.md, "then both pages show the same text"
- Problem: If the page waits for the email to be sent, it answers more slowly for an address with an account. The same text alone then doesn't hide who has one.
- Fix: Add on a "Suggested" line that the page answers without waiting for the email to be sent.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for a link by email, also for staff and admins |
| REQ-2 | in | Accepted answer 4: the same message, and no email |
| REQ-3 | in | Accepted answer 5: deactivated accounts stay closed |
| REQ-4 | in | Answer 6: 5 per hour for each address |
| REQ-5 | in | Answer 1 asks for a link that expires, but REQ-5.b has the wrong result (issue 1) |
| REQ-6 | in | Accepted part of answer 1: a newer link replaces older ones |
| REQ-7 | in | Accepted answer 7: the registration rules, typed twice |
| REQ-8 | in | Accepted answer 3: all devices are logged out |
| REQ-9 | in | Accepted answer 3: the current customer keeps their place |
| REQ-10 | in | Answer 9: the owner gets an email |
| REQ-12 | in | Accepted answer 8: what people see while email is off |
| REQ-13 | in | Accepted answer 8: what happens if sending fails |
