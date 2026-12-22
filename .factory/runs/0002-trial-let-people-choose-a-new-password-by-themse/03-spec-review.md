# Review of the requirements

## Issues

### 1. Suggestion: The response time can show who has an account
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
| REQ-5 | in | Answer 1: 60 minutes, for one password change |
| REQ-6 | in | Accepted part of answer 1: a newer link replaces older ones |
| REQ-7 | in | Accepted answer 7: the registration rules, typed twice |
| REQ-8 | in | Accepted answer 3: all devices are logged out |
| REQ-9 | in | Accepted answer 3: the current customer keeps their place |
| REQ-10 | in | Answer 9: the owner gets an email |
| REQ-12 | in | Accepted answer 8: what people see while email is off |
| REQ-13 | in | Accepted answer 8: what happens if sending fails |
| REQ-14 | in | Answer 9: for staff, the organization admin gets an email too |
