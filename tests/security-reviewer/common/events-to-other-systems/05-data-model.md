# Data: Send events to other systems

The workflow service owns all three tables. Each row carries its company, and row-level security hides the other companies, as everywhere in the app.

## Tables
### webhook_address (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key, made by the page |
| company_id | uuid | Required. Row-level security |
| name | text | Required, not empty |
| url_encrypted | bytea | Required. Encrypted, because a Slack or Zapier address works like a password |
| kind | text | `slack` or `other`. Never changes |
| events | text[] | At least one of `application.received`, `lease.sent`, `lease.signed`, `payment.received`, `repair.created` |
| secret_encrypted | bytea | Required. 32 random bytes, encrypted with AES-GCM and the key from Secrets Manager |
| secret_created_at | timestamptz | Required. Changes when the secret is replaced |
| is_on | boolean | Required, starts as true |
| on_since | timestamptz | Required. Only events from this moment on are sent |
| off_reason | text | Empty while on. `by_person` or `20_failed` |
| failed_in_a_row | integer | Required, starts at 0. Doesn't change for tries by hand |
| created_at | timestamptz | Required |

### webhook_delivery (new)
One line for each event and address.

| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Primary key, counts up. Gives the order of the list |
| company_id | uuid | Required. Row-level security. Index with id, for the list |
| address_id | uuid | Required, points to webhook_address |
| event_id | same as the id in `event_log` | Unique together with address_id, so an event that is read twice gives one line |
| event_type | text | Required, one of the five |
| event_time | timestamptz | Required, when it happened |
| source_ids | jsonb | Ids that lead to the property and unit. No personal details |
| amount | numeric(12,2) | Only for payments |
| content | text | Exactly what is sent. Empty until just before the first try, then never changes. Text and not jsonb, because jsonb would change the order and spaces |
| result | text | `waiting`, `delivered` or `failed` |
| by_hand | boolean | True while the try that waits was asked for by hand |
| tries | integer | Required, starts at 0. Goes up when a try has ended |
| answer_code | integer | Code of the last try. Empty when there was no answer |
| reason | text | Why the last try or the delivery failed: `no_answer`, `answer_code`, `internal_network`, `forwarded`, `not_found`, `switched_off`, `plan` or `property_gone` |
| next_try_at | timestamptz | Empty when nothing waits. Index on it for `waiting` lines only |
| reserved_until | timestamptz | Empty, or 30 seconds ahead while a try runs |

### webhook_company (new)
| Column | Type | Rules |
| --- | --- | --- |
| company_id | uuid | Primary key. Row-level security |
| allowed | boolean | True on Growth and Enterprise, unless suspended. Set when the first address is added, then by the plan events in `event_log`, in their order |

## Migration
1. Add the three empty tables with their rules, indexes and row-level security. The old version doesn't know them, so both versions can run at the same time.
2. Put the new encryption key into Secrets Manager and let the workflow container read it. The old version doesn't use it.
3. Release leasing, billing, maintenance and identity, which write the missing events into `event_log`. The other services skip kinds that they don't know; check this before the release. The changes themselves are saved as before.
4. Release the workflow service. Its new bookmark starts at the newest event, so nothing old is sent. An old copy that still runs goes on with the notifications and its own bookmark.
5. Add the feature to the plans Growth and Enterprise, then release the gateway and the page. Nobody can add an address before this, so until now nothing is sent. The old page works as before.

## Going back
Release the old versions in the opposite order. They ignore the new tables, the new kinds of events and the key. Sending stops, and everything else works. The tables stay, so the addresses are still there for the next attempt. Before the workflow service is released again, move its bookmark to the newest event and end the waiting messages as failed. Otherwise old events would be sent late.

## Personal data
- `content` and `amount`: the event, time, property, unit and, for payments, the amount. No names or contact details. Still, someone who knows who lives in a unit can tell whose payment it was.
- The property name is free text by the staff. If they put a person's name in it, that name is sent too.
- The lines have no end date, as the requirements say. Deleting them after a fixed time is under "Later".
- Who changed an address and when: in the audit log, as for other changes, with the host name only.
