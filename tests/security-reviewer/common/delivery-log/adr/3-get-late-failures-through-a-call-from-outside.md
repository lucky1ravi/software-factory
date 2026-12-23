# 3. SES and the SMS provider report late failures by calling our app

Status: proposed

## Context
SES first accepts an email. Only seconds or hours later does it learn that the address doesn't exist. The entry must then change from "Sent" to "Failed", with the reason (REQ-1.b, REQ-2.a). SES can't call our app itself. It hands its reports to another AWS service. I expect a few hundred reports a month. As far as the code map says, nothing collects them today.

## Decision
SES gives its failure reports to an Amazon SNS topic, and SNS calls workflow through the gateway. Workflow checks the signature and that it's our own topic. The SMS provider calls a second address, with its own proof. Both reports carry the id of our entry, so that we find it even when the report is faster than we are.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| SNS puts the reports into an SQS queue, and workflow collects them | About US$0.05 for 130,000 requests to the queue, plus SNS | Low. Reports wait for days if our app is down, and no address is open to the internet for emails | It's the sturdier way, but adds a second new service for a few hundred reports. The SMS provider most likely needs an open address anyway |
| Read the bounce emails that SES can send to a mailbox | Not in the price list: a mailbox | Each mail server words them differently, so finding the entry and the reason is guesswork | Too unreliable for REQ-2 |

## Consequences
- Good: only one new service, and a failure shows up within a minute after it's reported.
- Good: emails and SMS work in the same way.
- Bad: two addresses are open to the internet. If the check of the sender is wrong, strangers could mark messages as failed.
- Bad: SNS stops trying after about an hour. If our app is down for longer, those entries keep saying "Sent".
- Bad: we don't know yet what the SMS provider offers. If it can't call us, late SMS failures need another way.
