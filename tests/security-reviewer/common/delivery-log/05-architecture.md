# Design: Message delivery log

## In short
The workflow service saves one entry for each email and SMS that it sends, and platform administrators get a new page that lists them. Details are shown only after the identity service has saved the look in the company's audit log. Everything runs in today's services and database, and adds about US$0.01 a month, plus one small AWS service whose price isn't in our list. What could go wrong most easily is a failure that is reported after sending: it needs a new link from Amazon SES, and the same from our SMS provider, which no file names.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4, in the workflow and identity services and the gateway | Used today |
| Database | PostgreSQL 16 with row-level security | Used today |
| Deleting old entries | A job at fixed times in the workflow service, with the database lock | Used today |
| Front end | React 18, TypeScript and Tailwind, in the platform administrator's part | Used today |
| Emails | Amazon SES | Used today |
| Setup and delivery | Terraform and GitHub Actions | Used today |

## New in the stack
- Amazon SNS (AWS's notice service): REQ-1.b and REQ-2.a fail without it, because SES accepts an email first and reports a wrong address only later, and SES can't call our app itself (adr/3-get-late-failures-through-a-call-from-outside.md).
- The AWS SDK's module that checks SNS messages: REQ-1.b isn't safe without it, because anyone on the internet could otherwise mark messages as failed (adr/3-get-late-failures-through-a-call-from-outside.md).

## Parts
| Part | Today | After this |
| --- | --- | --- |
| workflow service | Sends notifications, emails and SMS. Doesn't show what was sent | Also saves an entry for each email and SMS, takes in failure reports, serves the list and the details, and deletes entries after 90 days |
| identity service | Owns companies, users and the audit log | Also saves a look in the audit log of the message's company, and returns it when that log is read |
| gateway | Passes calls to the services | Also passes on the two page calls and the two failure reports. The internal call isn't reachable from outside |
| Front end, platform administrator's part | Companies, plans, Subscription payments | Also has the page "Message log" |
| Front end, audit log page | Shows who changed what | Also shows who saw a message's details, when and why |
| PostgreSQL | Keeps companies apart with row-level security | Also has the table `message_log` and a narrow role that can read across companies in that table only (adr/1-keep-the-log-in-workflow-behind-a-narrow-role.md) |
| Amazon SES | Sends emails | Also reports emails that failed later |

**How an entry gets its result.** Just before sending, workflow saves the entry as "pending", in a short transaction of its own. It gives the entry's id to SES or the SMS provider. After sending, it changes "pending" to "sent" or "failed". A later report changes the entry with that id to "failed". The list leaves out "pending", which normally lasts under a second.

**What the page does.** It shows entries as a table on a computer and as cards on a phone. It has a search field, a switch for failed messages and a "Load more" button. It keeps details only in its memory, so a reload hides them.

## Main flow
```mermaid
sequenceDiagram
  participant A as Platform administrator
  participant W as workflow service
  participant I as identity service
  participant P as SES or SMS provider
  W->>W: Save the entry as "pending"
  W->>P: Send, with the entry's id
  P-->>W: Accepted
  W->>W: Change "pending" to "sent"
  P->>W: Later: this one failed, and why
  W->>W: Mask the reason, change to "failed"
  A->>W: Open the page
  W->>I: Read company names
  W-->>A: 50 entries, recipients masked, no subjects
  A->>W: Show details, with a reason
  W->>W: Read the entry
  W->>I: Save this look for the message's company
  alt Saved
    I-->>W: Saved
    W-->>A: Full recipient and subject
  else Not saved, or no answer in 3 seconds
    W-->>A: "That didn't work", details stay hidden
  end
```

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/platform/messages?company=&failedOnly=&before=` | Platform administrator | Returns up to 50 entries, newest first: id, company name, email or SMS, time, result, masked reason, masked recipient. Also returns the marker for the next 50 and the date from which there are entries. Never returns a full recipient, a subject or a text | 401 when not signed in, 403 for everyone else, 503 when company names can't be read | REQ-1, REQ-2, REQ-3, REQ-4, REQ-5, REQ-8, REQ-9, REQ-10, REQ-12 |
| `POST /api/platform/messages/{id}/details` with `lookId` and `reason` | Platform administrator | Has the look saved, then returns the full recipient and the subject of this one message. The subject is empty for an SMS | 400 for a blank reason or one over 500 characters, 401, 403, 404 when the entry is gone, 409 when the `lookId` was used for another look or over 1 minute ago, 503 when the look can't be saved | REQ-5, REQ-6, REQ-7, REQ-8 |
| `POST /internal/audit/message-looks` (identity) | Only the workflow service, with the platform administrator's sign-in passed on | Saves one record in the audit log of the given company. Takes the person from the sign-in and the time from its own clock | 401, 403 when the person isn't a platform administrator, 409 as above | REQ-7 |
| The existing call that reads the audit log (changed) | Company administrator, as today | Also returns the reason, message time and masked recipient of a look | As today | REQ-7 |
| `POST /api/webhooks/email-failures` | Only our own SNS topic, proven by its signature | Changes the entry to "failed" and saves the masked reason. Also confirms the subscription once | 403 for a wrong signature or another topic. An unknown entry gets 200 and is ignored | REQ-1, REQ-2 |
| `POST /api/webhooks/sms-failures` | Only our SMS provider, proven in the way that the provider offers | The same for an SMS | 403 without valid proof. An unknown entry gets 200 and is ignored | REQ-1, REQ-2 |

## Easy to get wrong
- **Details without a record:** workflow returns the details only after identity has answered "saved". An error, a timeout or an older identity version all mean that the details stay hidden (adr/2-save-the-look-before-showing-the-details.md).
- **Reading across companies:** only the list, the details, the failure reports and the cleanup job switch to the narrow role, with `SET LOCAL ROLE`, which ends with the transaction. Workflow's own database user gets the role with `INHERIT FALSE, SET TRUE`. Otherwise every workflow query could read all companies' entries.
- **Sending must not depend on the log:** saving an entry has its own transaction and gives up after 1 second. If it fails, workflow writes an error to its own log, without recipient or subject, and sends as today.
- **SES must accept the new setup:** the SES configuration set and the right to use it must exist before workflow uses them. Otherwise SES refuses emails. Terraform sets them up first, and a test email proves it.
- **A failure report that overtakes us:** a report can arrive before "sent" is saved. So "sent" may only replace "pending", never "failed". The same report arriving twice changes nothing.
- **Sending the same message again:** a new attempt uses the same entry, found by notification and channel. It turns "failed" back to "pending". An entry that says "sent" stays, because that message did go out.
- **A stop halfway:** the cleanup job changes entries that are "pending" for over 10 minutes to "failed", with the reason "PropertyOS was interrupted, so it isn't known if this went out".
- **A double click:** the page creates a `lookId` for each reason and keeps it for a retry. A new reason text or a reload gets a new one. `lookId` is unique in the audit log. A repeat counts as the same look only if the person, message and reason are the same and it's under 1 minute old. Otherwise an old id could be used to look without a record.
- **Leaks outside the visible page:** masking happens in workflow, never in the browser. Both page calls send `Cache-Control: no-store`. Application logs never contain recipient, subject or reason.
- **Leaks through the failure reason:** workflow takes only the provider's error field and masks it before saving. It masks the recipient in any upper or lower case, every other email address, and every phone-like number of 7 digits or more, also with spaces or hyphens. It replaces the subject if it's quoted. The page shows the reason as plain text.
- **Paging while messages arrive:** "Load more" continues after the time and id of the last entry, with full precision, not after a count. So nothing is skipped or shown twice. The page also ignores the answer to an older search.
- **An empty list and an error look different:** the page has separate texts for no messages, nothing found, no failed messages and "couldn't load".

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Load or search the list | 95% of calls in under 1 second | 300,000 entries of 40 companies, 5 administrators at once |
| Show the details | 95% of calls in under 1 second, and an answer after 4 seconds at the latest | The same data, then again with identity stopped |
| Extra time for sending | Under 50 ms for 95% of messages, and at most 2 seconds when entries can't be saved | Send 1,000 test messages, then again with `message_log` locked |
| Failure report | Visible in the list within 1 minute after SES or the SMS provider reports it | SES's test address for bounces, and the SMS provider's test number |
| Deleting | An entry is gone within 24 hours after its 90 days | Entries dated 89 and 91 days ago, then run the job |

## What I assumed
- About 30,000 emails and SMS a month, so about 90,000 entries at a time. That is 5 to 6 for each of the 5,300 residents and staff.
- All emails and SMS go out through workflow, each to one recipient. One notification leads to at most one email and one SMS.
- The SMS provider can call us when an SMS fails, prove that it's them, and send back our entry's id. If it can't, late SMS failures don't show up, and REQ-1.b holds only for emails. **Please check this first.**
- SES reports of emails that bounced for good, bounced for now after SES stopped trying, or were refused all count as "Failed".
- Identity already has a call that lists the ids and names of all companies, also suspended ones, for the platform administrator's pages. The list shows a company's current name.
- Services pass on the user's sign-in in direct calls, as they do today.
- Masking always shows three dots, whatever the length: `m•••@g•••.com` and `•••47`. A recipient that is neither an address nor a number reads `•••`.
- Times and dates on the page use the same time zone as the rest of the app.
- The launch time is a setting of the workflow service in Terraform. While it's empty, the two page calls answer 404. The list shows nothing older than the launch, or than 90 days if that is later, and the page names this date.

## Not needed now
- A message queue: SNS repeats a report for up to an hour when our app doesn't answer.
- A search engine: with 40 companies, workflow finds the names that match and filters by their ids.
- A copy of company names in the log: it would be wrong after a company changes its name.
- An approval step for a look: any reason that isn't blank is enough.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | Workflow saves one entry for each email and SMS, and none for in-app notifications. A later report changes that same entry. The list is newest first, 50 at a time, with separate texts for "no messages" and "couldn't load" |
| REQ-2 | The reason is saved, masked, with the entry. SES's report of an unknown address reads "The address doesn't exist". Without a reason, the page shows "Reason unknown" |
| REQ-3 | Workflow masks the recipient before it answers the list call |
| REQ-4 | The list call has no field for the subject. Only the details call returns it |
| REQ-5 | The text is never saved in `message_log`, and no new call has a field for it |
| REQ-6 | The details call needs a reason that isn't blank and returns one message. The page keeps it only until it's left or reloaded, and says that an SMS has no subject |
| REQ-7 | Identity saves the look in the message's company's audit log before workflow returns the details. A unique `lookId` makes a double click one record |
| REQ-8 | The gateway and workflow both check for the platform administrator on each call. The page sends people who aren't signed in to the sign-in page |
| REQ-9 | Workflow gets the company names from identity, finds those that contain the text in any upper or lower case, and filters by them |
| REQ-10 | The list call filters by "failed", also together with a company |
| REQ-11 | A job every 10 minutes deletes entries older than 90 days for all companies, and the calls ignore them from that moment. Audit records don't depend on the entry and stay |
| REQ-12 | The list call returns the launch date or the date 90 days ago, whichever is later, and leaves out anything older |
| REQ-13 | The page shows cards instead of a table on narrow screens, tested with Playwright at 375 pixels and on a computer |
