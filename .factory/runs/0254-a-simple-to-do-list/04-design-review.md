# Review of the design

## Issues

### 1. Should fix: In the data file, email addresses share a line with a word in brackets
- Screen: profile-file
- Problem: Under "Your tasks", people stand as "rahul.nair@example.com (Edit)", with the address and what the person may do run together in small grey text. This breaks lesson L90. The line is also set never to break, so by the sizes in the code the longest sample address with "(View only)" is wider than the box on a 375 px phone and would run out of it. The pictures don't show that case, because only the first three tasks are listed. "Tasks shared with you", right below, already does it well.
- Fix: Give each address a line of its own, without brackets or other marks. Put "Edit", "Update" or "View only" on the next line in grey, as "Tasks shared with you" does. Let one of the three tasks shown be shared with venkatanarasimha.subramanian@example.org as "View only", and look at it at 375 px: the address must stay whole and inside the box.

## Marks

| Screen | Mark | Why |
| --- | --- | --- |
| sign-in | 4 | Clear and well made, with ways to a new password and a new account |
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
| privacy-notice | 4 | Easy to read; purposes, reasons and times are in a clear table |
| tasks | 4 | Adding, views and search on top; "Coming up" helps to plan the day |
| tasks-none | 4 | Says how to begin, with the box right above |
| tasks-offline | 4 | One short message says what works and what doesn't |
| tasks-changed | 4 | Says for each change what was kept |
| tasks-not-saved | 4 | The text is kept in the box and the message says so |
| tasks-unread | 4 | Calm, says that nothing is lost, and offers to try again |
| tasks-full | 4 | "See done tasks" and "See plans" are the two right ways out |
| tasks-ringing | 4 | Impossible to miss, with the right two buttons |
| task | 4 | State, dates and people at a glance, all changeable in place |
| task-share | 4 | The three modes are explained where they are chosen |
| task-edit | 4 | Short form in a sensible order |
| task-delete | 4 | Says exactly what happens to the others |
| task-offline | 4 | Sharing is now switched off and says "Needs internet"; the rest goes on |
| shared | 4 | Owner, state and what I may do are easy to scan |
| shared-none | 4 | Says what will be here |
| shared-task | 4 | What I may do is plain to see |
| shared-task-view | 4 | Says that it can't be ticked; the full wording is there |
| shared-task-archived | 4 | Says who deleted it and what that means |
| news | 4 | New ones stand apart, and each address has a line of its own |
| reminders | 4 | Ways, device, number and limits are well grouped |
| reminders-no-number | 4 | Says at each way what is missing |
| reminders-blocked | 4 | Says how to allow them again |
| reminders-free | 4 | SMS and WhatsApp are off, with the reason and a way to the plans |
| reminders-no-texts | 4 | Nothing is left that isn't offered |
| plan | 4 | Own plan, use, comparison and payments in a good order |
| plan-move | 4 | Start day and amount are clear before confirming |
| plan-offline | 4 | The buttons are switched off and say "Needs internet" |
| plan-unknown | 4 | Honest that the result isn't known yet, and the state and next payment agree with it |
| plan-free | 4 | The zeros are plain, and being over a limit is explained |
| plan-buy | 4 | Price, coupon and renewal before paying |
| plan-waiting | 4 | "Go on paying" is the one clear next step |
| plan-missed | 4 | Says what happened and how to return |
| plan-no-texts | 4 | The plans don't promise SMS or WhatsApp |
| profile | 4 | Photo, name, email, password and devices are together |
| profile-data | 4 | The download is on top, then what is held, the people and the rights |
| profile-download | 4 | One field, with what the file is and why to keep it safe |
| profile-file | 3 | Good to see what is inside, but addresses and modes run together in brackets |
| profile-delete | 4 | All results are said before the button |
| privacy | 4 | Readable, with contact and shortcuts beside it |
| admin-sign-in | 4 | A page of its own, clearly different from the users' page |
| admin-forgot | 4 | Simple and complete |
| overview | 5 | Key figures that lead to their pages, charts with periods, and what needs the owner |
| overview-new | 4 | Each empty part says what will come |
| users | 4 | Views, search, filters, sorting and selection; real cards on a phone |
| user | 4 | Most important facts first, then plan, actions and use |
| user-payments | 4 | Easy to scan, with filters |
| user-tasks | 4 | Clear that it is only to read; views and search |
| user-history | 4 | One short line for each action, with filters |
| user-delete | 4 | Typing the email protects well, and the long address stays whole |
| payments | 4 | Figures and "To refund" lead to what matters; good cards on a phone |
| payment | 4 | Says at once what to do and where |
| plans | 4 | Comparison, users and income for each plan, and a full table |
| plans-new | 4 | Short, with clear limits at the fields |
| coupons | 4 | Good views; code, state, what it gives and its use are quick to read |
| coupons-new | 4 | The choices explain themselves |
| coupon | 4 | Use, end and money taken off first, then who used it |
| messages | 4 | The reason in plain words, with filters by way and kind |
| messages-none | 4 | Good news, said shortly |
| notices | 4 | Text, day and number of people, with search |
| notices-new | 4 | One field with the count, and the number of people it reaches |
| settings | 4 | Says how many people each switch touches |
| settings-numbers | 4 | Says whom the change reaches |
| settings-privacy | 4 | The warning says why it matters, with the notice below |
| settings-invoices | 4 | Clear, and says where the values come from |
| settings-profile | 4 | Photo, name and sign-in are together |
| admin-news | 4 | New ones stand apart, with search and filter |
