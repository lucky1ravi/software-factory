# 1. The workflow service sends the events itself, through one guarded sender

Status: proposed

## Context
Companies type in the addresses that our servers then call. A wrong or bad address could lead into our own network, to the database, the other services or the keys of a container (REQ-8). A public name can also lead to a different place a moment after we checked it. We expect about 10,000 messages a month. The workflow service already sends emails and SMS and reads `event_log`, but it runs inside our network.

## Decision
The workflow service sends the messages. All of them go through one sender, and no other code calls a company's address. The sender looks up the name, refuses anything that isn't a normal public address, and connects to exactly the result that it checked. It doesn't follow forwards, doesn't reuse connections, and keeps only the answer code.

This needs the library Apache HttpClient 5, because it lets us supply the checked result for the connection. Java's own client does its own second lookup, and that would open the gap again.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| The workflow service with a guarded sender (chosen) | About 0 | A mistake in the check opens our network | – |
| A Lambda function outside our network makes the call | About 0.15 for 15,000 tries of 1 second with 0.5 GB | Low: it can't reach our network at all | The safest of the three. But it's a new kind of part to build, release and watch, and REQ-8 still needs the same check, to refuse such addresses with a reason |
| A container of its own as the only way out | About 13.12 (0.25 vCPU, 0.5 GB, one public address) | Low, if its network rules are right | One more service to run, and it needs the same check |

## Consequences
- Good: nothing new to run, and the events use the job, the database and the release that we have.
- Good: the safety is in one small piece of code that can be tested on its own.
- Bad: the check in our code is the only wall. If it has a mistake, a company's address can reach our network. So it needs tests for every blocked range, for a name that changes its target, and for forwards, and a security review before the release.
- Bad: one more library to keep up to date.
- Moving the sender to Lambda later is possible without changing anything for the companies.
