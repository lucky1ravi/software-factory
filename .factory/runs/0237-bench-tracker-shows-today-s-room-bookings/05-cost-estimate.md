# Monthly cost: Today's room bookings in Bench Tracker

Only what this work adds, for both apps together.

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Times the page is opened a month | 300 | 3,000 | 30,000 |
| Size of one list | 15 KB | 15 KB | 100 KB |
| Trips through CloudFront for each opening (one for each app) | 2 | 2 | 2 |
| New secrets (one in each app) | 2 | 2 | 2 |

The call record grows by less than 100 MB a year at the expected use and fits in the storage that is there.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Secret (Secrets Manager) | 2 = 0.80 | 2 = 0.80 | 2 = 0.80 |
| Requests through CloudFront | 0.06 = 0.00 | 0.6 = 0.01 | 6 = 0.07 |
| Traffic through CloudFront | 0.009 = 0.00 | 0.09 = 0.01 | 6 = 0.65 |
| **Total** | 0.80 | 0.82 | 1.52 |

## Not in the price list
None

## Compared with our limit
`standards.md` sets no monthly limit yet, and this adds less than US$2 a month even at high use.
