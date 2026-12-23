# Data: Paid boost for a listing

The code map doesn't give the names of tables. "PropertyOS invoice", "settings" and "notification" below are the tables that hold these today.

## Tables
### boost (new, in identity)
| Column | Type | Rules |
| --- | --- | --- |
| id | uuid | Primary key |
| company_id | uuid | Required. Row-level security, like every other table. Index with bought_at |
| listing_id | uuid | Required. The id from leasing, without a foreign key, because another service owns it |
| listing_name | text | Required. The name when it was bought |
| days | integer | 7, 14 or 30 |
| price | numeric(12,2) | Above 0. Never changes after the purchase |
| invoice_id | same as the invoice's id | Required, unique, points to the PropertyOS invoice |
| bought_by | uuid | Required. The user who bought it |
| bought_at | timestamptz | Required |
| pay_by | timestamptz | Required. bought_at + 14 × 24 hours |
| started_at | timestamptz | Empty until the invoice is paid in full |
| ends_at | timestamptz | Empty until the start. Then started_at + days × 24 hours. Index, for the active boosts |
| cancelled_at | timestamptz | Empty unless nobody paid in time |
| end_notice_at | timestamptz | When the message before the end was asked for. Stops a second one |

Rules in the database:
- A boost can't have both started_at and cancelled_at.
- started_at and ends_at are both empty or both filled.
- A company has at most one boost with started_at and cancelled_at both empty (unique index). The lock on the company also covers active boosts, which an index can't check because it depends on the time.

The status is worked out, not stored:

| Status | When |
| --- | --- |
| Cancelled | cancelled_at is filled |
| Waiting for payment | started_at and cancelled_at are empty |
| Active | started_at is filled, and ends_at is later than now |
| Ended | ends_at is now or earlier |

### PropertyOS invoice (changed, in identity)
| Column | Type | Rules |
| --- | --- | --- |
| kind | text | Required, `PLAN` or `BOOST`. `PLAN` if nothing is given |
| cancelled_at | timestamptz | Empty while the invoice counts. Only for `BOOST` |
| payment_attempt | uuid | The number of the card payment that is going on. Empty when there is none. Only for `BOOST` |
| payment_started_at | timestamptz | When that attempt began. Filled and emptied together with payment_attempt |

The text on the invoice, such as "Boost, 7 days: Birchwood Flats, Unit 4B", is saved when it is made.

### settings (new keys, in identity)
| Key | Type | Rules |
| --- | --- | --- |
| boost.price.7, boost.price.14, boost.price.30 | amount with 2 decimals | Above 0. No row means that this length isn't for sale |
| boost.share_percent | whole number | 1 to 50. No row means 20 |

### notification (changed, in workflow)
| Column | Type | Rules |
| --- | --- | --- |
| dedupe_key | text | Empty for all other notifications. For a boost: `boost-started:<boost id>` or `boost-ends-soon:<boost id>`. Unique together with the user |

## Migration
1. Add the four columns to the PropertyOS invoice. The old version ignores them. The invoices that it makes get the kind `PLAN` by themselves.
2. Create the table `boost` with its rules, indexes and row-level security. The old version doesn't know it.
3. Add the empty column `dedupe_key` to the notifications, then its unique index, built without blocking the table. The old version leaves it empty, and empty values never clash.
4. If the invoices have a rule such as "one invoice for each company and month", replace it with the same rule for the kind `PLAN` only. The old version makes only that kind, so the rule still holds for it.
5. Deliver the new version of all services and the front end. The settings have no price yet, so nobody can buy and no boost invoice exists while both versions run.
6. The platform administrator sets the first price. From then on, only the new version runs.

## Going back
- **Before the first boost is sold:** go back to the old version. It works with the new columns and the new table, and nothing has to be undone. If prices were already set, remove them first.
- **After the first boost is sold:** don't go back to the old version. It would treat a boost invoice as a plan invoice, and could take money without starting the boost. Repair the new version instead. To stop sales meanwhile, remove the three price settings in the database. Boosts that are already bought go on as normal.

## Personal data
- Who bought a boost and when, in `boost` and in the audit log. It is kept as long as the invoice it belongs to, by the rules that hold for PropertyOS invoices today.
- Which administrators got a boost notification. It is kept like all other notifications.
- No card details are saved. They stay with the card provider, as today. The event has only user ids, no names or addresses.
- The public site never gets the price, the company's boosts or the buyer, only the label.
