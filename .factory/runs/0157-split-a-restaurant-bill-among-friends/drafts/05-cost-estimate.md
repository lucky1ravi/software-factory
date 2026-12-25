# Monthly cost: Bill Splitter

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Times the page is opened, test and production together | 100 | 1,000 | 10,000 |
| Size of the page per opening, compressed | 0.2 MB | 0.2 MB | 0.2 MB |
| Requests per opening | 4 | 4 | 4 |
| Files kept in S3 | 0.01 GB | 0.05 GB | 0.1 GB |
| Files uploaded for new versions | 20 | 100 | 400 |

To be careful, I count every request as a download from S3 too, although CloudFront answers most of them itself. The page size is an estimate, because the page isn't built yet.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Traffic through CloudFront | 0.02 = 0.002 | 0.2 = 0.022 | 2 = 0.218 |
| Requests through CloudFront | 0.04 = 0.000 | 0.4 = 0.005 | 4 = 0.048 |
| File storage (S3) | 0.01 = 0.000 | 0.05 = 0.001 | 0.1 = 0.003 |
| File uploads (S3) | 0.02 = 0.000 | 0.1 = 0.001 | 0.4 = 0.002 |
| File downloads (S3) | 0.04 = 0.000 | 0.4 = 0.000 | 4 = 0.002 |
| **Total** | 0.002 | 0.029 | 0.273 |

## Not in the price list
- GitHub Actions minutes for tests and delivery. The person who manages our GitHub account can see whether they fit in our plan.

## Compared with our limit
`standards.md` sets no limit yet; even the high case is under US$ 1 a month.
