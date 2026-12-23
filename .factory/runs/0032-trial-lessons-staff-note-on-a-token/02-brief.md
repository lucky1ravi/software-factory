# Staff notes on tokens

## Goal
Staff of smart-queue get a way to add a note to a token. The request does not say what the note is used for.

## What we know
- Staff should be able to add a note to a token.
- The request calls itself a made-up trial and gives no date.
- smart-queue already exists. Staff work at one counter, on the staff screen.
- A counter serves one department, or all departments of its branch.
- Tokens can be transferred to another service. Tokens still open at midnight are cancelled.

## Questions
1. Who may read a note? (suggested: only staff whose counter serves the token's department, on the staff screen. Customers and admins don't see it, and it is not on the display board, the printed ticket or in notifications.)
2. On which tokens may staff add a note? (suggested: on any open token, meaning waiting, called, serving, held or skipped, of a department their counter serves.)
3. Can a note be changed or removed, and by whom? (suggested: a token has one note. Anyone who may add it may also change or clear it while the token is open. Earlier text is not kept.)
4. How long may a note be? (suggested: plain text, up to 200 characters. Longer text is not saved, and the staff member is told why.)
5. How long is a note kept, given that it may hold personal details? (suggested: it is deleted when the token is completed or cancelled, at midnight at the latest. The note field says "Don't enter health, ID or payment details".)
6. What happens to the note when the token is transferred to another service? (suggested: it stays on the token, and staff who serve the new department can read it.)
7. What happens when saving fails, or two staff save at the same time? (suggested: after a failed save, the screen says so and keeps the typed text. With two saves, the later one replaces the earlier one.)
8. Should anyone be told about a new or changed note? (suggested: no notification. Other staff screens that show the token update within 5 seconds, without a reload.)
