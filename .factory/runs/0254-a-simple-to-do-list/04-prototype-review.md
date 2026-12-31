# Review of the prototype

## Issues

### 1. Should fix: On a phone, the button that allows notifications is hidden
- About: REQ-21
- Screen: tasks, shared
- Problem: While a notice to all is open, a phone shows only the notice and "1 more". The button "Allow notifications" is behind that link, also for a new account, because `tells` shows old notices to everyone. REQ-21.d says that the button shows at the first sign-in, and without it a phone gets no reminder.
- Fix: On a phone, put "Get reminders on this device" with its button before the notice, and show a notice only to people who had an account when it was sent.

### 2. Should fix: "Undo" after blocking starts the monthly payment again
- About: REQ-37
- Screen: users, user
- Problem: The question before blocking says that the renewal stops, also at the payment service. "Undo" in the message afterwards sets the plan back to "Renews monthly" (read in the action `block`, not clicked). REQ-37 says that only the user can start a renewal again.
- Fix: Leave out "Undo" after blocking, because "Unblock" is there, or let it unblock only and keep the renewal stopped.

### 3. Should fix: A coupon is used up although the planned move was called off
- About: REQ-48, REQ-42
- Screen: plan, plan-move
- Problem: Moving to Max with a coupon such as NEWYEAR20 counts the coupon as used at once, although nothing is charged until the start day. After "Stay on Pro" or "Cancel the plan" it stays used, and the next try says "You have used this coupon already" (read in `buyPanel`, `stay` and `cancelPlan`, not clicked).
- Fix: Give the coupon back when the planned move is called off, also when the plan is cancelled.

### 4. Should fix: The sample payments contradict the plan that is shown
- About: REQ-44, REQ-43
- Screen: plan-missed, plan-free, plan-buy, plan-waiting
- Problem: The list shows Pro as paid on 12 Dec 2026, so it runs until 12 Jan 2027. Yet "The renewal wasn't paid" shows a failed renewal on 31 Dec and the person on Free already, and the other three screens show Free in the same paid month. It looks as if a paid month was taken away.
- Fix: In these states, move the sample payments back so that the last paid month is over: the failed renewal comes one month after the last paid one.

### 5. Should fix: Deleting a private task without internet says that others will see it
- About: REQ-9, REQ-29
- Screen: tasks-offline, task
- Problem: Without internet, the message after deleting any single task is "Deleted on this device. The others see it when the internet is back", also when the task is shared with nobody (read in the action `remove`, not clicked). Deleting several tasks already makes the difference.
- Fix: For a task that isn't shared, say "Deleted on this device. It is saved when the internet is back".

### 6. Should fix: A task ticked without internet promises that no reminder is sent
- About: REQ-20, REQ-29
- Screen: task, shared-task
- Problem: After ticking without internet, the reminder line on the task says "Not sent while the task is ticked". REQ-20.c says that the reminder still goes out if the connection returns too late, and lesson L32 forbids a promise that isn't true in that state (read in `taskCard`, not clicked).
- Fix: While the tick waits to be sent, say "May still be sent if the connection doesn't return in time".

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| sign-in | in | REQ-2, REQ-3 |
| sign-in-wait | in | REQ-3 |
| sign-in-ended | in | REQ-2 |
| sign-in-blocked | in | REQ-37 |
| sign-up | in | REQ-1 |
| sign-up-closed | in | REQ-25 |
| check-email | in | REQ-1 |
| email-confirmed | in | REQ-1 |
| old-link | in | REQ-1, REQ-4 |
| forgot | in | REQ-4 |
| new-password | in | REQ-4 |
| privacy-notice | in | REQ-26, and GDPR from the comment |
| tasks | in | REQ-5, REQ-6, REQ-7, REQ-11 |
| tasks-none | in | REQ-5 |
| tasks-offline | in | REQ-29 |
| tasks-changed | in | REQ-30 |
| tasks-not-saved | in | REQ-31 |
| tasks-unread | in | REQ-31 |
| tasks-full | in | REQ-41 |
| tasks-ringing | in | REQ-21, and the comment asks for ringing |
| task | in | REQ-8, REQ-10, REQ-12, REQ-13, REQ-18 |
| task-share | in | REQ-12, REQ-13 |
| task-edit | in | REQ-8, REQ-10, REQ-18 |
| task-delete | in | REQ-9, REQ-17 |
| shared | in | REQ-5, REQ-14, and the comment asks for a place of its own |
| shared-none | in | REQ-5 |
| shared-task | in | REQ-13, REQ-16 |
| shared-task-view | in | REQ-13 |
| shared-task-archived | in | REQ-17 |
| news | in | REQ-15, REQ-17, and the screen standard |
| reminders | in | REQ-21 to REQ-24 |
| reminders-no-number | in | REQ-22, REQ-23 |
| reminders-blocked | in | REQ-21 |
| reminders-no-texts | in | REQ-49 |
| plan | in | REQ-40, REQ-41, REQ-43, REQ-45 |
| plan-move | in | REQ-42, and the comment on changing plans |
| plan-offline | in | The comment: paying and cancelling are refused without internet |
| plan-free | in | REQ-40, REQ-42 |
| plan-buy | in | REQ-42, REQ-48 |
| plan-waiting | in | REQ-42 |
| plan-missed | in | REQ-44 |
| plan-no-texts | in | REQ-49 |
| profile | in | REQ-27, and the comment asks for a profile with photo |
| profile-data | in | REQ-27, and GDPR from the comment |
| profile-delete | in | REQ-28 |
| privacy | in | REQ-26 |
| admin-sign-in | in | REQ-32 |
| admin-forgot | in | REQ-32 |
| overview | in | REQ-33, REQ-44, and the comment asks for a dashboard |
| overview-new | in | REQ-33 |
| users | in | REQ-34 |
| user | in | REQ-34, REQ-37, REQ-38, REQ-39 |
| user-payments | in | REQ-34 |
| user-tasks | in | REQ-35 |
| user-history | in | REQ-36 |
| user-delete | in | REQ-39 |
| payments | in | REQ-44, REQ-45 |
| payment | in | REQ-45, and the comment asks for a GST invoice |
| plans | in | REQ-40, and the comment asks for a recommended plan |
| plans-new | in | REQ-40 |
| coupons | in | REQ-47 |
| coupons-new | in | REQ-47 |
| coupon | in | REQ-47 |
| messages | in | REQ-52 |
| messages-none | in | REQ-52 |
| notices | in | REQ-51 |
| notices-new | in | REQ-51 |
| settings | in | REQ-49 |
| settings-numbers | in | REQ-49 |
| settings-privacy | in | REQ-25 |
| settings-invoices | in | The comment asks for a GST invoice |
| settings-profile | in | REQ-32, and the screen standard |
| admin-news | in | The screen standard |
