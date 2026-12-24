# Monthly cost: To-do list

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Openings of the page a month | 60 | 1,000 | 40,000 |
| Files for each opening, nothing cached | 3 files, 100 KB | 3 files, 100 KB | 3 files, 100 KB |
| Releases a month, 5 files each | 1 | 4 | 20 |
| Files kept in S3, with old versions | 0.001 GB | 0.01 GB | 0.05 GB |

I count every request as if CloudFront had to fetch the file from S3. The real cost is lower.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| File storage (S3) | 0.001 = 0.00 | 0.01 = 0.00 | 0.05 = 0.00 |
| File uploads (S3) | 0.005 = 0.00 | 0.02 = 0.00 | 0.1 = 0.00 |
| File downloads (S3) | 0.018 = 0.00 | 0.3 = 0.00 | 12 = 0.05 |
| Traffic through CloudFront | 0.006 = 0.00 | 0.1 = 0.01 | 4 = 0.44 |
| Requests through CloudFront | 0.018 = 0.00 | 0.3 = 0.00 | 12 = 0.14 |
| **Total** | 0.00 | 0.01 | 0.63 |

## Not in the price list
- CloudFront for visitors outside India: the listed prices are for India. Whoever manages the AWS account can look it up on Amazon's price page.
- GitHub Actions minutes: whoever manages the GitHub account can say whether the current plan covers them.

## Compared with our limit
No limit is set yet, and even the high case stays below US$1 a month.
