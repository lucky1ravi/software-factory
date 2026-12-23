# Design: Send events to other systems

## In short
The workflow service, which already sends the emails and SMS, also sends the five events to the companies' addresses. Company administrators get one new page, with their addresses and the list of what was sent. It runs in the containers and the database that we have, and adds about US$0.45 a month. The biggest danger is an address that leads into our own network, so every try goes through one guarded sender. One limit to know: Slack takes about one message a second, so a burst of more than 60 events for one Slack address takes longer than a minute.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4, in the workflow service | Used today |
| Page | React 18, TypeScript and Tailwind, with the shared components | Used today |
| Events, waiting tries and the list | PostgreSQL 16 | Used today, and fast enough for some 10,000 messages a month |
| Hearing about events | The shared table `event_log` | Used today between the services |
| Key that encrypts the companies' secrets | AWS Secrets Manager | Our standard for keys |
| Sending over https | Apache HttpClient 5 | New, see below |

## New in the stack
- Apache HttpClient 5 (a library): REQ-8 fails without it, because Java's own HTTP client can't be told to connect to exactly the network address that we checked (adr/1-send-from-the-workflow-service.md)

## Parts
| Part | Today | After this |
| --- | --- | --- |
| workflow service | Sends notifications, emails and SMS | Also owns the addresses, the messages and the list, and does the sending |
| Event reader (new, in workflow) | – | Reads `event_log` with its own bookmark, apart from the notifications. Adds one waiting message for each address that is on and has this event chosen. Also follows plan changes and suspensions, in the same order |
| Sending job (new, in workflow) | – | Every second: picks what is due, sends it outside any transaction, and writes down the result |
| leasing service | Owns properties, applications and leases | Same. `event_log` gets "application arrived", "lease sent" and "lease signed by everyone", where they aren't there yet. It gives the names of property and unit |
| billing service | Owns rent and payments | Same. `event_log` gets "payment received" with the amount, only once the money is confirmed |
| maintenance service | Owns repairs | Same. `event_log` gets "repair created" |
| identity service | Owns plans, companies and the audit log | Same. The plans Growth and Enterprise get this feature, and `event_log` gets plan changes, suspensions and their end. The audit log also shows changes to addresses |
| gateway | Passes calls on | Also passes on the new calls |
| Front end, company administrator's part | Users, roles, settings | Also the page "Events to other systems" |

## Main flow
```mermaid
sequenceDiagram
  participant Billing
  participant Database
  participant Workflow
  participant Leasing
  participant Receiver
  Billing->>Database: Save the payment and its event together
  Workflow->>Database: Read new events, add one waiting message per address
  Workflow->>Database: Sending job picks the messages that are due
  Workflow->>Leasing: Names of property and unit (first try only)
  Workflow->>Database: Keep the exact content
  Workflow->>Workflow: Check where the address leads, sign the content
  Workflow->>Receiver: Send, wait 10 seconds at most
  alt Answer 200 to 299
    Workflow->>Database: Delivered, failures in a row back to 0
  else Anything else
    Workflow->>Database: Next try after 1 min, 5 min, 30 min, 2 h, 6 h
    Note over Workflow,Database: After the sixth: Failed. 20 failed in a row: address off
  end
```

## API
Every call below first checks three things in the workflow service: the caller has the role company administrator (403), the company is on Growth or Enterprise (403 with the reason "plan"), and the item belongs to their company (404, as if it doesn't exist).

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/event-addresses` | Company administrator | Gives all addresses with name, address, kind, events, on or off, and why it's off. Never the secret | 403 | REQ-1, REQ-5, REQ-6, REQ-18 |
| `POST /api/event-addresses` | Company administrator | Adds an address and switches it on. The reply holds the secret, this one time. The page makes the id, so that a repeated save can't add it twice | 400 with the field and reason: no name, no event, no kind, not https, not a web address, not found, or private network. 409 when this id is already saved | REQ-1, REQ-2, REQ-3, REQ-7, REQ-8, REQ-13 |
| `PUT /api/event-addresses/{id}` | Company administrator | Changes name, address and events | 400 as above, or when the kind is changed. The old values stay | REQ-2, REQ-3, REQ-4, REQ-7, REQ-8 |
| `POST /api/event-addresses/{id}/replace-secret` | Company administrator | Makes a new secret and shows it this one time. The page sends the date of the secret that it knows | 409 when somebody replaced it in the meantime | REQ-14 |
| `POST /api/event-addresses/{id}/switch-off` | Company administrator | Switches off and ends waiting messages as failed. Already off: nothing changes, and the reply is 200 | 403, 404 | REQ-16 |
| `POST /api/event-addresses/{id}/switch-on` | Company administrator | Switches on and sets the failures in a row to 0. Already on: nothing changes, and the reply is 200 | 403, 404 | REQ-17 |
| `GET /api/event-deliveries?before={id}` | Company administrator | Gives the list, newest first, 50 lines at a time, with result, answer code or reason, tries and exact content | 403 | REQ-5, REQ-19 |
| `POST /api/event-deliveries/{id}/send-again` | Company administrator | Makes one more try. The page sends the number of tries that it shows | 409 when it isn't failed, when the number of tries has changed, or when the address is off | REQ-20 |
| `POST` to the company's address (outgoing) | Sent by the workflow service | Sends the message in the format of adr/2-one-fixed-format-and-signature.md, with the header `PropertyOS-Signature` | Any answer outside 200 to 299 is a failed try | REQ-9 to REQ-13, REQ-15 |

## Easy to get wrong
- **An address that leads inside:** at saving and before every try, look up the name and refuse if any result isn't a normal public address. That covers private, loopback, link-local (Amazon's 169.254 addresses with our container's keys), shared (100.64), multicast and reserved ranges, for IPv4 and IPv6, and IPv4 hidden in IPv6. Then connect to exactly the result that was checked, not to a second lookup. Certificates are still checked against the name.
- **Ways around that check:** don't follow forwards, don't reuse open connections, and don't use a proxy. Keep only the answer code, never the answer's text. Saving only looks up the name and doesn't connect.
- **A slow receiver:** the 10 seconds cover everything, from the name lookup to the answer code, even if the receiver drips one byte at a time. At most 5 tries run at once for one address and 200 in all. No database connection is held while waiting. The job picks fairly per address, so one long queue can't hide the others.
- **Slack's own limit:** Slack takes about one message a second and refuses more with code 429. The job starts at most one per second for each Slack address. Without this, the autopay day could use up all six tries and switch the address off.
- **Special characters in Slack:** the name goes into a text element of a `rich_text` block, where Slack doesn't read `*`, `<` or `@channel` as commands. The short preview text holds no names. Test it in a real Slack channel.
- **The same event read twice:** one event and one address can have only one line; the database enforces it. The reader saves its lines and its bookmark in one transaction.
- **A container that stops halfway:** a picked message is reserved for 30 seconds. After that it's picked again. In this rare case the receiver can get it twice.
- **Off, on and plan changes while messages move:** every change locks the address first, then its messages. A late answer 200 still makes the line "Delivered"; a late failure never starts new tries. An event counts only if it happened after `on_since`, so nothing from the "off" time slips through.
- **Double clicks:** "Send again" works only if the number of tries is still what the page showed. So a second click does nothing, even when the first try has already failed.
- **A lost connection at saving:** the page keeps what was typed. If the reply got lost after saving, a repeated save gets 409; the page then says that the address is saved and that a new secret can be made. After a failed "Replace", the page reads the date of the secret again before it says what happened.
- **Secrets in the wrong place:** a Slack or Zapier address works like a password. Logs and the audit log show only its host name, such as hooks.slack.com, and never a secret or the full address.
- **The right role:** this permission isn't in the table of permissions that a company can change. The workflow service checks the role itself, because the separation by company in the database doesn't stop other staff of the same company.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| First try after an event | 95% in under 10 seconds, all within 1 minute, up to 60 events a minute for one address | 60 events in one minute to a test receiver |
| Same, while others hang | Still within 1 minute | 20 addresses that never answer, each with 100 waiting messages, and one that works |
| Slack in a burst | 300 events in about 5 minutes, none refused with 429 | Test receiver that refuses more than one a second |
| Page and list | 95% of calls in under 500 ms | List with 500,000 lines in the database |
| Saving a payment, lease, application or repair | The time that 95% of saves stay under grows by at most 50 ms compared with today, and no save fails because of a receiver | Load test with 500 saves of each kind, on the version of today and on the new one with the same data. For the new one, 20 addresses never answer |

## What I assumed
- About 10,000 messages a month: today's 40 companies and 6,000 homes, mostly rent payments, with a few addresses for each company.
- More than 60 events in one minute for one Slack address is rare, and then a few minutes' delay is fine. This differs from the "within 1 minute" of REQ-9, but Slack doesn't allow more.
- Where one of the five events, a plan change or a suspension isn't in `event_log` yet, its service adds it in the same transaction as the change. Each event carries its time and the ids that lead to the property and unit.
- Leasing already has a call for the names of property and unit, because notifications need them. If not, a small internal one is added. While leasing doesn't answer, the message waits, and this isn't counted as a try.
- The amount is a number in the currency of the company, without the currency's name. A field for it can be added later without breaking a receiver.
- On Starter or while suspended, the page shows only that Growth or Enterprise is needed, not the saved addresses or the list.
- Messages that end because the address was switched off, or because of the plan, don't count as failed deliveries in a row.
- When two administrators change the same address at once, the last one wins, and the audit log shows both.
- An address whose name can't be found on the internet is refused at saving.
- A try that is already on its way at the moment of a change can still arrive, up to 10 seconds later.

## Not needed now
- A message queue (SQS): the waiting messages are rows in PostgreSQL, and a job every second is enough for 10,000 a month.
- A service or container of its own for sending: see adr/1-send-from-the-workflow-service.md.
- One entry in Secrets Manager for each address: it would cost US$0.40 each. One key encrypts them all in the database.
- A table with every single try: the list needs only the number and the last result.
- Removing addresses, test messages, alerts, links, message numbers and deleting old lines: the requirements put them under "Later".

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The call to add, with its checks. The page keeps what was typed after an error, and has a text for an empty list |
| REQ-2 | The chosen events are kept with the address, and the event reader uses them. At least one is checked at saving |
| REQ-3 | The kind is a required choice at adding, and the call to change refuses another kind |
| REQ-4 | The call to change. Each try reads the address anew, so waiting tries use the changed one |
| REQ-5 | A fixed check of the role in every call, and row-level security between companies |
| REQ-6 | The plan check in every call. The event reader follows plan changes in order, stops waiting messages, and skips events from the time on Starter |
| REQ-7 | The check of the address at adding and changing |
| REQ-8 | The guarded sender: checked at saving and before each try, connects only to the checked result, never follows a forward |
| REQ-9 | Five kinds of events in `event_log`, read every 1.5 seconds and sent every second. Bursts to Slack are slower, see "What I assumed" |
| REQ-10 | The content is built from five fixed fields only, never by copying the event |
| REQ-11 | A Slack message with the sentence in a `rich_text` block. Slack shows the time in each reader's own time zone |
| REQ-12 | One JSON format with the same five fields in every message; a missing unit is an empty text |
| REQ-13 | An HMAC-SHA256 signature in a header, with a secret for each address that is shown only in the reply to adding |
| REQ-14 | The call to replace the secret. Each try is signed when it's sent, with the secret of that moment |
| REQ-15 | The sending job with the fixed pauses, 10 seconds for an answer, and limits for each address |
| REQ-16 | The call to switch off, which also ends waiting messages with the reason. Repeating it does no harm |
| REQ-17 | The call to switch on, which sets the count to 0 and `on_since` to now |
| REQ-18 | A count on the address, changed together with the result of a delivery. At 20 it's switched off with the reason. Tries by hand don't touch it |
| REQ-19 | The list with one line for each event and address, and the content kept exactly as it was sent |
| REQ-20 | The call to send again: one try with the same content, only for a failed line of an address that is on |
