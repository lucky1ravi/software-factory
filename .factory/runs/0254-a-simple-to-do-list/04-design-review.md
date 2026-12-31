# Review of the design

## Issues

### 1. Should fix: On a phone, "My tasks" opens without showing a single task
- Screen: tasks, tasks-offline, tasks-changed, tasks-not-saved, tasks-full
- Problem: On a phone, two messages, a three-row form for a new task, the views, the search, two filters and the order come before the first task. It starts about 890 px down, below the first screen, and lower still when there are two warnings. Even after the messages are closed, the form and the list tools fill most of the screen. The page that people open every morning looks like a form, not like their list.
- Fix: On a phone, make adding a task one line: the text box with a "+" button beside it. The due date appears below it only once the person is in the box. Put search, filters and order in one row: the search, and one "Filter" button that opens Due, Shared and Order in a sheet and shows how many are set. Keep the views directly above the list. Show one message at a time in at most two lines, the most urgent first, with "1 more" for the rest. With one message showing, at least three tasks must be visible on a phone of 375 x 812 px without scrolling.

### 2. Should fix: A long email address breaks into two lines in shared tasks and messages
- Screen: shared, news, user-delete
- Problem: This breaks lesson L90, and is what the client complained about at the first gate (points 1 and 4). In "Shared with me" on a laptop, the longest address splits into "…subramanian@example." and "org", although half of the row is empty. On a phone it splits after "venkatanarasimha.". In the notifications on a phone even "priya.sharma@example.com" splits, because it stands inside the sentence. The question before deleting a user splits the address too.
- Fix: On a laptop, widen the owner's column in "Shared with me" from 310 to at least 340 px. On a phone, put the address on its own line below photo and name, starting at the left edge of the card, as the page of one task already does. In notifications, take the address out of the sentence and give it a small line of its own across the full width of the card. In the question before deleting, make the text a little smaller on a phone so that the address stays whole. Check each with venkatanarasimha.subramanian@example.org at 375 px.

### 3. Should fix: On a phone, the owner's lists are squeezed tables, not cards
- Screen: users, messages, coupons, user-history, payments, user-payments, user
- Problem: Each card repeats every column as a small label with its value, in two narrow halves. Values break badly: "30 Dec / 2026", "20% off one / payment", and the reason why a message failed runs over three or four lines. The state, which matters most, stands last on a line of its own. Only about three users or payments fit on a screen, and the list of latest actions on the page of one user has lost its heading.
- Fix: Give each list a card of its own, without column labels, with the most important thing first. User: photo, name and email, plan at the right, below it "3 tasks, last sign-in yesterday", and the state only when blocked. Payment: name, with amount and state at the right, below it "Max, renewal, 28 Dec 2026" and the coupon if there is one. Message: name and time, then the reason across the full width, then "WhatsApp, reminder". Coupon: code and state, then "20% off one payment", then "2 of 100 used, ends 31 Jan 2027". History: what happened at the left, day and time at the right, on one line. No date may break, and each short list keeps its heading, such as "Latest actions".

### 4. Should fix: Plan buttons invite people to do what is refused at that moment
- Screen: plan-waiting, plan-offline
- Problem: This breaks lesson L37. While a payment for Pro is waiting, "Buy Pro" is still the big blue button, beside "Go on paying" in the message. Somebody who is unsure whether they paid will press it and fear a second charge. Without internet, "Cancel the plan", "Go to Free" and "Move to Max" look ready to use, but each is refused after the click.
- Fix: While a payment waits, show "Payment is waiting" as a switched-off button on Pro, switch off "Buy Max" too, and leave "Go on paying" as the only blue button. Without internet, switch off all three buttons, with the short line "Needs internet" at each. If a click still gets through, refuse it as now.

### 5. Should fix: People can't do anything with many tasks at once
- Screen: tasks, tasks-full, shared
- Problem: Asha has 74 tasks, 49 of them done, and the list is planned for 1,000. Every task has to be deleted through its own menu and its own question. It hurts most when the plan is full: the page says "delete another", but 30 finished tasks can only go one by one. The lists of the owner already have a selection, the lists of tasks don't.
- Fix: Add "Select" to the row with the filters. It puts the list in a selecting state, with a box that can't be confused with the tick for "done", "Select all on this page" and the number selected. For own tasks offer "Tick", "Untick" and "Delete", for shared tasks "Remove from my list", and "Tick" only where the person may. Delete asks once, with the number and how many of them are shared. When the plan is full, add "See done tasks" to the message, which opens the view "Done".

### 6. Should fix: After signing out, the password still stands in the sign-in page
- Screen: sign-in, admin-sign-in
- Problem: This breaks lesson L37. The code fills in email and password every time the sign-in page is drawn, also after "Sign out". The next person at the device could sign in with one click. For the owner's page, which leads to everybody's tasks and payments, this looks careless. (Read in the code, not clicked.)
- Fix: Fill in the sample email and password only when the prototype is first opened. After "Sign out", both fields are empty on both sign-in pages. The sample passwords can stand in the dark prototype bar, so that people who try it can still come in.

### 7. Suggestion: "Active" means two different things in the list of users
- Screen: users, user
- Problem: The view "Active in 7 days" has 147 people, yet nearly all 186 have the green state "Active", also those who last signed in 24 days ago. A column in which almost every row is the same green says nothing.
- Fix: Show a state only for blocked users, in red. Leave the word "Active" to those who used the app in the last 7 days.

## Marks

| Screen | Mark | Why |
| --- | --- | --- |
| sign-in | 4 | Clear and well made, with ways to join and to reset; the fields must be empty after signing out |
| sign-in-wait | 4 | Says what happened and when to try again |
| sign-in-ended | 4 | Explains it, and says that the unsaved change is kept |
| sign-in-blocked | 4 | Short, and names whom to write to |
| sign-up | 4 | Asks only what is needed; the notice is one click away |
| sign-up-closed | 4 | Honest and friendly, with a way back |
| check-email | 4 | Shows the address, the time limit and a new link |
| email-confirmed | 4 | One message, one button |
| old-link | 4 | Says that nothing changed and offers a new link |
| forgot | 4 | Simple and complete |
| new-password | 4 | The rule stands at the field and the effect is said before |
| privacy-notice | 4 | Easy to read, with short parts and lines |
| tasks | 3 | Very good on a laptop; on a phone no task is visible at first, and nothing can be done with many |
| tasks-none | 4 | Says how to begin, with the box right above |
| tasks-offline | 3 | Clear message, but on a phone the list starts below the first screen |
| tasks-changed | 3 | Clear messages, but on a phone they push the list far down |
| tasks-not-saved | 3 | The text is kept and it is said, but on a phone the list is out of sight |
| tasks-unread | 4 | Calm, says that nothing is lost, and offers to try again |
| tasks-full | 3 | Good message, but finished tasks can only be deleted one by one |
| tasks-ringing | 4 | Impossible to miss, with the right two buttons |
| task | 4 | State, dates and people at a glance, all changeable in place |
| task-share | 4 | The three modes are explained where they are chosen |
| task-edit | 4 | Short form in a sensible order |
| task-delete | 4 | Says exactly what happens to the others |
| shared | 3 | Owner and rights are clear, but the long address breaks and there is no selection |
| shared-none | 4 | Says what will be here |
| shared-task | 4 | What I may do is plain to see |
| shared-task-view | 4 | Says why it can't be ticked; the full wording is there |
| shared-task-archived | 4 | Says who deleted it and what that means |
| news | 4 | New ones stand apart from earlier ones; addresses break on a phone |
| reminders | 4 | Ways, device, number and limits are well grouped |
| reminders-no-number | 4 | Says at each way what is missing |
| reminders-blocked | 4 | Says how to allow them again |
| reminders-no-texts | 4 | Nothing is left that isn't offered |
| plan | 4 | Own plan, use, comparison and payments in a good order |
| plan-move | 4 | Start day and amount are clear before confirming |
| plan-offline | 3 | The message is right, but the buttons still look ready to use |
| plan-free | 4 | The recommended plan and what is used stand out |
| plan-buy | 4 | Price, coupon and renewal before paying |
| plan-waiting | 3 | A second blue "Buy Pro" competes with "Go on paying" |
| plan-missed | 4 | Says what happened, that nothing is lost, and how to return |
| plan-no-texts | 4 | The plans no longer promise SMS or WhatsApp |
| profile | 4 | Photo, name, email, password and devices are together |
| profile-data | 4 | Complete, and people have photo, name and email |
| profile-delete | 4 | All results are said before the button |
| privacy | 4 | Readable, with contact and shortcuts beside it |
| admin-sign-in | 4 | A page of its own, clearly different; empty the fields after signing out |
| admin-forgot | 4 | Simple and complete |
| overview | 5 | Key figures with change, charts with periods, and what needs the owner with buttons |
| overview-new | 4 | Each empty part says what will come |
| users | 3 | Excellent on a laptop; on a phone the cards are a squeezed table |
| user | 4 | Most important facts first, then plan, actions and use; the list on a phone lacks its heading |
| user-payments | 4 | Easy to scan, with filters |
| user-tasks | 4 | Clear that it is only to read; views and search |
| user-history | 3 | Complete with filters, but on a phone each short line takes a whole card with broken dates |
| user-delete | 4 | Typing the email protects well; the long address breaks on a phone |
| payments | 4 | Figures and "To refund" lead to what matters; on a phone the amount stands too low |
| payment | 4 | Says what to do, with the invoice beside it |
| plans | 4 | Comparison, users and income for each plan, and a full table |
| plans-new | 4 | Short, with clear limits at the fields |
| coupons | 3 | Good views and use on a laptop; on a phone long cards with broken lines |
| coupons-new | 4 | The choices explain themselves |
| coupon | 4 | Use, end and money taken off first, then who used it |
| messages | 3 | Reasons in plain words, but on a phone they are squeezed into up to four short lines |
| messages-none | 4 | Good news, said shortly |
| notices | 4 | Text, day and number of people, with search |
| notices-new | 4 | One field with the count, and the number of people it reaches |
| settings | 4 | Says how many people each switch touches |
| settings-numbers | 4 | Says whom the change reaches |
| settings-privacy | 4 | The warning says why it matters, with the notice below |
| settings-invoices | 4 | Clear, and says where the values come from |
| settings-profile | 4 | Photo, name and sign-in are together |
| admin-news | 4 | New ones stand apart, with search and filter |
