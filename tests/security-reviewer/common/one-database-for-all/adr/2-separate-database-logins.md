# 2. Give our own team and visitors separate database logins with a fixed list of rights

Status: proposed

## Context
Two groups need something from all companies, so the rule from [ADR 1](1-one-database-with-row-rules.md) doesn't fit them. Our own team manages companies and looks for lost emails, but must not open company data, even when a developer forgets about it (REQ-2.b). Visitors see live homes of all companies, but no private column, even one that is added later (REQ-4.d). Today only the menu limits our team.

## Decision
The app uses three database logins: one for companies, one for our team and one for visitors. The last two have no right to tables with company data. They reach it only through two views with named columns and a few functions with one task each. New tables give them no rights. The server also refuses our team outside `/api/platform/`. The build compares all rights with a fixed list.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| **Chosen: three logins in the same app** | $1.20 for three passwords | A careless change to one of the views could show too much | – |
| One database login, and the server checks the role on every call | $0 | One forgotten check, or one query with too many columns, leaks data | Less to set up, and refusing by default covers most cases. But a query for our team or visitors could still reach every table |
| A separate app with its own small database, with copies of live homes and masked emails | About $31 for one container and the smallest database | The copy falls behind or stops | The strongest separation, and visitors can't slow down companies. But an unpublished home could stay visible (REQ-4.b), and 3 developers have a second app to run |

## Consequences
- Good: forgetting something leads to "permission denied", not to a leak.
- Good: the public answer changes only when somebody changes the view on purpose.
- Good: listings are always current, without a copy.
- Bad: a new feature for our team or visitors needs a migration for its rights, and a change to the fixed list.
- Bad: the views and functions run with the owner's rights, so each change to them needs a careful review.
- Bad: support is slower, because our team can't look at a company's leases to help. The company has to describe or show the problem.
- Bad: three groups of connections need more database connections than one. The groups for our team and visitors stay small (2 and 5 for each container).
