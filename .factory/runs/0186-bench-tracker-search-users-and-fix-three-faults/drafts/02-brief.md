# Bench Tracker: user search and three fixes

## Goal
Admins find a user by part of a name or email. Phone users, people signing in with a temporary password and admins deactivating someone no longer hit three faults.

## What we know
- On User management, an admin types part of a name or email and sees only matching users. Capitals don't matter. An empty box shows everyone.
- A very long name makes the user list scroll sideways on a phone. No page may scroll sideways.
- With a temporary password and an authenticator, the new password is asked before the code. The code must come first.
- Deactivate in the user list acts at once. It must first ask "are you sure", as the approved prototype did. The prototype is not in our files.
- Everything that works today keeps working. Existing users, passwords, authenticator set-ups and history stay as they are.

## Decisions
- Matching: the text as one piece, anywhere in the name or the email; spaces at its ends are ignored; accents must match.
- Search: the list changes while typing; deactivated users are included; no match shows "No users match"; the box is empty each time the screen is opened.
- Download CSV holds everyone, also during a search.
- Long names and emails show in full, wrapping onto more lines, on every page.
- No page scrolls sideways at 360 px or wider.
- Confirmation: "Deactivate <name>? They will be signed out and can't sign in until reactivated." Buttons "Cancel" and "Deactivate".
- With a temporary password, a recovery code may replace the authenticator code before the new password. It is spent even if the person then stops; the temporary password stays until a new one is saved.
- With a temporary password and no authenticator, the order stays: new password, then authenticator setup.
