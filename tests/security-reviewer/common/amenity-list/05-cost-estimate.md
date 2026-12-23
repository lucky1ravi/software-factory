# Monthly cost: Amenities from a list

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Visits to the public site a month | 10,000 | 20,000 | 100,000 |
| Extra calls for each visit, for the filter's list | 1 | 1 | 1 |
| Extra data for each visit, for icons and names | 10 KB | 20 KB | 40 KB |
| Extra data in the database | 5 MB | 10 MB | 50 MB |

The extra calls of 300 staff are too few to count. The database has at least 20 GB today, so the extra data fits in and costs nothing more.

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| Requests through CloudFront | 1 = 0.01 | 2 = 0.02 | 10 = 0.12 |
| Traffic through CloudFront | 0.1 = 0.01 | 0.4 = 0.04 | 4 = 0.44 |
| **Total** | 0.02 | 0.06 | 0.56 |

## Not in the price list
None

## Compared with our limit
There is no limit yet, and this adds less than US$1 to the US$220 that PropertyOS costs a month today.
