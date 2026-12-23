# Monthly cost: Keep files out of the database

This counts only what the work adds, one year after the change. Storage starts near zero and grows by about 3 GB a month in the expected case.

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| New files a day | 30 | 60 | 180 |
| Average size of a file | 1.6 MB | 1.6 MB | 4 MB |
| Files in S3 after one year | 17 GB | 34 GB | 263 GB |
| Uploads a month | 913 | 1,825 | 5,475 |
| New files opened a month | 50,000 | 100,000 | 300,000 |

The expected case counts all 90,000 looks at photos, and 10,000 looks at documents. In fact, some of them are for old files in the database, which cost nothing here.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| File storage (S3) | 17 = 0.43 | 34 = 0.85 | 263 = 6.58 |
| File uploads (S3) | 0.913 = 0.00 | 1.825 = 0.01 | 5.475 = 0.03 |
| File downloads (S3) | 5 = 0.02 | 10 = 0.04 | 30 = 0.12 |
| **Total** | 0.45 | 0.90 | 6.73 |

Files go to visitors in the same way as today, so that traffic adds nothing. Deleted files that are kept for about 38 days are too few to change the total.

## Not in the price list
- Traffic between S3 and the containers: I assumed that it's free within Mumbai. If the containers go through a NAT gateway, it may cost extra. Whoever looks after the AWS account can check this, and also that the S3 gateway endpoint, which avoids it, is free.

## Compared with our limit
There is no limit yet; $0.90 a month is less than the $4.45 that 34 GB of extra PostgreSQL storage would cost.
