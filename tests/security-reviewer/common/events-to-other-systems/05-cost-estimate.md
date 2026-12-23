# Monthly cost: Send events to other systems

Only what this work adds to today's US$220 or so.

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Messages a month | 3,000 | 10,000 | 60,000 |
| Tries a month | 3,300 | 15,000 | 200,000 |
| Traffic for each try, with the secure connection | 8 KB | 8 KB | 8 KB |
| Logs for each try | 1 KB | 1 KB | 1 KB |
| Lines in the list after one year, 2 KB each | 36,000 | 120,000 | 720,000 |

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Secret (Secrets Manager) | 1 = 0.40 | 1 = 0.40 | 1 = 0.40 |
| PostgreSQL storage | 0.072 = 0.01 | 0.24 = 0.03 | 1.44 = 0.19 |
| Traffic without CloudFront | 0.026 = 0.00 | 0.12 = 0.01 | 1.6 = 0.17 |
| Logs (CloudWatch) | 0.003 = 0.00 | 0.015 = 0.01 | 0.2 = 0.13 |
| **Total** | 0.41 | 0.45 | 0.89 |

The storage is counted as after one year. It grows slowly, because the list has no end date. The containers and the database stay the same size.

## Not in the price list
None

## Compared with our limit
There is no limit yet; this adds about 0.2% to today's US$220 a month.
