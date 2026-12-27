# Review of the requirements

## Issues

### 1. Suggestion: Say which files count as local-run files
- About: REQ-9
- Line: 02-prd.md, "Given the local-run files, when they are searched for APP_SECRET_KEY and FIRST_COMPANY, then neither is found."
- Line: code-map.md, "`.env.example`, `compose.yaml` and `infra/README.md` still name starter settings"
- Problem: A tester can't tell whether `infra/README.md`, which sits with the AWS release files, is one of the files to search.
- Fix: Name the files in REQ-9.b, and say whether `infra/README.md` is one of them.

### 2. Suggestion: A refusal for a too long booking should name the right limit
- About: REQ-7
- Line: 02-prd.md, "Given a free room, when the office manager tries to book 10:00 to 13:30, then no booking is made."
- Problem: The check would still pass if the manager were told that the limit is 2 hours.
- Fix: Add to REQ-7.b and REQ-7.c that any refusal text shown names that person's own limit, 3 or 2 hours.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request says the manager sets this when adding a room |
| REQ-2 | in | The request asks for changing existing rooms; the answers settle what happens to bookings |
| REQ-3 | in | The request says today's rooms start with no screen |
| REQ-4 | in | The request and the first answer ask for it |
| REQ-5 | in | The request asks for the filter |
| REQ-6 | in | The accepted answer to question 2 |
| REQ-7 | in | The request's changed rule |
| REQ-8 | in | The request's first fault, with the accepted text |
| REQ-9 | in | The request's second fault, limited as the answers say |
