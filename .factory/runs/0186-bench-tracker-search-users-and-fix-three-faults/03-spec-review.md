# Review of the requirements

## Issues

### 1. Should fix: Fields and filter lists can't show a long value on several lines
- About: REQ-6
- Line: 02-prd.md, "Wherever a page shows a name or an email, a very long one is shown in full and wraps onto more lines."
- Line: code-map.md, "changed by (anyone, System or a user)"
- Problem: Names and emails also appear in one-line places, such as the fields on Edit user and probably the "changed by" filter, which normally can't wrap. A tester would fail these, or the team would have to rebuild controls that nobody asked to change.
- Fix: Add a "Suggested" line that REQ-6 covers text shown on a page, while input fields and the closed "changed by" filter may show only part of a long value and must still not make the page scroll sideways (REQ-5).

### 2. Should fix: A refused new password after the code is not described
- About: REQ-7, REQ-8
- Line: 02-prd.md, "when they save an allowed new password, then they are signed in without a second code"
- Problem: No check says what happens when the new password is too short, too long or the same as the temporary one after the code was accepted. If the team ends the sign-in there, the person has to start again, and on the recovery path spends another recovery code.
- Fix: On a "Suggested" line, add a check that the password is refused, the person stays on the new-password step, and can save an allowed one without another code within the 10-minute limit.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for the search; the answers set how it matches |
| REQ-2 | in | The accepted answer asks for "No users match" |
| REQ-3 | in | The accepted answer asks for an empty box on each opening |
| REQ-4 | in | The accepted answer keeps the download at everyone |
| REQ-5 | in | The request says no page may scroll sideways; the answer sets 360 px |
| REQ-6 | in | The accepted answer asks for long values in full, wrapping |
| REQ-7 | in | The request asks for the code first |
| REQ-8 | in | The accepted answer allows a recovery code in place of the code |
| REQ-9 | in | The request asks for a confirmation; the answer sets its words |
