# 1. Shared and company amenities live in one table in the leasing service

Status: proposed

## Context
There is a shared list for all 40 companies, and each company can add its own amenities (REQ-1, REQ-2, REQ-6, REQ-7). Until now each row in the database carries its company, and row-level security hides all others. A shared amenity has no company, so it doesn't fit that rule. The property form, the public search and the filter need both kinds together. The leasing service owns the properties and the public search, while the identity service owns the settings of the platform administrator.

## Decision
The leasing service owns one table `amenity`. A row without a company is shared, and a row with a company belongs to it. Row-level security lets a company read shared rows and its own, and write only its own. Only the platform administrator writes shared rows.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| One table in leasing (chosen) | 0 | A mistake in the rule for shared rows could show one company's amenities to another | Chosen |
| Two tables in leasing, one shared and one for companies | 0 | Low for the wall between companies, because the usual rule stays as it is | A good second choice. But each pick then points to one of two tables, and the form, the filter and the home's page all have to join both |
| The shared list as a product default in the identity service | 0 | The list and the picks can disagree, because they are in different services | It fits the platform administrator's settings. But leasing needs a call to another service to check a save, and can't join the names in the public search |
| A copy of the shared list for each company | 0 | Copies drift apart | Keeps the usual rule. But each change has to reach 40 companies, and each new company needs a copy |

## Consequences
- Good: a new shared amenity is there for every company at once, also for companies that come later.
- Good: a pick points to one table, so the queries stay short.
- Bad: this table is an exception to "each row carries its company". Its security rules need their own tests with two companies, a visitor and the platform administrator.
- Bad: the platform administrator now also has a page that talks to the leasing service, not only to identity.
