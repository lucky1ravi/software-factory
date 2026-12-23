# Staff notes on tokens

## Goal
Staff of smart-queue get a way to add a note to a token. The request does not say what the note is used for.

## What we know
- Staff should be able to add a note to a token.
- The request calls itself a made-up trial and gives no date.
- smart-queue already exists. Staff work at one counter, on the staff screen.
- A counter serves one department, or all departments of its branch.
- Tokens can be transferred to another service. Tokens still open at midnight are cancelled.

## Decisions
1. Only staff whose counter serves the token's department read a note, on the staff screen. Customers and admins don't see it, and it is not on the display board, the printed ticket or in notifications.
2. Staff may add a note on any open token (waiting, called, serving, held or skipped) of a department their counter serves.
3. A token has one note. Anyone who may add it may also change or clear it while the token is open. Earlier text is not kept.
4. A note is plain text, up to 200 characters. Longer text is not saved, and the staff member is told why.
5. A note is kept as long as the token itself is kept.
6. On transfer, the note stays on the token, and staff who serve the new department can read it.
7. After a failed save, the screen says so and keeps the typed text. With two saves, the later one replaces the earlier one.
8. No notification. Other staff screens that show the token update within 5 seconds, without a reload.
