# Staff notes on tokens

## Goal
Staff of smart-queue can add a note to a token. The request does not say what the note is used for.

## Users
- Staff: add, read, change and clear notes on tokens of the departments their counter serves.
- Organization admin: does not see notes.
- Customer and walk-in customer: do not see notes.

## Requirements

### REQ-1: Add a note
Staff can add a note to an open token (waiting, called, serving, held or skipped) of a department their counter serves. A token has one note.
- Source: 00-request.md, "Staff should be able to add a note to a token."
- Source: 00-answers.md, "On any open token, meaning waiting, called, serving, held or skipped, of a department their counter serves."
- Source: 00-answers.md, "A token has one note."
- Screen: yes
- REQ-1.a: Given a waiting token without a note in a department the staff member's counter serves, when they save "Needs a ramp", then the token shows that note on the staff screen.
- REQ-1.b: Given a completed or cancelled token, when staff try to add a note, then nothing is saved.
- REQ-1.c: Given a token of a department the staff member's counter does not serve, or of another organization, when they try to add a note, then it is refused and nothing is saved.

### REQ-2: Read a note
Only staff whose counter serves the token's department can read its note, on the staff screen. It is not shown to customers or admins, on the display board, on the printed ticket or in notifications.
- Source: 00-answers.md, "Only staff whose counter serves the token's department, on the staff screen. Customers and admins don't see it, and it is not on the display board, the printed ticket or in notifications."
- Screen: yes
- REQ-2.a: Given a token with a note, when staff whose counter serves its department view it on the staff screen, then they see the note.
- REQ-2.b: Given a token with a note, when a customer, an admin or staff of a counter that does not serve its department ask for the token, then they do not get the note.
- REQ-2.c: Given a token with a note, when it is shown on the display board, printed as a ticket or named in a notification, then the note is not there.

### REQ-3: Change a note
Anyone who may add a note to a token can change it while the token is open. Earlier text is not kept.
- Source: 00-answers.md, "Anyone who may add it may also change or clear it while the token is open. Earlier text is not kept."
- Screen: yes
- REQ-3.a: Given an open token with a note, when staff of a counter that serves its department save new text, then only the new text is kept.
- REQ-3.b: Given a token that was completed or cancelled after the staff member started editing, when they save, then the earlier note stays unchanged.
- REQ-3.c: Given a token of a department the staff member's counter does not serve, when they try to change its note, then it is refused and the note stays.

### REQ-4: Clear a note
Anyone who may add a note to a token can clear it while the token is open.
- Source: 00-answers.md, "Anyone who may add it may also change or clear it while the token is open."
- Screen: yes
- REQ-4.a: Given an open token with a note, when staff of a counter that serves its department clear it, then the token has no note.
- REQ-4.b: Given a completed or cancelled token with a note, when staff try to clear it, then the note stays.

### REQ-5: Note length
A note is plain text of up to 200 characters. Longer text is not saved, and the staff member is told why.
- Source: 00-answers.md, "Plain text, up to 200 characters. Longer text is not saved, and the staff member is told why."
- Screen: yes
- REQ-5.a: Given an open token, when staff save a note of 200 characters, then it is saved in full.
- REQ-5.b: Given an open token with a note, when staff save 201 characters, then the earlier note stays and the screen says that the limit is 200 characters.
- REQ-5.c: Given an open token, when staff save text that contains HTML tags, then it is shown as the typed characters.

### REQ-6: Keep a note
A note is kept as long as the token itself is kept. Completing or cancelling the token does not delete it.
- Source: 00-answers.md, "keep them as long as the token itself is kept"
- Screen: no
- REQ-6.a: Given a token with a note, when it is completed or cancelled, then the note is still stored with the token.
- REQ-6.b: Given an open token with a note, when it is cancelled at midnight, then the note is still stored with the token.

### REQ-7: Note on a transferred token
When a token is transferred to another service, its note stays on the token. Staff who serve the new department can read it.
- Source: 00-answers.md, "It stays on the token, and staff who serve the new department can read it."
- Screen: yes
- REQ-7.a: Given a token with a note, when it is transferred to a service of another department, then staff whose counter serves that department see the note.
- REQ-7.b: Given a transferred token, when staff whose counter serves only the old department ask for it, then they do not get the note.

### REQ-8: Failed save
After a failed save of a note, the staff screen says so and keeps the typed text.
- Source: 00-answers.md, "After a failed save, the screen says so and keeps the typed text."
- Screen: yes
- REQ-8.a: Given typed note text and a lost connection, when staff save, then the screen says that the save failed and the text is still in the field.
- REQ-8.b: Given a failed save and a restored connection, when staff save the kept text again while the token is open, then the note is saved.

### REQ-9: Two saves at the same time
When two staff save a note on the same token, the later save replaces the earlier one.
- Source: 00-answers.md, "With two saves, the later one replaces the earlier one."
- Screen: no
- REQ-9.a: Given two staff editing the note of one open token, when the first saves "A" and then the second saves "B", then the note is "B".
- REQ-9.b: Given two staff editing one note, when the later save is longer than 200 characters, then the earlier saved note stays.

### REQ-10: Live update of a note
Other staff screens that show the token show a new, changed or cleared note within 5 seconds, without a reload.
- Source: 00-answers.md, "Other staff screens that show the token update within 5 seconds, without a reload."
- Screen: yes
- REQ-10.a: Given two staff screens showing the same token, when a note is saved on one, then the other shows it within 5 seconds without a reload.
- REQ-10.b: Given two staff screens showing the same token, when the note is cleared on one, then it is gone from the other within 5 seconds.

### REQ-11: No notification
Nobody is notified about a new or changed note.
- Source: 00-answers.md, "No notification."
- Screen: no
- REQ-11.a: Given a customer's token, when staff add a note, then the customer gets no notification.
- REQ-11.b: Given a token with a note, when staff change it, then no other staff member gets a notification.

## Must stay the same
- Staff can call next, start, complete, hold, skip, recall and transfer a token, with or without a note.
- Tokens still open at midnight are cancelled.
- The customer's page, the display board, the printed ticket and notifications show what they show today.
- Tokens that already exist have no note.

## Out of scope
- Reading notes by customers or admins.
- Notifications about notes.
- A history of earlier note text.
- Automatic deletion of notes apart from their token.
- A new screen for looking up notes of completed or cancelled tokens.

## Later
- A hint at the note field: "Don't enter health, ID or payment details".
