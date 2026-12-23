# Monthly cost: choose a new password by yourself

Only what this work adds. The app and its database stay as they are.

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Emails for this: links, and notices to owners and admins | 100 | 600 | 3,000 |
| Other notifications of the app that also go out by email once it's on | 0 | 30,000 | 150,000 |
| All emails a month | 100 | 30,600 | 153,000 |

- Expected notifications: 500 tokens a day, 2 emails each, 30 days. High is five times as much. Low means that they stay off, or were already on.
- Emails go through Amazon SES, our standard. Whoever runs the app may use another mail server.
- The new tables and the log entries are so small that they don't change the bill.
- The second copy of the app that is planned for next year isn't part of this work, so its cost isn't counted.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Emails (SES) | 0.1 = 0.01 | 30.6 = 3.06 | 153 = 15.30 |
| **Total** | 0.01 | 3.06 | 15.30 |

## Not in the price list
None

## Compared with our limit
There is no limit yet, and the expected cost is about US$3 a month, of which the password emails are only US$0.06.
