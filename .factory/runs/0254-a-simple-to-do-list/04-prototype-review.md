# Review of the prototype

## Issues

### 1. Blocker: A reminder rings although the person switched notifications off
- About: REQ-21
- Screen: reminders, tasks-ringing
- Problem: REQ-21.i says that nothing rings for a person who switched notifications off. In the page code, "a reminder is due now" in the dark bar opens the ringing message without looking at that switch, at whether the super admin offers notifications, or at the connection, although a device without internet doesn't ring either. "Reminder settings" also keeps the text "A due reminder rings until you stop it" and the button "Allow notifications" after the switch is off, which is a promise that isn't true in that state (lesson L32).
- Fix: Let "a reminder is due now" ring only while the person's notifications are on, offered and online, and otherwise say in a short message why nothing rings; while the switch is off, replace the text and the button under "This device" by "Notifications are off, so nothing rings here".

### 2. Should fix: On a phone, the list of failed messages leaves out the user's email
- About: REQ-52
- Screen: messages
- Problem: REQ-52 says that each failed message shows the user's email. The cards on a phone show only the name, and two sample users are both called Rohan Shetty. The email shows only after opening the message.
- Fix: Put the email on a line of its own below the name on each card, as in "Users" and "Payments".

### 3. Should fix: "Coming up" doesn't say by email whose shared task it is
- About: REQ-6, REQ-5
- Screen: tasks, task, shared-task
- Problem: REQ-6 says that lists show the owner's email on tasks shared with you. "Coming up" on "My tasks" lists "Send the scanned property tax receipts…" among the person's own tasks with no owner at all, and the new list "Also coming up" shows only the owner's name.
- Fix: In both lists, show the owner's name and, on a line of its own, the owner's email at each task that somebody else shared.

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
| privacy-notice | in | REQ-26, REQ-54, REQ-60 |
| tasks | in | REQ-5, REQ-6, REQ-7, REQ-11 |
| tasks-none | in | REQ-5, REQ-21 |
| tasks-offline | in | REQ-29 |
| tasks-changed | in | REQ-30 |
| tasks-not-saved | in | REQ-31 |
| tasks-unread | in | REQ-31 |
| tasks-full | in | REQ-41 |
| tasks-ringing | in | REQ-21 |
| task | in | REQ-8, REQ-10, REQ-12, REQ-13, REQ-18 |
| task-share | in | REQ-12, REQ-13 |
| task-edit | in | REQ-8, REQ-10, REQ-18 |
| task-delete | in | REQ-9, REQ-17 |
| task-offline | in | REQ-20, REQ-29 |
| shared | in | REQ-5, REQ-14 |
| shared-none | in | REQ-5 |
| shared-task | in | REQ-13, REQ-16 |
| shared-task-view | in | REQ-13 |
| shared-task-archived | in | REQ-17 |
| news | in | REQ-15, REQ-17, and the screen standard |
| reminders | in | REQ-21 to REQ-24 |
| reminders-no-number | in | REQ-22, REQ-23 |
| reminders-blocked | in | REQ-21 |
| reminders-free | in | REQ-24, and the third comment: none on Free |
| reminders-no-texts | in | REQ-49 |
| plan | in | REQ-40, REQ-41, REQ-43, REQ-45 |
| plan-move | in | REQ-42 |
| plan-offline | in | REQ-29 |
| plan-unknown | in | REQ-29 |
| plan-free | in | REQ-40, REQ-42 |
| plan-buy | in | REQ-42, REQ-48 |
| plan-waiting | in | REQ-42 |
| plan-missed | in | REQ-44 |
| plan-no-texts | in | REQ-49 |
| profile | in | REQ-27 |
| profile-data | in | REQ-27, REQ-53, REQ-55 |
| profile-download | in | REQ-53, and the third comment asks for it |
| profile-file | in | REQ-53 |
| profile-delete | in | REQ-28 |
| privacy | in | REQ-26, REQ-54, REQ-55, REQ-60 |
| admin-sign-in | in | REQ-32 |
| admin-forgot | in | REQ-32 |
| overview | in | REQ-33, REQ-44 |
| overview-new | in | REQ-33 |
| users | in | REQ-34 |
| user | in | REQ-34, REQ-37, REQ-38, REQ-39 |
| user-payments | in | REQ-34 |
| user-tasks | in | REQ-35 |
| user-history | in | REQ-36 |
| user-delete | in | REQ-39 |
| payments | in | REQ-44, REQ-45, REQ-61 |
| payment | in | REQ-45, REQ-46 |
| plans | in | REQ-40 |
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
| settings-invoices | in | REQ-46 |
| settings-profile | in | REQ-32, and the screen standard |
| admin-news | in | The screen standard |
