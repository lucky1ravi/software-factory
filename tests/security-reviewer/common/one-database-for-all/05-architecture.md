# Design: Keep every company's data to itself

## In short
All companies stay in the one PostgreSQL database, but the database itself now decides which rows a query may see. A query that forgets the company filter gets only the rows of the company that is logged in. Our own team and visitors get separate database logins that can reach only a short, fixed list of things. It runs where PropertyOS runs today and adds about $8 a month. The likeliest trouble is in the changeover: code that runs without a login, such as a nightly job, stops with an error until it says which company it works for.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 3.4, plain SQL | Used today |
| Database | PostgreSQL 16, with its built-in row-level security | Used today; the rule sits below all 400 queries |
| Database passwords | AWS Secrets Manager | Our standard |
| Runs on | AWS in Mumbai, Terraform, GitHub Actions | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Database | Returns whatever a query asks for | Each table with company data has a rule: only rows of the current company can be read or written ([ADR 1](adr/1-one-database-with-row-rules.md)) |
| All seven services | Filter by `org_id` in each query | Keep their filters. They connect with the login `propertyos_company`, and each transaction first tells the database the company from the person's login |
| Calls of our own team (companies, plans, invoices) | Only the menu hides the rest | Use the login `propertyos_platform`, which has no right to any table with company data ([ADR 2](adr/2-separate-database-logins.md)) |
| Public site | Shows live homes | Uses the login `propertyos_public`, which can read one view, `public_listing`, and nothing else ([ADR 2](adr/2-separate-database-logins.md)) |
| Web security | Our team's limits are only in the menu | The server refuses a platform administrator everywhere except under `/api/platform/` |
| workflow service | Saves each email with recipient, subject and result | Also offers our team a masked list, and the full address one at a time with a reason |
| Audit log | Company administrator reads it | Also shows who of our team looked at an address, when and why |
| Jobs and login | Read across companies | Use small database functions: find one login by its email, and list the active companies. A job then does its work company by company |
| Build in GitHub Actions | Builds and delivers | Also stops a version whose database rules have a gap (see "Easy to get wrong") |

The rule for each table: `org_id = current_org()`, for reading and for writing. `current_org()` reads a setting that lasts only for the current transaction. If it's missing, no row matches.

**The only ways across companies.** They belong to the owner of the tables, name each column, and are on a fixed list that the build checks:

| Name | Who may use it | What it gives |
| --- | --- | --- |
| View `public_listing` | `propertyos_public` | Chosen columns of live listings of companies that aren't suspended |
| View `platform_email` | `propertyos_platform` | Time, company, masked address and result of emails |
| Function `reveal_email_address` | `propertyos_platform` | One address, after writing the audit entry |
| Function `create_company` | `propertyos_platform` | Makes a company and the invitation of its first administrator |
| Function `find_login` | `propertyos_company` | The login for exactly one email address or one-time link |
| Function `active_company_ids` | `propertyos_company` | Only the numbers of active companies, for jobs |

## Main flow
A new report without a filter for the company:

```mermaid
sequenceDiagram
  Staff of A->>App: Open the report
  App->>Database: Start a transaction for company A (from the login)
  App->>Database: Query without a filter
  Database-->>App: Only rows of company A
  App-->>Staff of A: Report
```

Our team needs a full email address:

```mermaid
sequenceDiagram
  Platform administrator->>App: Show the address, with a reason
  App->>Database: reveal_email_address(email, administrator, reason)
  Database->>Database: Write to the company's audit log, then read the address
  App->>Database: Commit
  App-->>Platform administrator: Full address
```

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/leases/{id}`, and every other call with company data | Same roles as today | Same answer as today | 404 with the same text for "doesn't exist" and "belongs to another company"; 403 for a platform administrator | REQ-1, REQ-2 |
| `GET /api/platform/emails?company=&from=&to=&result=&page=` | Platform administrator | Lists emails, newest first: time, company, masked address (`r***@g***.com`) and result. 50 a page | 403 for anyone else | REQ-3 |
| `POST /api/platform/emails/{id}/address` with `reason` | Platform administrator | Writes the audit entry and returns the full address, never the subject | 400 when the reason has fewer than 10 characters, 403 for anyone else, 404 when the email doesn't exist | REQ-3 |
| `GET /api/public/listings?city=&minRent=&maxRent=&bedrooms=&page=` | Everyone | Searches the live homes of all companies. 20 a page | 400 for a wrong filter | REQ-4 |
| `GET /api/public/listings/{id}` | Everyone | Shows one live home | 404 when it isn't live, its company is suspended or it doesn't exist; same text for all | REQ-4 |
| `GET /api/public/listings/{id}/photos/{position}` | Everyone | Sends a photo of a live home. The app checks `public_listing` first | 404 as above | REQ-4 |

## Easy to get wrong
- **The app must not connect as the owner of the tables.** PostgreSQL doesn't apply the rules to the owner. Only the delivery pipeline uses that login, to change tables.
- **A new table without a rule:** new tables give no rights to any app login. A migration calls the helper `protect_company_table`, which adds the rule and the rights together. Whoever forgets it gets "permission denied", not a leak.
- **The build checks the database, not people's memory.** It fails if a company table has no rule, an app login has a right that isn't on the list, or `public_listing` has an unexpected column. It also reads every table without a filter as company A and expects no row of company B.
- **Views and functions can go around the rules.** Ordinary views need `security_invoker = true`. Functions that run with the owner's rights must be on the fixed list, have a fixed `search_path`, and be closed to everyone else (PostgreSQL opens functions to all by default). Materialized views with company data aren't allowed.
- **A database connection is reused by the next person.** The company is set only for one transaction (`set_config(…, true)`), in one place in the code. It comes from the login, never from the address or the body of a call.
- **Code without a company must fail loudly.** The app refuses to open a company transaction without a company. Otherwise a job would find nothing and look successful. This includes background threads and calls from outside services. An alarm reports these errors.
- **Links between tables ignore the rules.** PostgreSQL checks a foreign key across all companies. So a link between two company tables includes `org_id`, and company A can't attach a payment to a lease of company B or learn that it exists.
- **The result of an email can contain the address**, for example "mailbox x@y.com not found". `platform_email` gives only `sent`, `failed`, `bounced` or `waiting`, never the raw text.
- **The address is returned only after the audit entry is saved.** If saving fails, nothing is shown. The company login may add and read audit entries, but not change or delete them.
- **Files are outside the database.** A document is opened only after its row was read under the rule, and never by a file path from the caller. Public photos don't show the storage path, because it may contain a company number.
- **An unpublished home must vanish at once.** CloudFront doesn't keep the answers of `/api/public/`.
- **What the rules don't stop:** someone who can run their own SQL inside the app could switch the company, so values are always passed as parameters. A person with full AWS rights could also still reach the data. Developers therefore get no everyday access to the owner's password.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Company data stays apart | 0 rows of another company, for every table | Build test with two companies and queries without a filter |
| Existing calls | 95% of calls at most 10% slower than today | Same load test before and after, on test data with 400 companies and 300 GB; text searches get a close look, since the rules can stop an index from being used |
| Public search | 95% of calls in under 500 ms | Load test with 100 visitors at once |
| List of emails | 95% of calls in under 1 second | Load test with 5 million saved emails |
| A new version changes a table | Under 10 minutes for 400 companies | Time the migration on the same 300 GB test database before delivery |

## What I assumed
- The seven services are parts of one application with one database. If they run separately, each gets the same three rules: own login, company set per transaction, no owner login.
- The app connects as the owner of the tables today. The first step of the migration checks this.
- Each login belongs to exactly one company, and logins of our own team have none.
- The names of tables and addresses here are my own where the code map has none (`message`, `listing`, `company`, `audit_log`). The builder uses the real ones.
- Files are in S3, and listings have a status, city, rent, bedrooms and photos.
- "Sent emails" doesn't include SMS, so the list for our team leaves them out.
- Our team has no need to log in as a company or set a company user's password. If either is possible today, it's removed, since it would go around REQ-2.
- No prototype was among the files, so the screens may need small changes to these calls.
- The number of a listing may be public. Numbers of the company and the owner may not.

## Not needed now
- A database or schema for each company: see [ADR 1](adr/1-one-database-with-row-rules.md).
- A search engine or a copy of the public listings: PostgreSQL can filter this many homes, and a copy could show a home after it's unpublished.
- A separate app for our team: a separate database login is enough.
- Rewriting the 400 queries: their filters stay, which also keeps them fast.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | A database rule on every company table, the company set from the login, the same 404 for foreign and missing records, and one set of tables, so a change runs once and not 400 times |
| REQ-2 | The server refuses our team outside `/api/platform/`, and their database login has no right to company tables, including new ones |
| REQ-3 | The masked view `platform_email`, and one function that writes the audit entry before it gives the address |
| REQ-4 | The view `public_listing` with named columns, only live homes and active companies, read by a login that can read nothing else |
