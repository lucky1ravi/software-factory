# Monthly cost: Keep every company's data to itself

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Visits to the public site a month | 1,000 | 20,000 | 100,000 |
| Traffic for each visit | 2 MB | 2 MB | 2 MB |
| Requests for each visit, of which 10 are photos | 30 | 30 | 30 |
| New indexes and columns in the database | 2 GB | 10 GB | 30 GB, in two zones |
| New logs | 0.1 GB | 1 GB | 5 GB |
| New database passwords | 3 | 3 | 3 |

- Only what this work adds is counted. The database server and the containers stay as they are; the load test shows whether they are still large enough.
- Visitor traffic is counted as if it were all new. If the public site already has these visitors, the cost is lower.
- Once, not monthly: a test database with 300 GB for one day (db.t4g.large) costs about $5.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Secret (Secrets Manager) | 3 = 1.20 | 3 = 1.20 | 3 = 1.20 |
| PostgreSQL storage | 2 = 0.26 | 10 = 1.31 | 60 = 7.86 |
| Alarm (CloudWatch) | 1 = 0.10 | 1 = 0.10 | 1 = 0.10 |
| Traffic through CloudFront | 2 = 0.22 | 40 = 4.36 | 200 = 21.80 |
| Requests through CloudFront | 3 = 0.04 | 60 = 0.72 | 300 = 3.60 |
| Logs (CloudWatch) | 0.1 = 0.07 | 1 = 0.67 | 5 = 3.35 |
| File downloads (S3) | 1 = 0.00 | 20 = 0.08 | 100 = 0.40 |
| **Total** | 1.89 | 8.44 | 38.31 |

## Not in the price list
None

## Compared with our limit
There is no limit yet; the expected $8.44 a month is small, and most of it depends on the number of visitors.
