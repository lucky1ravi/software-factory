# Monthly cost: Room Booking

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| People | 20 | 50 | 300 |
| Bookings a week | 30 | 100 | 600 |
| Containers, always on | 1 with 0.5 vCPU and 1 GB | 1 with 0.5 vCPU and 1 GB | 1 with 1 vCPU and 2 GB |
| Public addresses: 2 for the load balancer, 1 for the container | 3 | 3 | 3 |
| Database storage | 20 GB | 20 GB | 40 GB |
| Traffic to the people | 1 GB | 2 GB | 10 GB |
| Logs | 0.1 GB | 1 GB | 5 GB |
| Secrets: the database password and the manager's first password | 2 | 2 | 2 |

Backups of 7 days should fit in the free amount, because the database is very small.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Container CPU | 365 = 15.53 | 365 = 15.53 | 730 = 31.07 |
| Container memory | 730 = 3.40 | 730 = 3.40 | 1,460 = 6.80 |
| Load balancer | 730 = 17.45 | 730 = 17.45 | 730 = 17.45 |
| Load balancer capacity | 7 = 0.06 | 73 = 0.58 | 365 = 2.92 |
| Public IPv4 address | 2,190 = 10.95 | 2,190 = 10.95 | 2,190 = 10.95 |
| PostgreSQL db.t4g.micro | 730 = 15.33 | 730 = 15.33 | 0 = 0.00 |
| PostgreSQL db.t4g.small | 0 = 0.00 | 0 = 0.00 | 730 = 30.66 |
| PostgreSQL storage | 20 = 2.62 | 20 = 2.62 | 40 = 5.24 |
| Traffic without CloudFront | 1 = 0.11 | 2 = 0.22 | 10 = 1.09 |
| Logs (CloudWatch) | 0.1 = 0.07 | 1 = 0.67 | 5 = 3.35 |
| Secret (Secrets Manager) | 2 = 0.80 | 2 = 0.80 | 2 = 0.80 |
| Container images (ECR) | 1 = 0.10 | 1 = 0.10 | 3 = 0.30 |
| Domain name zone (Route 53) | 1 = 0.50 | 1 = 0.50 | 1 = 0.50 |
| **Total** | 66.92 | 68.15 | 111.13 |

## Not in the price list
- The certificate for HTTPS on the load balancer. Whoever looks after our AWS account can confirm the price.
- Build minutes in GitHub Actions. Whoever looks after our GitHub account can see whether our plan covers them.
- A domain name, if the company has none to use. Whoever manages our domains can find out the price.

## Compared with our limit
No limit is set in `standards.md`, so there is nothing to compare the expected US$ 68.15 with.
