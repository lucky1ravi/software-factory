# 2. Workflow has the look saved by a direct call to identity before it shows the details

Status: proposed

## Context
Each look at a message's details must be in the company's audit log. If the record can't be saved, the details must stay hidden (REQ-7.c). The message belongs to workflow and the audit log belongs to identity. Today services use direct calls only for reading. Changes go through `event_log`, which other services read every 1.5 seconds. The sender doesn't learn whether the other service managed to save.

## Decision
Workflow reads the entry, and then calls identity directly to save the look. Identity saves it in one transaction and answers. Only then does workflow return the details. Without a "saved" within 3 seconds, the details stay hidden. The `lookId` makes sure that a repeated call saves one record.

This is an exception to the rule for changes, for this one call only.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Write an event into `event_log`, then show the details | US$0 | The event is safe, but if identity fails to save it, the details were already shown. An old identity version could skip the unknown event | It's our usual way and works while identity is down, but it can't promise REQ-7.c |
| Write an event, and wait until identity confirms it | US$0 | Up to 1.5 seconds of waiting or more, and a second path for the confirmation | It keeps the promise, but with more parts than one call |
| Workflow writes into identity's table itself | US$0 | Two services depend on the same table, and either can break it | It's one transaction, but breaks the rule that each service owns its tables |

## Consequences
- Good: no details without a record in the audit log.
- Good: if identity still runs an old version, the call fails and the details stay hidden.
- Bad: when identity is down, nobody can see details.
- Bad: if the connection breaks after saving, the log has a record of a look at details that never appeared. We prefer one record too many to one too few.
- Bad: there is now one direct call that changes data. The code must say why, so that nobody copies it without a need.
