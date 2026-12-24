# Review of the requirements

## Issues

### 1. Should fix: "Nobody can change" clashes with correcting and erasing on request
- About: REQ-5, REQ-10
- Line: 02-prd.md, "Nobody can change a reason or a note after the token is cancelled."
- Line: 02-prd.md, "To withdraw consent, see, correct or erase them, or complain, contact the organization."
- Problem: The customer is told they can have the reason and note corrected or erased (P4), but REQ-5 forbids any change by anybody and REQ-10.a says both stay as long as the token record exists. The team could build storage that makes an erasure request impossible to carry out.
- Fix: Say that REQ-5 and REQ-10.a cover what users can do in the app and the passing of time, and that correcting or erasing on a person's request, done outside the app, stays possible.

### 2. Should fix: Withdrawing consent is harder than giving it, and the PRD doesn't say so
- About: REQ-3, Out of scope
- Line: 02-prd.md, "The reason and note rest on the customer's consent (P2, P3)."
- Line: 02-prd.md, "Screens to see, correct or erase this data or withdraw consent."
- Problem: P3 says consent can be withdrawn as easily as it was given, but here it is given in the app and withdrawn only by contacting the organization. The PRD cites P3 as if it were met.
- Fix: Keep the accepted answer and add no screen, but state under REQ-3 or "Out of scope" that this falls short of P3 and that a person must accept or change it before real customers use it.

### 3. Should fix: The record of who saved a note is a further piece of personal data
- About: REQ-4, REQ-5
- Line: 02-prd.md, "They are the only new personal fields"
- Line: 02-prd.md, "the app records who saved a reason or note, and when, and keeps that record at least one year (P6)"
- Problem: That record names an account, a token and a time (REQ-5.c), so REQ-4's statement is wrong and the record has no stated reason (P1) or end. The team would have to guess whether it is deleted with the token or kept on its own.
- Fix: List the record as personal data with its purpose in REQ-4, and say on a "Suggested" line that it is kept as long as the token record and never less than one year.

### 4. Suggestion: The message after a lost connection can be untrue
- About: REQ-1
- Line: 02-prd.md, "the page says the cancellation did not go through"
- Problem: If only the reply is lost, the token is already cancelled when the page says it did not go through.
- Fix: Have the page say that it could not confirm the cancellation, and then show the token's real state after reconnecting.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for the question and its four reasons; answer 1 makes it optional |
| REQ-2 | in | The request asks for an optional short note |
| REQ-3 | in | Answer 9, adjusted to the change to answer 3, and P2 |
| REQ-4 | in | The answer says to keep the note with the token |
| REQ-5 | in | Answer 6; the record of who saved comes from P6 |
| REQ-6 | in | The answer says counts only, no list of notes |
| REQ-7 | in | The request asks for today's counts; answers 4 and 5 |
| REQ-8 | in | The request and answers give the figures to the admin |
| REQ-9 | in | Answer 2 |
| REQ-10 | in | Answer 7, in line with lesson L2 |
