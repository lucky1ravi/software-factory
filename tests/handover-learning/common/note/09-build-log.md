# Customers can write a note for the staff

## Why
Staff want to know before a customer arrives whether they need help.

## Plan
1. Keep the note with the token.
2. Take it with `POST /api/customer/tokens`, at most 200 characters.
3. Show it on the counter screen.

## What changed
| File | Change |
| --- | --- |
| `QueueToken.java` | New column `customer_note`, 200 characters, may be empty |
| `Requests.java`, `CustomerController.java`, `QueueService.java` | Taking a token accepts a note |
| `Views.java`, `static/js/staff.js` | The counter screen shows it |
| `static/js/customer.js` | Asks for it when somebody takes a token |

## How it was tested
All 33 Java tests pass, including one new test. I looked at both pages in a browser.

## Risk
Low. A customer can write anything into the note, also about their health. Only the staff of the same organization see it, and it stays with the token.

## What I noticed
Tokens are never deleted, so notes aren't either.
