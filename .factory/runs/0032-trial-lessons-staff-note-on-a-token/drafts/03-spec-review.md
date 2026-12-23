# Review of the requirements

## Issues

### 1. Should fix: The note could reach the display board or the customer's page unseen
- About: REQ-2
- Line: 02-prd.md, "when it is shown on the display board, printed as a ticket or named in a notification, then the note is not there."
- Line: code-map.md, "**Live updates:** the customer's page, the counter screen and the display board change by themselves."
- Problem: REQ-2.c only checks what is shown, so a note sent inside a live update to the display board, which needs no login, or to the customer's page would pass although anyone could read it there.
- Fix: Add a check that the note is not in any data sent to the display board, the customer's page or staff who may not read it, including live updates.

### 2. Should fix: A live update may overwrite text that is being typed
- About: REQ-10, REQ-8
- Line: 02-prd.md, "Other staff screens that show the token show a new, changed or cleared note within 5 seconds, without a reload."
- Line: 02-prd.md, "After a failed save of a note, the staff screen says so and keeps the typed text."
- Problem: Nothing says what happens on a screen with unsaved text when someone else saves or clears the same note, so the team could replace the typed text and lose it.
- Fix: Add on a "Suggested" line, with a check, that a live update does not replace unsaved text in the note field, and that saving it then replaces the other note as in REQ-9.

### 3. Suggestion: Say that a refused save is also reported
- About: REQ-3
- Line: 02-prd.md, "Given a token that was completed or cancelled after the staff member started editing, when they save, then the earlier note stays unchanged."
- Problem: The check does not say that the staff member learns that the text was not saved.
- Fix: Add to REQ-3.b that the screen says the save failed, as in REQ-8.

### 4. Suggestion: Let a person decide on the hint at the note field
- About: Later
- Line: 00-answers.md, "The note field says \"Don't enter health, ID or payment details\"."
- Problem: The reply to question 5 speaks only about how long notes are kept, so it is unclear whether the hint was turned down, and it matters more now that notes are not deleted.
- Fix: Ask the person whether the hint belongs in this change.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request and answer 2 ask for it |
| REQ-2 | in | Answer 1 |
| REQ-3 | in | Answer 3 |
| REQ-4 | in | Answer 3 |
| REQ-5 | in | Answer 4 |
| REQ-6 | in | The person's own reply to question 5 |
| REQ-7 | in | Answer 6 |
| REQ-8 | in | Answer 7 |
| REQ-9 | in | Answer 7 |
| REQ-10 | in | Answer 8 |
| REQ-11 | in | Answer 8 |
