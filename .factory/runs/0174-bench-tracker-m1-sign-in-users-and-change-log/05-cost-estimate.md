# Monthly cost: Bench Tracker M1, sign-in, users and change log

This is a new app, so the table counts all of it. Later modules use the same servers. Prices are for Mumbai, checked on 2026-12-23, without tax.

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Environments on AWS | Production | Production and test | Production and test |
| Copies of the app (each half a vCPU and 1 GB) | 1 | 1 in each | 2 in production, 1 in test |
| Database in production | 1 zone, micro | 1 zone, micro | 2 zones, small |
| Public addresses: 2 for each load balancer, 1 for each copy | 3 | 6 | 7 |
| Traffic to the staff in GB | 1 | 3 | 20 |
| Logs in GB | 1 | 2 | 10 |
| Secrets, with the one for setup | 3 | 6 | 8 |

Developers and automatic tests use their own local PostgreSQL, which costs nothing. The sizes in the starter's `infra/` were not there to read; compare them before the first release.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Container CPU | 365 = 15.53 | 730 = 31.07 | 1,095 = 46.60 |
| Container memory | 730 = 3.40 | 1,460 = 6.80 | 2,190 = 10.19 |
| Load balancer | 730 = 17.45 | 1,460 = 34.89 | 1,460 = 34.89 |
| Load balancer capacity | 73 = 0.58 | 146 = 1.17 | 1,460 = 11.68 |
| Public IPv4 address | 2,190 = 10.95 | 4,380 = 21.90 | 5,110 = 25.55 |
| PostgreSQL db.t4g.micro | 730 = 15.33 | 1,460 = 30.66 | 730 = 15.33 |
| PostgreSQL db.t4g.small, two zones | 0 = 0.00 | 0 = 0.00 | 730 = 61.32 |
| PostgreSQL storage | 20 = 2.62 | 40 = 5.24 | 60 = 7.86 |
| PostgreSQL extra backups | 0 = 0.00 | 0 = 0.00 | 20 = 1.90 |
| File storage (S3) | 2 = 0.05 | 2 = 0.05 | 2 = 0.05 |
| Traffic through CloudFront | 1 = 0.11 | 3 = 0.33 | 20 = 2.18 |
| Requests through CloudFront | 5 = 0.06 | 10 = 0.12 | 50 = 0.60 |
| Logs (CloudWatch) | 1 = 0.67 | 2 = 1.34 | 10 = 6.70 |
| Alarm (CloudWatch) | 5 = 0.50 | 5 = 0.50 | 10 = 1.00 |
| Secret (Secrets Manager) | 3 = 1.20 | 6 = 2.40 | 8 = 3.20 |
| Container images (ECR) | 2 = 0.20 | 5 = 0.50 | 10 = 1.00 |
| Domain name zone (Route 53) | 1 = 0.50 | 1 = 0.50 | 1 = 0.50 |
| **Total** | 69.15 | 137.47 | 230.55 |

Uploads and downloads of the few screen files in S3 cost less than one cent and are left out. Switching the test environment off when nobody tests brings the expected cost closer to the low one.

## Not in the price list
- The yearly fee for a domain name, if a new one is bought: the person who manages our domains knows the price.
- A NAT gateway, only if the starter's `infra/` contains one: the person who runs our AWS account can look up its price.

## Compared with our limit
No monthly limit has been set in `standards.md`, so there is nothing to compare with; the person who approves this decides whether about US$ 137 a month is fine.
