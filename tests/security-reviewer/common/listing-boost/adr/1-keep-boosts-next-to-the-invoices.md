# 1. Boosts live in the identity service, next to the PropertyOS invoices

Status: proposed

## Context
A boost touches two services. Identity owns the PropertyOS invoices, the settings, the users and the audit log. Leasing owns the listings and the public search. Each service owns its own tables, and changes between services arrive through `event_log` after up to 1.5 seconds, sometimes twice.

A boost and its invoice must always agree. They are made together (REQ-2), the boost starts the moment the invoice is paid (REQ-4), and they are cancelled together (REQ-5). Two purchases at the same moment may give only one boost and one invoice (REQ-6). Moving this data to another service later would be hard, because money depends on it.

## Decision
Identity owns the table `boost`. Buying, starting and cancelling each change the boost, the invoice and the audit log in one transaction. Before a purchase, identity asks leasing whether the listing belongs to the company and is live.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Boosts in identity (chosen) | US$0 | The search needs data from another service | |
| Boosts in leasing, next to the listings | US$0 | The boost and the invoice can disagree for a moment, or longer when an event is stuck | The search would be simpler, with everything in one place. But buying, paying and cancelling would each need events in both directions, and a repair for when one half fails |
| A boost service of its own | About US$19 for one more container (0.5 vCPU, 1 GB) | The same as in leasing, and one more thing to run | It would keep boosts neatly apart, but no requirement needs it |

## Consequences
- Good: money and boost can't disagree. The rule "one boost at a time" is one lock in one database transaction.
- Good: prices, company administrators and the audit log are already there.
- Bad: identity now knows something about listings, and has one more job to do.
- Bad: the public search must get the active boosts from identity ([decision 2](2-ask-identity-for-active-boosts.md)).
- Bad: nobody can buy a boost while leasing is down.
