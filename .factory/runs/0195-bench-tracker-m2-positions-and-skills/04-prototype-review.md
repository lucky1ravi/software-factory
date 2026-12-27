# Review of the prototype

## Issues

### 1. Suggestion: The empty skills list is neither shown nor listed
- About: REQ-12
- Screen: skills
- Problem: The text for no skills yet (REQ-12.b) is nowhere in the page, and the notes don't name it. The other states from the earlier review are now named under "What I chose".
- Fix: Add the state, or list it under "Not in the prototype".

### 2. Suggestion: Gap under the code name in the phone list
- About: REQ-6
- Screen: positions, dm-positions, admin-positions
- Problem: In each card, the 40 px high code name link still leaves an empty band between "Code name" and "Title".
- Fix: Show the code name as the card's heading, or centre its label beside the link.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| home | in | REQ-6 and REQ-12: links to Positions and Skills |
| positions | in | REQ-6 to REQ-9, REQ-11 |
| positions-empty | in | REQ-6.b, REQ-9.b, REQ-11.c |
| positions-offline | in | REQ-6.c, REQ-11.d |
| position | in | REQ-10, REQ-3, REQ-16 |
| position-add | in | REQ-1, REQ-2, REQ-14 |
| position-add-errors | in | REQ-1.b, REQ-1.c, REQ-2.b |
| position-add-offline | in | REQ-1.g |
| position-edit | in | REQ-3, REQ-4 |
| position-conflict | in | REQ-5 |
| skills | in | REQ-12, REQ-13 |
| skills-exists | in | REQ-13.b |
| dm-positions | in | REQ-6 to REQ-9, REQ-11 for the delivery manager |
| dm-position | in | REQ-10.a |
| position-missing | in | REQ-10.b |
| dm-skills | in | REQ-12, REQ-13 |
| admin-positions | in | REQ-1, REQ-6 to REQ-9, REQ-11 for the admin |
| admin-skills | in | REQ-15 |
| admin-rename-conflict | in | REQ-15.e |
| admin-log | in | REQ-17, REQ-18 |
