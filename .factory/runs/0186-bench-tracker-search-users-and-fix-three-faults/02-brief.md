# Bench Tracker: user search and three fixes

## Goal
Admins find a user by part of a name or email. Phone users, people signing in with a temporary password and admins deactivating someone no longer hit three faults.

## What we know
- On User management, an admin types part of a name or email and sees only matching users. Capitals don't matter. An empty box shows everyone.
- A very long name makes the user list scroll sideways on a phone. No page may scroll sideways.
- With a temporary password and an authenticator, the new password is asked before the code. The code must come first.
- Deactivate in the user list acts at once. It must first ask "are you sure", as the approved prototype did. The prototype is not in our files.
- Everything that works today keeps working. Existing users, passwords, authenticator set-ups and history stay as they are.

## Questions
1. How exactly should the typed text match? (suggested: as one piece, anywhere in the name or in the email; spaces at its start and end are ignored; accents must match)
2. How should the search behave? (suggested: the list changes while typing; deactivated users are included; if nobody matches it says "No users match"; the box is empty each time the screen is opened)
3. While a search is active, what does Download CSV hold? (suggested: everyone, as today)
4. How should very long names and emails show, so no page scrolls sideways? (suggested: in full, wrapping onto more lines, on every page)
5. What is the narrowest screen that must not scroll sideways? (suggested: 360 px)
6. What should the Deactivate confirmation say? Please correct this if the prototype differs. (suggested: "Deactivate <name>? They will be signed out and can't sign in until reactivated." Buttons: "Cancel" and "Deactivate")
7. With a temporary password, may a recovery code take the place of the authenticator code, also before the new password? (suggested: yes; the used recovery code is spent even if the person then stops, and the temporary password stays until a new one is saved)
8. A user with a temporary password but no authenticator yet (new, or reset) is asked for the new password, then sets up the authenticator. Keep that order? (suggested: yes, keep it)
