# Review of the prototype

## Issues

### 1. Suggestion: The refused-password message asks for a longer wait than the step lasts
- About: REQ-7, REQ-8
- Screen: signin-password-refused
- Problem: The page correctly shows today's one message, as "Must stay the same" asks. It says "try again in 15 minutes", while REQ-7.h and REQ-8.d let the person save an allowed password only within the 10-minute limit.
- Fix: Keep the page as it is, unless a person wants to change the rule about the one message for this step.

### 2. Suggestion: "Edit" and "Deactivate" stand one above the other on a laptop
- About: REQ-9
- Screen: users
- Problem: The last column is too narrow for both buttons, so most rows are taller than their content needs.
- Fix: Widen the last column so that both buttons fit side by side.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| users | in | REQ-1, REQ-3, REQ-4, REQ-5, REQ-6, REQ-9 |
| users-nomatch | in | REQ-2 |
| users-confirm | in | REQ-9, REQ-6.c |
| users-save-failed | in | REQ-9.e |
| users-download-failed | in | REQ-4.c |
| users-load-failed | in | REQ-1.h |
| edit-user | in | REQ-5.d, REQ-6.d |
| add-user | in | Existing screen, covered by REQ-5 |
| change-log | in | REQ-5.c, REQ-6 |
| home-long | in | REQ-5.b, REQ-6 |
| signin | in | REQ-7.a |
| signin-code | in | REQ-7.a |
| signin-code-wrong | in | REQ-7.c |
| signin-recovery | in | REQ-8.a |
| signin-recovery-used | in | REQ-8.b, REQ-8.c |
| signin-password | in | REQ-7.b, REQ-8.a |
| signin-password-refused | in | REQ-7.h, REQ-8.d |
| signin-expired | in | REQ-7.f |
| home | in | REQ-5.b, the page after sign-in |
| no-access | in | REQ-1.g |
