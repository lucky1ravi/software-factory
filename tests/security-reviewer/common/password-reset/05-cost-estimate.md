# Monthly cost: Choose a new password by yourself

## What I assumed
The requirements have no numbers. This is a small installation with about 5,000 accounts and 20,000 visits a month.

| What | Low | Expected | High |
| --- | --- | --- | --- |
| Emails with a link | 100 | 500 | 5,000 |
| Notices to owners and admins | 100 | 500 | 5,000 |
| Existing notifications that also go out once email is on, about 2 for each visit | 5,000 | 40,000 | 400,000 |
| All emails a month | 5,200 | 41,000 | 410,000 |

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Emails (SES) | 5.2 = 0.52 | 41 = 4.10 | 410 = 41.00 |
| **Total** | 0.52 | 4.10 | 41.00 |

The reset itself costs 0.02, 0.10 or 1.00 of this. The rest is there only if the same switch also turns on the existing notifications by email. The new rows and log lines are too small to count, and the app needs no larger machine.

## Not in the price list
None

## Compared with our limit
No limit is set yet, so there is nothing to compare with.
