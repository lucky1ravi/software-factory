# Find a customer who lost the ticket

## Goal
Staff help a customer who doesn't know their token number any more.

## Requirements

### REQ-1: Find today's visits by name
A staff member types at least two letters of a name, and sees today's visits of customers and walk-in customers with this text in their name.
- REQ-1.a: Given the customer "Meera Rao" with a token from today, when a staff member searches for "meera", then the token, name, service and status are shown.
- REQ-1.b: Given no such customer today, when a staff member searches, then the page says so.
- REQ-1.c: Given one letter, when a staff member searches, then the search is refused with a reason.
- REQ-1.d: At most 20 visits are shown, the newest first.

## Must stay the same
- The queue, and what staff can do with a token.

## Out of scope
- Visits of earlier days.
