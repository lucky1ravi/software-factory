# Review of the prototype

## Issues

### 1. Should fix: Email addresses break apart in the change log
- About: REQ-17, REQ-18
- Screen: admin-log
- Problem: In the laptop table, the "Changed by" column splits every address, leaving a single ")" on its own line or cutting ".com" into ".co" and "m)", and on the phone Arjun Mehta's entry ends with a lone ")". The entries for positions and skills look broken and are harder to read.
- Fix: Put the email on its own line under the name without brackets, and widen "Changed by" so that these sample addresses stay in one piece.

### 2. Suggestion: Some "nothing there" and "no connection" states can't be seen
- About: REQ-10, REQ-12, REQ-13
- Screen: dm-position, skills
- Problem: The texts for a position that could not load (REQ-10.c), no skills yet (REQ-12.b), skills that could not load (REQ-12.c) and a failed skill add (REQ-13.e) are nowhere in the page. The notes name the loading cases and the failed add, but not the empty skills list.
- Fix: Add these states, or list all four under "Not in the prototype".

### 3. Suggestion: Gap under the code name in the phone list
- About: REQ-6
- Screen: positions, dm-positions, admin-positions
- Problem: In each card, the 40 px high code name link leaves an empty band between "Code name" and "Title", which looks like a missing value.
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
