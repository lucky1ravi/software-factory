# 2. The public search asks identity for the active boosts each time

Status: proposed

## Context
The boosts and the share are in identity ([decision 1](1-keep-boosts-next-to-the-invoices.md)). The public search in leasing needs them for every results page and every home's page. A new share counts for the next page that a visitor opens (REQ-10), and a boost is active from the moment of payment (REQ-4).

There are at most 40 active boosts, one for each company, and 20,000 visits a month. Today, services use direct calls for reading, and events for changes.

## Decision
For each search and each home's page, leasing calls identity once. The answer has the share, and the listing and end time of each active boost. Leasing waits at most 300 ms. If there is no answer, it uses the last one it has in memory, without the boosts that have ended since. If it has none, it shows the normal order without boosts.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Ask each time (chosen) | US$0 | The search gets a little slower, and boosts can be missing when identity is down | |
| Leasing keeps its own copy, updated by events | US$0 | The copy is up to 1.5 seconds behind, or more when events are stuck | It is faster and works without identity. But it needs a table, code for each event and a way to repair a wrong copy, and the next page after a change can still show the old share |
| Leasing reads identity's tables directly, in the same database | US$0 | A change in identity can break the public search | It is the fastest, but it breaks the rule that each service owns its tables, and needs a hole in row-level security |

## Consequences
- Good: a payment, an end or a new share counts on the very next page. There is no copy that can be wrong.
- Good: no new table or event in leasing.
- Bad: every search makes one more call, usually a few milliseconds.
- Bad: when identity is down and leasing has just restarted, paid homes aren't on top until identity is back.
- If the site grows to many times today's traffic, a copy by events can replace the call without changing the boosts themselves.
