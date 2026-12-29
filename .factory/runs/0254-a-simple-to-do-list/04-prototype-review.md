# Review of the prototype

## Issues

### 1. Blocker: A long email breaks in the middle of a word on a phone
- About: REQ-6, REQ-12
- Screen: list, list-offline, list-fail, shared-list
- Problem: The owner's email shows as "venkatanarasimha.subramanian@examp" and "le.org" on two lines. This breaks lessons L55 and L90.
- Fix: Give the email the full width of the row, below the tick box, with a minimum width or text size at which the longest sample address stays on one line at the narrowest phone width.

### 2. Blocker: Without internet, the app says that others already have the change
- About: REQ-29, REQ-14, REQ-9
- Screen: list-offline, task, shared-edit
- Problem: While offline, a tick says "Ticked for everyone.", a save says "Everyone on the task sees the change." and a delete says "The others were told". None of this is true yet (lesson L32).
- Fix: While offline, say that the change is saved and the others get it when the connection returns.

### 3. Blocker: "Sign out" does nothing while changes are waiting
- About: REQ-2, REQ-29
- Screen: list-offline, list, task, settings, account
- Problem: The warning is drawn only on list-offline. If you tick a task there, open a task or another menu item and press "Sign out", nothing appears, also after going back to "My tasks", which leads to the screen "list" (found in the code; REQ-2.d).
- Fix: Draw the warning on every signed-in screen, and keep the offline sample controls on the list while offline.

### 4. Blocker: Sign-in ignores a new password, a new account and a deleted account
- About: REQ-4, REQ-28, REQ-1
- Screen: reset, signup, account, signin
- Problem: After "Password changed", the new password is refused and the old one still works; after "Email confirmed", the new account is refused; after the account is deleted, the same email and password still sign in. This contradicts REQ-4.a, REQ-1.a and REQ-28.a (found in the code).
- Fix: Keep the new password, the new account and the deletion in the sample data, and check sign-in against them.

### 5. Blocker: The message after "Remove" is out of view on a long list
- About: REQ-16, REQ-12
- Screen: task-full, task
- Problem: "... was removed. The task left their list." is placed after the whole list of people. When you remove one of the first of 20 people on a phone, you see no message (lessons L18, L37, L55).
- Fix: Show the message in view, for example as the fixed message that delete already uses.

### 6. Should fix: A task deleted by an owner who keeps the account is never shown to the others
- About: REQ-17, REQ-6
- Screen: shared-notices, shared-list
- Problem: The only notice and archived task show "Deleted account". The usual case of REQ-17.a, where the notice and the archived task show the owner's email, can't be seen anywhere, because switching the role resets the sample data.
- Fix: Add one sample notice and one archived task that the owner deleted, with the owner's email.

### 7. Should fix: The notices page looks like a feature of the app
- About: REQ-15, REQ-17
- Screen: shared-notices
- Problem: "Notifications and emails I get" has the app's menu and no "Sample only" mark, so a client will take it for an inbox inside the app, which no requirement asks for.
- Fix: Mark the whole page as "Sample only, not part of the app", as an illustration of what arrives on the phone and by email.

### 8. Should fix: Reconnecting reports lost changes that nobody made
- About: REQ-30, REQ-29
- Screen: list-offline
- Problem: "Sample: connection returns" always says that two changes were not saved, one for "Return library books", a task that was never on the list, even if nothing was changed. The message also appears at the top, while the button is below the list (lesson L18).
- Fix: By default say only that the changes were sent, show the two conflicts through a separate sample button using a task that is on the list, and keep the message in view.

### 9. Should fix: The sample password is printed as part of the app
- About: REQ-27, REQ-28
- Screen: account
- Problem: "Sample password: Monsoon-42" stands inside the "Change email" section and the delete dialog without the "Sample only" box, so it looks as if the app shows passwords.
- Fix: Move both lines into the dashed "Sample only" box.

### 10. Suggestion: Task names on two lines sit tight on the date
- About: REQ-5
- Screen: list, shared-list
- Problem: Where a name wraps, the line "Due ..." follows with less space than on other rows.
- Fix: Remove the negative bottom margin of the task name.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-5, REQ-6, REQ-7 |
| list-empty | in | REQ-5.b |
| list-offline | in | REQ-29 |
| list-fail | in | REQ-31.a |
| list-error | in | REQ-31.b |
| signin | in | REQ-2 |
| signin-wait | in | REQ-3 |
| signup | in | REQ-1 |
| signup-closed | in | REQ-25.a |
| reset | in | REQ-4 |
| settings | in | REQ-21 to REQ-24 |
| account | in | REQ-27, REQ-28 |
| privacy | in | REQ-26 |
| task | in | REQ-8, REQ-9, REQ-10, REQ-12, REQ-13, REQ-18 |
| task-full | in | REQ-12.c |
| shared-list | in | REQ-5, REQ-6.e |
| shared-view | in | REQ-13 |
| shared-edit | in | REQ-13.c, REQ-13.d |
| shared-notices | unclear | It illustrates REQ-15 and REQ-17, but looks like an inbox that nobody asked for (issue 7) |
| contact | in | REQ-25 |
