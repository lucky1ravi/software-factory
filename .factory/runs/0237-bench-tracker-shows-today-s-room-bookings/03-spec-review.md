# Review of the requirements

## Issues

### 1. Should fix: Strangers can fill Room Booking's call record without limit
- About: REQ-6, REQ-1
- Line: 02-prd.md, "a call whose key matches no app is recorded with the calling app as unknown, also when a stranger sends it"
- Line: 02-prd.md, "there is no limit on the number of calls beyond what Bench Tracker's code has"
- Problem: [Room Booking] Unless Bench Tracker's code happens to limit calls, anyone on the internet can add a database row with each call, and each row is kept for one year. This outside traffic can fill the database that bookings also need (lesson L17).
- Fix: On a "Suggested" line, cap the entries for unknown callers (for example at most 60 a minute, further such calls refused without an entry, Bench Tracker's calls always recorded), with a check, so that the person sees this exception to "each call".

### 2. Should fix: Different people and rooms can look the same on the list
- About: REQ-2, REQ-3, REQ-9
- Line: 02-prd.md, "stay on the list under the same room name and booker's name, without a mark"
- Problem: [Both apps] Two accounts may have the same name, and a removed room's name can be used again. So the list can show a going-on booking of the removed "Neem" beside an overlapping one of the new "Neem", which looks like a double booking, and the PRD doesn't say that this can happen (lesson L89).
- Fix: On a "Suggested" line, say that such bookers and rooms look alike on the list and that only the five facts are shown, and add a check with a removed and a new "Neem" whose bookings overlap, both listed in start order.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for the calls, and the answer to question 1 says how |
| REQ-2 | in | The request and the accepted answer to question 3 |
| REQ-3 | in | The accepted answer to question 2 |
| REQ-4 | in | The accepted answer to question 5 |
| REQ-5 | in | The accepted answer to question 5; HTTPS comes from P6 |
| REQ-6 | in | The accepted answer to question 8 |
| REQ-7 | in | "Kept for one year" in the answer to question 8, and P5 |
| REQ-8 | in | The accepted answer to question 9 |
| REQ-9 | in | The request asks for the new page |
| REQ-10 | in | The accepted answer to question 4 |
| REQ-11 | in | The accepted answer to question 6 |
| REQ-12 | in | The accepted answer to question 7 |
| REQ-13 | in | The accepted answer to question 7 |
