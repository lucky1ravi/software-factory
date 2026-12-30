# Review of the prototype

## Issues

### 1. Should fix: What the super admin sets never reaches the user screens
- About: REQ-40, REQ-49, REQ-51
- Screen: a-plans, a-settings, a-messages, plans, settings, list, account
- Problem: Picking another screen starts again with fresh sample data (the notes say so, and `jump` calls `fresh`), so a new plan, a stopped reminder way or a sent notice never shows to a user, although the comment asks that "those config is used by user" and REQ-40.a, REQ-49.a and REQ-51.a show exactly this. The account page and the "Allow notifications" box also ignore which ways are offered.
- Fix: Keep what the super admin changed when another screen or role is picked, and leave a way that is not offered out of the account page and the "Allow notifications" box.

### 2. Should fix: On a phone, the longest email still splits in the super admin's user list
- About: REQ-34
- Screen: a-users, a-user
- Problem: In the phone picture of "Users", the bold address breaks into "venkatanarasimha.subramanian@example." and "org"; "One user" uses the same bold style for its heading (lessons L55, L90; for "One user" worked out from the styles, not seen).
- Fix: Give the address a line that fits it on a 375 px phone on both screens, for example in normal weight as in the list of failed messages.

### 3. Suggestion: The sample history changes settings after signing out
- About: REQ-36
- Screen: a-user
- Problem: For asha.verma@example.com, "Reminder settings changed" at 21:00 follows "Signed out" at 20:58 on the same day.
- Fix: Put the sign-out after the settings change.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-5, REQ-6, REQ-7, REQ-51 |
| list-offline | in | REQ-29, REQ-30 |
| list-error | in | REQ-31.b |
| plans | in | REQ-40 to REQ-45, REQ-48 |
| signin | in | REQ-2, REQ-3 |
| signup | in | REQ-1, REQ-25.a |
| reset | in | REQ-4 |
| settings | in | REQ-21 to REQ-24 |
| account | in | REQ-27, REQ-28 |
| privacy | in | REQ-26 |
| task | in | REQ-8 to REQ-10, REQ-12, REQ-13, REQ-18 |
| shared-list | in | REQ-5, REQ-6.e, REQ-15, REQ-17 |
| shared-task | in | REQ-13, REQ-16 |
| a-signin | in | REQ-32 |
| a-home | in | REQ-33, REQ-44 |
| a-users | in | REQ-34 |
| a-user | in | REQ-34 to REQ-39 |
| a-plans | in | REQ-40, REQ-47 |
| a-messages | in | REQ-51, REQ-52 |
| a-settings | in | REQ-25, REQ-49 |
