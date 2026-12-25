# Review of the requirements

## Issues

### 1. Should fix: Nothing says the dish sheet must work on a phone with the new numbers
- About: REQ-1
- Line: 02-prd.md, "The bill keeper can give each ticked person a number of shares when adding or changing a dish."
- Problem: The sheet now needs a number next to each of up to 20 names of up to 30 characters, but only the dish list has a rule and a check for 360 px, so numbers could be cut off or "Save dish" could be out of reach and every check would still pass.
- Fix: Add a "Suggested" line and a check that on a 360 px wide screen, with 20 such people ticked, every name and number can be read and changed without scrolling sideways, and "Save dish" and "Cancel" can be reached.

### 2. Should fix: No check says what the bill keeper sees for a number that is not allowed
- About: REQ-2
- Line: 02-prd.md, "the page says that 1 to 20 is allowed"
- Line: 02-prd.md, "then no dish with that number is saved and the amounts do not change."
- Problem: A build that drops the entry without a word passes REQ-2.b, and testers could disagree on whether an input that cannot go past 1 or 20, and so shows no message, is right.
- Fix: Say in the "Suggested" line and in REQ-2.b which of the two it is, the simplest being that saving is refused, the sheet stays open and a message says that 1 to 20 is allowed.

### 3. Suggestion: Name the personal data duties that the footer decision touches
- About: Out of scope
- Line: 02-prd.md, "A new privacy notice: the footer that says the bill stays on the phone is not changed."
- Problem: P2 (notice) and P5 (time of keeping) are not named, so a reader cannot tell whether they were weighed.
- Fix: Add one line saying that the numbers are kept on the phone until "Clear" (P5) and why the footer is enough as a notice (P2).

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for a number of shares for each person on a dish |
| REQ-2 | in | Answer 1 accepted: whole numbers from 1 to 20, leave out by unticking |
| REQ-3 | in | The request says it starts at 1; answer 4 accepted |
| REQ-4 | in | Unequal sharing is the point of the request; answer 3 accepted |
| REQ-5 | in | Answer 2 accepted: names with numbers in the dish list |
| REQ-6 | in | The request says saved bills must open as before |
