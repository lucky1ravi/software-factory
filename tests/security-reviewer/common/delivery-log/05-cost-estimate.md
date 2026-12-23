# Monthly cost: Message delivery log

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Emails and SMS a month (the same as without this work) | 10,000 | 30,000 | 100,000 |
| Entries at a time (90 days) | 30,000 | 90,000 | 300,000 |
| Space for the entries, at 1 KB each with indexes | 0.03 GB | 0.09 GB | 0.3 GB |
| Extra requests a month: page and failure reports | 500 | 2,000 | 10,000 |

Only what this work adds is counted. The containers and the database stay the same size.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| PostgreSQL storage | 0.03 = 0.00 | 0.09 = 0.01 | 0.3 = 0.04 |
| Requests through CloudFront | 0.05 = 0.00 | 0.2 = 0.00 | 1 = 0.01 |
| **Total** | 0.00 | 0.01 | 0.05 |

## Not in the price list
- Amazon SNS, for the failure reports from SES: about 200 to 5,000 reports a month. Whoever runs our AWS account can look up the price and add it to `scripts/update_prices.py`.
- Reports from the SMS provider, if it charges for them. Whoever manages the contract with the provider can find out.

## Compared with our limit
There is no limit yet, and this adds about US$0.01 to today's US$220 a month, plus the two items without a price.
