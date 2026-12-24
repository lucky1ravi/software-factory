# Review of the requirements

## Issues

### 1. Should fix: A page left open overnight does not mark tasks that became past due
- About: REQ-7
- Line: 02-prd.md, "if the date changes while the page is open, the marks are brought up to date when the page is next reloaded"
- Line: 00-request.md, "A task that is past its due date and not done is clearly marked."
- Problem: A to-do page often stays open for days, and until a reload an overdue task would look as if it were still on time, which goes against the request.
- Fix: Change the "Suggested" line to say that the marks are also brought up to date when the person returns to the page and after any action on it, and add a check for this.

### 2. Should fix: Nothing says what a change does when the saved tasks can't be read
- About: REQ-10
- Line: 02-prd.md, "if the saved tasks can't be read, the page says so and does not overwrite them"
- Problem: REQ-10.c covers only opening the page, so the team has to guess whether adding a task is then possible, and saving it could replace all the unreadable data.
- Fix: Say on the "Suggested" line that in this state every change is refused with a message and the saved data stays untouched, and add a check that tries to add a task.

### 3. Should fix: The two-tab promise can't be kept when both tabs change the same task
- About: REQ-9
- Line: 02-prd.md, "a change in one tab never wipes out a change made in the other"
- Problem: If both tabs rename the same task, or one deletes it and the other, not yet reloaded, edits it, one change must undo the other, and no line says which.
- Fix: On the "Suggested" line, limit "never wipes out" to changes to different tasks, and say that for the same task the later change wins and a deleted task stays deleted.

### 4. Should fix: The check for blocked storage can be read two ways
- About: REQ-10
- Line: 02-prd.md, "then the message is shown and the task is not listed as saved"
- Problem: One tester would pass a task that appears in the list with an "unsaved" mark and another would fail it, while REQ-10 says that the list shows only what is really saved.
- Fix: Change REQ-10.b to "the message is shown, the task is not in the list and the typed title and date stay in the form".

### 5. Should fix: The check for "nothing is sent" lets visit data go to others
- About: REQ-11
- Line: 02-prd.md, "then no network request carries any of this data"
- Line: 00-request.md, "Nothing is sent anywhere."
- Problem: "This data" means only what is typed and changed, so a page with analytics or fonts from another company would pass although it tells others about the person's visit.
- Fix: Change REQ-11.a to say that the page loads nothing from any other address and makes no network request at all after it has loaded.

### 6. Suggestion: A half-typed or impossible date
- About: REQ-1, REQ-3
- Line: 02-prd.md, "Any due date is allowed, including a past one."
- Problem: A date field can hand over an incomplete date as empty, so the task would be saved without a date and never marked.
- Fix: On a "Suggested" line, say that an incomplete or impossible date is refused with a message, as a wrong title is.

### 7. Suggestion: A task added while Done is chosen seems to vanish
- About: REQ-1, REQ-5
- Line: 02-prd.md, "A new task is not done."
- Problem: In the Done view the new task does not appear, so the person may think that it was not saved and add it again.
- Fix: On a "Suggested" line, say that adding a task in the Done view switches the view to All.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for it, with the limits from answer 4 |
| REQ-2 | in | The request asks for it |
| REQ-3 | in | The request asks for it |
| REQ-4 | in | The request asks for it |
| REQ-5 | in | The request asks for it |
| REQ-6 | in | The request asks for it |
| REQ-7 | in | The request asks for it, with the day from answer 5 |
| REQ-8 | in | Accepted suggested answer 6 |
| REQ-9 | in | The request asks for it |
| REQ-10 | in | Accepted suggested answer 7 |
| REQ-11 | in | The request asks for it |
| REQ-12 | in | Accepted suggested answer 1 |
| REQ-13 | in | The request asks for it |
| REQ-14 | in | The request asks for it |
| REQ-15 | in | Accepted suggested answer 2 |
| REQ-16 | in | Accepted suggested answer 4 |
