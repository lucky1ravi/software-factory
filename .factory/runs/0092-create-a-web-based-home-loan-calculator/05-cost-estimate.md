# Monthly cost: Loan Calculator

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Visits a month | 30 | 100 | 10,000 |
| Traffic, at 0.3 MB a visit | 0.009 GB | 0.03 GB | 3 GB |
| Requests, at 5 a visit | 150 | 500 | 50,000 |
| Releases a month, at 10 files each | 1 | 4 | 30 |
| Stored files, with old versions and the Terraform state | 0.01 GB | 0.05 GB | 0.5 GB |

To be careful, every request also counts as a download from S3. PDF and Excel files are made in the browser and cause no traffic.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Traffic through CloudFront | 0.009 = 0.00 | 0.03 = 0.00 | 3 = 0.33 |
| Requests through CloudFront | 0.015 = 0.00 | 0.05 = 0.00 | 5 = 0.06 |
| File storage (S3) | 0.01 = 0.00 | 0.05 = 0.00 | 0.5 = 0.01 |
| File uploads (S3) | 0.01 = 0.00 | 0.04 = 0.00 | 0.3 = 0.00 |
| File downloads (S3) | 0.015 = 0.00 | 0.05 = 0.00 | 5 = 0.02 |
| **Total** | 0.00 | 0.00 | 0.42 |

The low and expected totals are less than 1 US cent, not exactly zero. Anyone can open the address, so very heavy traffic from strangers would cost more: about US$ 0.11 for each extra GB.

## Not in the price list
- GitHub Actions minutes for tests and releases. The owner of our GitHub account can see whether they fit in the current plan.

## Compared with our limit
`standards.md` sets no monthly limit yet, so there is nothing to compare with.
