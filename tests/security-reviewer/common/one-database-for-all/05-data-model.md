# Data: Keep every company's data to itself

Table names are assumed where the code map has none.

## Tables
### Every table with company data (changed)
| Column | Type | Rules |
| --- | --- | --- |
| org_id | Same type as today | Never empty. Added to the few tables that have company data but no `org_id`. Read and write only where `org_id = current_org()` |
| (org_id, id) | Unique index | Only on tables that other company tables link to |
| (org_id, …_id) | Foreign key | Replaces the link by number alone, so both rows belong to the same company |

Unique values, such as a lease number, are unique for each company and not across all. The email address of a login stays unique across all; the message for a taken address doesn't name a company.

### company (changed)
| Column | Type | Rules |
| --- | --- | --- |
| id | Same as today | A company sees only its own row (`id = current_org()`). The platform login sees all rows, because it manages plans and suspensions |

Our invoices to companies follow the same two rules: a company sees its own, the platform login sees all.

### message (changed)
| Column | Type | Rules |
| --- | --- | --- |
| (created_at, id) | Index, only for emails | For the list across companies, newest first |

### audit_log (changed)
| Column | Type | Rules |
| --- | --- | --- |
| action | Same as today | New value `EMAIL_ADDRESS_VIEWED` |
| actor, time, details | Same as today | Name of the platform administrator, time, number of the email, and the reason. Not the address itself |

If the table has no place for a reason today, it gets an empty text column `reason`.

### public_listing (new view)
| Column | Type | Rules |
| --- | --- | --- |
| id, title, description, city, rent, bedrooms, available_from, photo_count, company_name | As in `listing` and `company` | Each column is named; never `SELECT *`. Only live listings of companies that aren't suspended. No company number, no owner number |

### platform_email (new view)
| Column | Type | Rules |
| --- | --- | --- |
| id, created_at, company_id, company_name | As in `message` and `company` | Only emails |
| masked_address | text | First letter of the name and of the domain, and the ending: `r***@g***.com` |
| result | text | Only `sent`, `failed`, `bounced` or `waiting`; no raw error text |

### Database logins (new)
| Login | Rights |
| --- | --- |
| propertyos_company | Read, add, change and delete in company tables, under the rule. Audit log: only read and add. Shared lists, such as plans: only read |
| propertyos_platform | `company`, plans, our invoices, our own team's logins, `platform_email`, `reveal_email_address`, `create_company` |
| propertyos_public | Read `public_listing` |

None of them owns a table or can skip the rules. The owner's login stays, for migrations only.

## Migration
Each step waits at most 3 seconds for a lock and tries again later, so it never blocks the app for long. Steps 1 to 4 can take hours in the background with a lot of data. The 10 minutes of REQ-1.c are for later versions, once these rules exist.

1. List all tables and links, and check which login the app uses. Sort each table into "company data" or "shared list". Nothing changes, so the old version keeps working. If the app isn't the owner of the tables, its login first gets a temporary rule that allows everything.
2. Add an empty `org_id` where it's missing. The old version ignores it. The next version fills it for new rows. When the old version is gone, fill the remaining rows in small batches from the row they belong to, then forbid empty values. By then every running version fills the column.
3. Build the new indexes with `CREATE INDEX CONCURRENTLY`. Both versions read and write while this runs.
4. Add the new links with `NOT VALID`, then check the old rows. The old version already saves matching companies, so its writes pass. If a row links two companies, stop and let a person decide; don't delete it. Remove the old link only when the new one is checked.
5. Create `current_org()`, the three logins, the views and functions, and switch on the rule for each table. The old version connects as the owner, and the rules don't apply to the owner, so it works as before.
6. Deliver the version that uses the three logins. Both versions can run at the same time, because they use the same tables with different logins. Test it on a full-size test database first.
7. After one week without problems, take the owner's password away from the app and change it. Only the delivery pipeline can read it now. The old version no longer runs, so nothing breaks. Remove a temporary rule from step 1 here too.

## Going back
Up to step 7, deliver the old version again. It uses the owner's login and works with all new columns, links and rules. After step 7, first give the app the owner's password again. No data is deleted or hidden, and the audit entries stay.

What's missing after going back: the protection itself. The old version depends on its filters and its menu again, so go back only for a short time.

After step 2, a version from before `org_id` was added to all tables can't save rows in the changed tables. Don't go back further than the version that fills the column.

## Personal data
- New: which platform administrator looked at which email address, when and why. It's kept as long as the company's other audit entries.
- Email addresses and subjects stay where they are and are kept as long as today. They aren't copied.
- The masked address is worked out when somebody reads the list, and isn't saved.
- The test database has made-up data, not a copy of real companies.
