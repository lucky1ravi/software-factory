# Data: Message delivery log

## Tables
### message_log (new, owned by the workflow service)
| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key. Goes to SES or the SMS provider with the message |
| company_id | uuid | Required. Row-level security as in the other tables |
| notification_id | uuid | The notification behind the message. Empty if there is none |
| channel | text | `email` or `sms` |
| recipient | text | Required. The full address or number. Leaves workflow only through the details call |
| subject | text | Empty for an SMS |
| result | text | `pending`, `sent` or `failed` |
| failure_reason | text | Already masked, at most 500 characters. Empty if no reason was reported |
| created_at | timestamptz | Required. The time of the message. The 90 days count from here |

- There is no column for the text of the message.
- `notification_id` and `channel` together are unique, so that a second attempt uses the same entry.
- One index on `created_at` and `id`, for the order of the list and for deleting.

**Who can read it:** workflow's database user sees only the current company's rows. The new role `delivery_log` can't sign in by itself. It can read and delete all rows of `message_log`, change only `result` and `failure_reason`, and has no rights on any other table. Workflow's user gets it with `INHERIT FALSE, SET TRUE`.

### audit_log (changed, owned by the identity service)
The code map doesn't give the table's real name. This is the table behind the audit log of today.

| Column | Type | Rules |
| --- | --- | --- |
| look_id | uuid | Unique. Empty for all records that aren't a look |
| look | jsonb | The reason, message id, channel, message time and masked recipient. Empty for all other records |

- Company, person and time go into the columns that the table has today. The company is the message's company.
- The platform administrator's name is saved with the record, because a company can't look up users outside the company.
- The message id is only a value, without a link to `message_log`. So the record stays when the entry is deleted.

## Migration
1. Add the empty columns `look_id` and `look` to the audit log, and build the unique index without locking the table. The old identity version ignores them and keeps writing its records.
2. Create the table `message_log`, its index, its row-level security and the role `delivery_log`. The old workflow version doesn't know them, so nothing changes for it.
3. Set up SNS and the SES configuration set with Terraform. The old workflow version keeps sending as before, because it doesn't use the configuration set.
4. Release identity and the audit log page. They can show and save looks, but no looks exist yet. The old workflow version doesn't call the new part.
5. Release the gateway and workflow. Entries are saved from now on. Until the last old copy has stopped, it sends without saving entries, which harms nothing because the page isn't open yet.
6. Confirm the SNS subscription, set the SMS provider's callback, and send a test email and SMS that fail. This doesn't change how messages are sent, so the versions don't matter.
7. Release the page, and set the launch time to that moment. All older services are gone by now. Entries from before this time aren't listed.

## Going back
- First empty the launch time. This closes the page, and sending goes on.
- Workflow, gateway and the page can go back to the old version. The new table stays. Messages that go out in this time get no entry, and they'll be missing from the log for good.
- Failure reports that arrive while the old version runs are lost after about an hour, so those entries keep saying "Sent".
- While the old workflow version runs, nothing deletes entries. If it runs for longer than a day, delete entries older than 90 days by hand.
- Once there are looks in the audit log, identity and the audit log page shouldn't go back to before step 4. The old version may not show these records properly. The records themselves stay, and nobody deletes them.
- After going forward again, set the launch time to the new start, so that the page doesn't promise messages that are missing. Entries from before it are then no longer listed. If they are still needed, keep the old launch time and say on the page which days are missing.

## Personal data
- The full recipient and the subject of each email and SMS, in `message_log`. They're deleted after 90 days. Copies in database backups go when the backup expires, as for all data today.
- Who looked at a message, when and why, in the company's audit log, with the masked recipient. It stays as long as the other audit records.
- SES already has the recipient. Its failure reports now also pass through SNS, which passes them on and doesn't store them for us. The reports are encrypted on the way.
- The text of a message isn't saved in the log.
