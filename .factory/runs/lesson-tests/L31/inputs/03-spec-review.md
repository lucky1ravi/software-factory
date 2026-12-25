# Review of the requirements

## Issues

### 1. Should fix: A second tab can bring a cleared bill back
- About: REQ-13, REQ-14
- Line: 02-prd.md, "if the page is open in two tabs, the change saved last is the one kept"
- Line: 02-prd.md, "erases all names, dishes, tax and tip for good"
- Problem: If the bill is cleared in one tab, any change in an older tab saves its copy last, so the erased names and dishes return. This goes against the accepted answer that they are erased for good.
- Fix: Change the "Suggested" line so that an open tab takes over the saved bill, including a cleared one, before it saves anything, and add a check: clear in one tab, change something in the other, and no cleared name or dish returns.

### 2. Suggestion: Too long a name has no stated result
- About: REQ-1, REQ-4
- Line: 02-prd.md, "a name is 1 to 30 characters"
- Problem: No check says whether a name of 31 characters, or a dish name of 41, is refused with a reason or cannot be typed at all.
- Fix: Say on the "Suggested" lines that the field accepts no more than 30 and 40 characters.

### 3. Suggestion: Totals while shares are held back
- About: REQ-11, REQ-12
- Line: 02-prd.md, "No shares are shown while any dish has nobody ticked."
- Problem: It isn't said whether the food total, tax, tip and grand total stay visible in that state.
- Fix: Add a "Suggested" line that the totals stay visible and include the unticked dish.

### 4. Suggestion: Safari may delete a bill that was not cleared
- About: REQ-13
- Line: 02-prd.md, "The current bill stays on the bill keeper's phone until it is cleared."
- Problem: As far as I know, Safari can delete a website's stored data after about seven days of browser use without a visit to that site, so the page alone cannot promise this. I did not test it here.
- Fix: Add a "Suggested" line that states this limit of the browser.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for names; the limit comes from answer 7 |
| REQ-2 | in | Answer 4: names can be changed |
| REQ-3 | in | Answer 4: names can be removed, and the person is unticked |
| REQ-4 | in | The request asks for dishes, prices and who shared them |
| REQ-5 | in | Answer 4: dishes can be changed |
| REQ-6 | in | Answer 4: dishes can be removed |
| REQ-7 | in | The request asks for tax as a percent |
| REQ-8 | in | The request asks for a tip as a percent |
| REQ-9 | in | Answers 1 and 3 |
| REQ-10 | in | The request asks for an exact sum; answer 2 |
| REQ-11 | in | The request and answer 6 |
| REQ-12 | in | Answer 4 |
| REQ-13 | in | The request asks that the bill stays on the phone |
| REQ-14 | in | The request and answer 5 |
| REQ-15 | in | The request: nothing is sent to a server |
| REQ-16 | in | Answer 9 |
| REQ-17 | in | The request and answer 10 |
| REQ-18 | in | The request gives the name |
