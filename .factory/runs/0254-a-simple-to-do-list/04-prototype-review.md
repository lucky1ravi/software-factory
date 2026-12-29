# Review of the prototype

## Issues

### 1. Should fix: The longest email still breaks in the middle of a word after sharing
- About: REQ-12, REQ-27
- Screen: task, account
- Problem: Share a task with the sample account venkatanarasimha.subramanian@example.org: at 375 px the address is about 328 px wide in the list of people and under "Tasks you share", where the box is about 313 px, and it is wider still in the 16 px message "Shared with ...", so it splits mid-word (lessons L55, L90; worked out from the pictures and the styles, not run).
- Fix: Give the address a line of its own that is wide enough in the list of people and on the account page, as on the task list, and keep it out of the running text of the messages or show it there on its own line in small text.

### 2. Should fix: Without internet, a removed reminder is promised not to be sent
- About: REQ-20, REQ-29
- Screen: task
- Problem: On "My tasks: no internet", open "Book train tickets to Pune" and press "Remove reminder": it says "Reminder removed. Nothing will be sent.", but a change made offline counts only once it is saved online, so the reminder can still go out (lesson L32).
- Fix: While offline, say that the reminder is removed on this device and may still be sent if the connection does not return before its time.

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
| shared-list | in | REQ-5, REQ-6.e, REQ-17 |
| shared-view | in | REQ-13 |
| shared-edit | in | REQ-13.c, REQ-13.d |
| shared-notices | in | Illustrates REQ-15 and REQ-17, marked as not part of the app |
| contact | in | REQ-25 |
