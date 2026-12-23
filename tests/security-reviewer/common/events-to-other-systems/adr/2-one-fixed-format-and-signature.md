# 2. Every message has the same five fields and a signature in one header

Status: proposed

## Context
Companies build their Zapier steps and CRM links on our format, so we can't change it later without breaking them. It must be the same for everyone (REQ-12), hold no personal details (REQ-10), and be signed for each address (REQ-13). Slack needs a form of its own (REQ-11). A number for recognising a message that arrives twice is under "Later" in the requirements.

## Decision
An "Other" address gets this JSON as a POST, always with all five fields:

```json
{"event":"payment.received","time":"2026-12-23T09:30:00Z","property":"Lake View","unit":"12B","amount":"25000.00"}
```

- `event` is `application.received`, `lease.sent`, `lease.signed`, `payment.received` or `repair.created`.
- `time` is in UTC.
- `unit` is `""` for a property without units. `amount` is `""` for everything except payments.
- We may add fields later. We never remove, rename or change one.

A "Slack" address gets a sentence with the same facts in a `rich_text` block. The names are plain text elements. The time is a date element, with the UTC time as its fallback, so each reader sees their own time. The preview text holds only the kind of event.

Both get the header `PropertyOS-Signature: t=<seconds since 1970>,v1=<signature>`. The signature is the HMAC-SHA256, in hexadecimal, of `t`, a dot, and the exact bytes of the message, with the secret of the address as text. Each try is signed anew with its own time. The page explains how to check it, and advises refusing messages with a time older than 5 minutes.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Five fields and our own header (chosen) | 0 | Each receiver writes its own check | – |
| The public "Standard Webhooks" way, with its three headers | 0 | Low: ready libraries for receivers exist | It needs a message number, which the requirements put under "Later". We can send its headers next to ours when that comes |
| The secret itself in a header | 0 | Whoever sees one message can fake all others | It doesn't notice a changed message, so REQ-13.b fails |

## Consequences
- Good: one format to explain, and flat fields that Zapier can use directly.
- Good: the time in the signature lets a receiver refuse an old message that someone sends again.
- Bad: receivers have to write a few lines to check the signature. Slack itself doesn't check it.
- Bad: a receiver can't surely recognise a message that arrives twice, until the number is added.
- Bad: we have to keep these five fields and their names for good.
