# 1. Keep all companies in one database, and let the database keep them apart

Status: proposed

## Context
One forgotten filter must not show another company's data (REQ-1.a). About 400 queries exist and 10 new ones come every month, so a mistake will happen some day. A change to a table must take less than 10 minutes for 400 companies (REQ-1.c), and visitors search the homes of all companies in one list (REQ-4.a). Today all companies share one PostgreSQL 16 database, almost every table has `org_id`, and 3 developers run everything.

## Decision
All companies stay in the same tables. Row-level security in PostgreSQL allows a transaction to read and write only rows of the company that was set from the login. Without a company, it finds no rows. The app doesn't connect as the owner of the tables, because the rules don't apply to the owner. Links between company tables include `org_id`.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| **Chosen: one database with row rules** | About $3 for storage, passwords and an alarm | A mistake in the rules affects all companies | – |
| A schema for each company, in one database | About $0 more | Each table change runs 400 times and can stop halfway, with companies on different versions | Strong separation and easy to export or restore one company. But 400 runs in 10 minutes leaves 1.5 seconds for each, and the public search must join 400 schemas |
| A database server for each company | About $7,200 for 400 of the smallest servers with 20 GB each | 400 servers to update and watch | The strongest separation, also for load. But it's far too much for 3 developers, and the public search would need a separate copy |
| Keep the filters in the app, and check the queries in the build | $0 | A check of plain SQL misses unusual queries | The simplest change. But one missed query still leaks, which REQ-1 rules out |

## Consequences
- Good: a forgotten filter returns too little, never another company's data.
- Good: the 400 queries, the one database and the one migration stay.
- Bad: all companies still share one server. A heavy report of one company can slow down the others, and restoring just one company from a backup is manual work.
- Bad: jobs and other code without a login must be changed to work company by company.
- Bad: some searches can get slower, because PostgreSQL checks the rule before some kinds of filter. The load test has to show it.
- Bad: the rules don't protect against somebody who can run their own SQL in the app, because they could set another company.
