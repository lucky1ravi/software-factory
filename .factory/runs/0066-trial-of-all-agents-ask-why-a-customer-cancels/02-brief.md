# Ask why a customer cancels

## Goal
Customers say why they cancel a token. Admins see today's cancellations for each reason, so the branch manager can tell whether long waits drive people away.

## What we know
- The reasons are "Waited too long", "Plans changed", "Booked by mistake" and "Other".
- The customer may add a short note.
- Cancelling by staff stays as it is.
- Customers need an account. Walk-in customers have none.
- The app has organization admins, but no branch manager role.
- Tokens still open at midnight are cancelled automatically.
- Reasons and notes are personal data (industry.md P1 to P6).

## Decisions
1. A reason is optional ("No reason given"). The customer can close the question and keep the token. A note has at most 200 characters.
2. Only tokens customers cancel themselves are counted, on phone or computer, including tokens from an appointment check-in.
3. Admins see only the counts, with no list of notes. The note is kept with the token.
4. The branch manager is the organization admin. The dashboard shows each branch of their organization separately.
5. Five counts for today in the branch's local time, with 0 where there are none. No past days, percentages, waiting times or export.
6. Nobody can change a reason or note in the app after cancelling. Correction or erasure on request, outside the app, stays possible.
7. Reason and note are kept as long as their token record.
8. Customers are in India. The organization's admin answers data requests outside the app within 30 days.
9. The customer sees the suggested notice. Its sentence about who sees the data is adjusted to decision 3.
