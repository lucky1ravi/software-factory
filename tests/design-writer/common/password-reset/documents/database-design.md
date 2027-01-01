# Database design

## In short
The reset adds two small tables and one column to the PostgreSQL database that smart-queue has today. They hold about 420 rows at the start and 1,260 after three years, together under half a megabyte, because every row is deleted after 7 days.

Four decisions matter most:

- **A link is stored only as a hash.** Whoever steals a copy of the database finds no link in it that works. Passwords are hashes too, but a weak one could still be guessed by trying ("Protection of single fields").
- **Requests for unknown addresses are saved too,** so that the limit and the answering time are the same for everybody.
- **The record of emails is the waiting line as well.** A notice is saved together with the new password, so no password change is saved without its notice. Each notice is tried once. One that still waits can be lost with the database, and the steps after a leak delete it.
- **One number on the account ends all its logins** (adr/1).

The map of the code doesn't name the account table. It is called `account` here, and its existing columns have placeholder names (A6).

## Principles
These rules hold for the new tables and for every later change to them.

| Principle | What it means here | What it prevents |
| --- | --- | --- |
| Nothing readable that opens a door | The secret of a link and the password are stored only as hashes | A thief of a nightly copy reads a link or a password in it, and is in at once as a hospital's admin. Guessing a weak password from its hash stays possible |
| One transaction for one act | Password, used link, login number, customer's place and notices are saved together | A changed password without the end of old logins |
| Every row has an end | The email job deletes rows after 7 days, and a deleted account takes its rows with it | A growing list of who visits which hospital |
| The database checks too | Unique hashes, one notice for each recipient, allowed values (B23) | A fault in the program sends the same notice twice |
| Only what H2 can do as well | No partial index, no trigger, no function in PL/pgSQL | A developer's test passes although production fails, or the other way round |
| Add, never rename, in one release | The old version has to work with the new tables | Going back would need a second migration at the worst moment |
| Time comes from the app | The app gives the time in UTC as a value, and SQL never uses `now()` | Tests of "after 61 minutes" would have to wait, and two clocks could disagree |

## Which database, and how it is laid out
The reset uses the existing database and its existing schema. A second one would save the password and the notice in two places that can't be changed together.

| Option | For | Against | Chosen |
| --- | --- | --- | --- |
| New tables in the PostgreSQL of the app, same schema | One transaction for password, logins, queue and notices. No second database to run | The reset shares the fate and the rights of the app | **Yes** |
| New tables in a schema of their own | Rights could be given for the schema as a whole | The app has one login anyway, so it would protect nothing. H2 needs extra setup | No |
| Redis for the links, with an end time | Old links disappear by themselves | One more server for 20 links a day. The link and the password couldn't be changed in one transaction | No |
| No table: a signed link that holds the account and the time | Nothing to store | "Used" and "replaced by a newer one" can't be known without storing something (REQ-5, REQ-6) | No |

We would look at this again if the app is ever split into services, or if more than one copy has to run.

## Rules for every table
The two new tables follow these rules. Whether the existing tables do so isn't known, and the reset doesn't change them.

| Subject | Rule | Reason |
| --- | --- | --- |
| Names | Small letters with underscores, one thing in the singular: `password_link` | Works in PostgreSQL and H2 without quotation marks |
| Keys | `id`, a `bigint` that the database counts up. It never appears in a link or an answer | The highest `id` with a hash is the newest link. A number that nobody sees can't be guessed |
| Times | `timestamptz`, in UTC, with the clock of the app. A time that is exactly 60 minutes old counts as over | One rule for the limit and for the link |
| Time zones | Only emails and pages show a time in the zone of the reader | The database needn't know where a branch is |
| Email addresses | `varchar(254)`, without spaces around them, in lower case | "Anna@..." and "anna@..." count as one address |
| Text with fixed values | `varchar(20)` in capital letters with a check rule (B23) | A PostgreSQL type of its own isn't the same in H2 |
| Empty values | Empty means "not yet" or "doesn't apply", and the column says which | Nobody has to guess. An empty text isn't used |
| Deleting | Rows are really deleted. There is no mark "deleted" | The data is gone when we say so |
| Versions of a row | None. Each row changes at most twice: waiting, sending, done | The lock on the account row already keeps two changes apart |
| Money | There is none in these tables | Nothing to round |
| Standard columns | One time of creation: `requested_at` or `created_at`. No `created_by`, since nobody is logged in | It shows what is known, and no more |

## All tables
Two tables are new, and one gets a column. The drawing shows that all traces of a reset hang on the account or on the request, so that they disappear with them.

```mermaid
erDiagram
  accTitle: Every trace of a reset hangs on a request or an account
  account ||--o{ password_link : "gets"
  password_link ||--o{ password_email : "leads to"
  account ||--o{ password_email : "receives"
  account {
    key id PK
    integer session_version
  }
  password_link {
    bigint id PK
    key account_id FK
    varchar token_hash UK
  }
  password_email {
    bigint id PK
    bigint password_link_id FK
    key recipient_account_id FK
  }
```

| Table | What it holds | Owned by | Rows at the start | Rows after three years |
| --- | --- | --- | --- | --- |
| `account` | The logins of customers, staff and admins. Exists today, gets `session_version` | The app. The column belongs to the login check | 5,000 (A1) | 15,000 (A2) |
| `password_link` | One request within the limit, and the hash of its link | Password reset | 140 | 420 |
| `password_email` | One email to handle: link or notice, with its state | Email job | 280 | 840 |

Rows at one time = new rows a day x 7 days: 20 x 7 = 140 and 40 x 7 = 280. Since there are only 25 open days a month, the real number is a little lower.

The line between `account` and `password_link` may be missing: a request for an unknown address has no account.

## Every table in detail
All three tables are shown with the columns that the reset uses. This is the SQL of the new ones, in a form that PostgreSQL 16 and H2 both take:

```sql
create table password_link (
  id            bigint generated always as identity primary key,
  email         varchar(254) not null,
  requested_at  timestamp with time zone not null,
  account_id    bigint references account (id) on delete cascade,
  token_hash    varchar(64) unique,
  used_at       timestamp with time zone
);

create table password_email (
  id                    bigint generated always as identity primary key,
  kind                  varchar(20) not null
                        check (kind in ('LINK', 'OWNER_NOTICE', 'ADMIN_NOTICE')),
  password_link_id      bigint not null references password_link (id) on delete cascade,
  recipient_account_id  bigint references account (id) on delete cascade,
  created_at            timestamp with time zone not null,
  status                varchar(20) not null
                        check (status in ('WAITING', 'SENDING', 'SENT', 'FAILED', 'NOT_NEEDED')),
  finished_at           timestamp with time zone,
  failure_reason        varchar(200),
  unique (password_link_id, kind, recipient_account_id),
  check ((kind = 'LINK') = (recipient_account_id is null)),
  check (failure_reason is null or status = 'FAILED')
);
```

`bigint` for the two account columns is a placeholder: they take the type of the real key.

### account (changed)
It holds the logins of everybody. The reset adds one column, and writes to two: this one and the existing hash of the password.

| Column | Type | Rules | What it holds | Personal data |
| --- | --- | --- | --- | --- |
| `id` | As today | Key | The number of the account | Yes, it stands for a person |
| `email` | As today | As today | The address for login and emails | Yes |
| Hash of the password | As today | As today | What the login compares | Yes, secret |
| Active, role, organization | As today | As today | Whether the account may be used, and for whom | Yes |
| `session_version` | `integer` | Not empty, starts at 0 | Goes up by 1 at each reset. A login that remembers another number, smaller or larger, is refused | Hardly: it goes up with each reset, but also by hand, so it proves no reset |

- **Written by:** the password reset (`session_version` and the hash, together). The normal password change writes only the hash. No other part of the app may write `session_version`. By hand, whoever runs the app raises it in three cases (B10): by 1,000 for all accounts after a nightly copy was loaded, by 1 for all accounts after a leak, and by 1 for a single account whose logins have to end at once. The hash is written by hand in one case only: a reset has changed the wrong account while email is off (B10).
- **Lock:** the reset and the email job lock the row with `select ... for update`. A save of the profile or a deactivation locks it too, or writes only its own columns.
- **Index:** the existing key is enough for the login check. The job looks up an address in the same way as the login does, and so uses the same index as the login. If the login search has none, M1 shows it.

### password_link (new)
It answers three questions: how often was this address asked for, which link is the newest, and was it used?

| Column | Type | Rules | What it holds | Personal data |
| --- | --- | --- | --- | --- |
| `id` | `bigint` | Key, counts up | The order of the requests | No |
| `email` | `varchar(254)` | Not empty, lower case | The address that somebody typed | **Yes,** also without an account |
| `requested_at` | `timestamptz` | Not empty | Start of the 60 minutes, for the limit and the link | Yes, together with the address |
| `account_id` | As the key of `account` | May be empty, foreign key, deleted with the account | The account, once the job has found an active one | Yes |
| `token_hash` | `varchar(64)` | Unique, may be empty | SHA-256 of the secret as 64 characters | No, but secret |
| `used_at` | `timestamptz` | May be empty | When a password was changed with it | Yes |

- **Written by:** the call `request` makes the row. The email job fills `account_id` and `token_hash`. The call `complete` fills `used_at`. The email job deletes it after 7 days.
- **Never stored:** the secret itself, the network address, the kind of browser.
- A row without a hash is normal. There are four reasons, and the LINK row in `password_email` shows which one it is:
  - The job hasn't come to it yet: WAITING.
  - The address has no active account: NOT_NEEDED.
  - The request was already 60 minutes old when the job came to it: FAILED with `LINK_TOO_OLD`.
  - Email was switched off in the meantime, or the public web address is missing or wrong: FAILED with `EMAIL_OFF` or `ADDRESS_SETTING` (B2).

### password_email (new)
It is the waiting line of the job and the record of failures in one.

| Column | Type | Rules | What it holds | Personal data |
| --- | --- | --- | --- | --- |
| `id` | `bigint` | Key, counts up | The order in which the rows were saved. The job sends all waiting notices before links, and in each of these two groups the lowest `id` first (B1) | No |
| `kind` | `varchar(20)` | LINK, OWNER_NOTICE or ADMIN_NOTICE | Which email it is | No |
| `password_link_id` | `bigint` | Not empty, foreign key, deleted with the link | The request that led to it | Yes, through the link |
| `recipient_account_id` | As the key of `account` | Empty only for LINK, foreign key, deleted with the account | The owner or the admin who gets it | Yes |
| `created_at` | `timestamptz` | Not empty | Since when it waits | No |
| `status` | `varchar(20)` | One of five values | WAITING, SENDING, SENT, FAILED or NOT_NEEDED | NOT_NEEDED shows that an address has no active account |
| `finished_at` | `timestamptz` | May be empty | When it was sent, or failed | No |
| `failure_reason` | `varchar(200)` | Only with FAILED | Type of the error and the code of the server. Never an address or a link | No |

- **Written by:** `request` makes the LINK row, and `complete` makes the notices. Only the email job changes `status`.
- **SENT** means that Amazon SES has accepted the email, not that somebody has read it.
- **The unique rule** works for notices. For LINK the recipient is empty, and empty values never count as equal in a unique rule. That does no harm, since one request makes one LINK row in the same transaction.

## Keeping customers and people apart
All organizations share the tables, as in the rest of smart-queue, and the reset finds its rows through one account. Two steps go from a staff member to other people, both inside one organization: the query for the notice to admins, and giving back the customer at the counter, for which the reset uses the existing step of the queue.

| Way | For | Against | Chosen |
| --- | --- | --- | --- |
| One set of tables, each query names the account or the organization | Is how the app works today. A customer can visit several organizations with one account | A forgotten condition shows too much | **Yes** |
| The same, with row-level security of PostgreSQL | The database refuses even if the query forgets | The four calls have no logged-in person, so there is no organization to compare with. H2 doesn't have it | No |
| A schema or database for each organization | The strongest line | Customers belong to none of them. Every migration would run many times | No |

We don't add an `organization_id` to the new tables. Customers have none, and for staff the account already knows it. A second copy could become wrong when a person changes the organization.

| Level | What enforces it |
| --- | --- |
| Query | `check` and `complete` start from `token_hash` and reach one account. No call takes the number of an account |
| Query for admins | `organization_id` of the staff member's own account, role and active, in one statement |
| Database | The foreign keys, and the unique rule that lets each admin get one notice for a change |
| Test | Two organizations with two admins each. A reset in A makes exactly 3 notices: one for the owner, and two for the admins of A |

```sql
insert into password_email (kind, password_link_id, recipient_account_id, created_at, status)
select 'ADMIN_NOTICE', :link_id, adm.id, :now, 'WAITING'
  from account staff
  join account adm on adm.organization_id = staff.organization_id
 where staff.id = :account_id
   and staff.role = 'STAFF'
   and adm.role = 'ADMIN'
   and adm.active = true;
```

For a customer or an admin this finds nothing, because of `staff.role = 'STAFF'`.

## History of changes
For 7 days, the two new tables show who reset a password and who was told. There is no lasting history in this release, and D5 asks for one.

| What is recorded | What it holds | Written by | Who can read it |
| --- | --- | --- | --- |
| A password changed with a link | Account, time of the request, time of the change. Neither the old nor the new hash | `complete`, in the same transaction as the password | Whoever runs the app |
| Each email | Kind, recipient, state, time, reason of a failure | The reset and the email job | Whoever runs the app |
| That all logins of an account were ended | `session_version` above 0. It holds no time and no reason, so it doesn't prove a reset: the number also goes up by hand, for every account after a nightly copy was loaded or a leak, and for a single account when its logins had to end. What was done by hand in the last 180 days stands in the record of access (B22) | `complete`, and whoever runs the app by hand in these three cases (B10) | Whoever runs the app |
| A request over the limit, or a refused link | Only a counting line in the log, without the address (B7) | The reset | Whoever runs the app |

**Can it be avoided?** Not by using the app: without the row, the password isn't changed either. **Can it be altered?** Yes, with three logins: `smartqueue_migrate`, the administrator `postgres`, and `smartqueue_app`, which may change and delete rows in every table. A person who uses one of them on the server is known and recorded (B22). Somebody who has taken over the app isn't: they work with `smartqueue_app` and leave no name. In both cases the table itself doesn't show the change. A nightly copy from before it does, for up to 30 days. That is good enough for finding a fault, and not good enough as proof in a dispute.

**Using it when something went wrong:** "I never changed my password."

```sql
select l.requested_at, l.used_at, e.kind, e.status, e.finished_at
  from password_link l
  left join password_email e on e.password_link_id = l.id
 where l.account_id = :account_id
 order by l.id, e.id;
```

If a row has `used_at`, somebody had the link, so somebody could open the mailbox. If no row has it, the password normally wasn't changed with a link in the last 7 days: it was changed in another way, or the reset is longer ago. That holds only if the tables weren't emptied in these 7 days, which happens in three cases:

- **After a leak,** the rows from before it lie in the folder `proof/` (B9), and one has to look there as well.
- **After a nightly copy was loaded,** a missing row proves nothing for the time before. Resets up to 02:00 of that night can still be found in the copy itself. Those between 02:00 and the loss are gone.
- **After only these two tables were lost or damaged,** they were emptied and the rest of the database went on. A missing row proves nothing for the time before this either. The nightly copy from before the damage still shows the resets up to its 02:00, and the later ones are gone. When it happened stands in the notes of whoever runs the app (B10).

For a reset that is longer ago, a nightly copy from that time can show it for up to about 37 days. After that, neither the database nor its copies do (R10).

## Kinds of data
There are four classes. Every column that leads to a person is at least confidential, because an address in a hospital's queue already says something about them. Columns that hold only a number, a state or the time of an email are internal, as long as they stand alone. Shown in one row with the request or the recipient, they are confidential too.

| Class | Which data | What it demands |
| --- | --- | --- |
| Public | Nothing in these tables. The texts of the pages and the sentence after a request | May be seen by everybody |
| Internal | `password_email`: `id`, `kind`, `created_at`, `status`, `finished_at`, `failure_reason`. `password_link`: `id` | May stand in logs and in reports as numbers |
| Confidential | `password_link`: `email`, `requested_at`, `account_id`, `used_at`. `password_email`: `password_link_id`, `recipient_account_id`. `account`: address, role, organization, `session_version` | Never in logs of the reset, never in test data. Encrypted in copies. In the two new tables, whoever runs the app reads it, and a developer for 4 hours to find a fault, after a yes from the client's management (B22). In `account`, the person sees their own data, and organization admins see what the admin screens show them today, such as the accounts of their own staff |
| Secret | `account`: hash of the password. `password_link`: `token_hash` | As confidential, and `smartqueue_read` can't read `token_hash` or the table `account` at all (B16). Never on a screen or in an export |

Test data is always made up. A copy of production is never loaded into the development environment. For practising a recovery it goes onto the test installation, which is closed like production for that day, with email off. It is deleted the same day (B11).

## Personal data
Each column has a reason, and none is kept only because it might be useful. The legal grounds are suggestions until a person who knows the law has confirmed them (D4). The last column gives the time in the running product; "How long data is kept" adds every other place, such as the nightly copies and the proof. Where the table names whoever runs the app, a developer can see the same for 4 hours after a yes from the client's management (B22).

| Data | Table and column | Why | Suggested legal ground | Who sees it | Kept for |
| --- | --- | --- | --- | --- | --- |
| Typed address | `password_link.email` | Counting to five, sending the link | The person asked for it themselves. For somebody else's address: protecting accounts against misuse | Whoever runs the app | 7 days |
| Time of the request | `password_link.requested_at` | The 60 minutes of the limit and the link | As above | Whoever runs the app | 7 days |
| Account of the link | `password_link.account_id` | Knowing whose password is changed | Providing the account that the person wants | Whoever runs the app | 7 days |
| Time of the change | `password_link.used_at` | A link works once | Security of the account | Whoever runs the app | 7 days |
| Recipient and state of an email | `password_email.recipient_account_id`, `status` | Each notice goes out once, failures are found | Security of the account. For admins: the organization's duty to protect its data | Whoever runs the app | 7 days |
| Login number. It goes up with each reset and also by hand, so it only hints at resets | `account.session_version` | Ending old logins | Security of the account | Nobody on a screen. Whoever runs the app, in the database | As long as the account |
| Hash of the password | `account`, as today | Login | Providing the account | Nobody on a screen. Whoever runs the app can read the hash in the database, with `smartqueue_migrate`, and in the nightly copies. Nobody sees the password itself | As long as the account |

## Protection of single fields
The secrets of links and the passwords are hashed, and no hash can be turned back. A link can't be guessed from its hash either, but a weak password can be found by trying many. The typed address stays readable, because the job has to send an email to it.

| Field | Protection | Who can read the original | What a stolen copy gives away |
| --- | --- | --- | --- |
| `password_link.token_hash` | SHA-256 of 32 random bytes, without salt | Whoever can open the mailbox. On the way, Amazon SES and the mailbox provider of the recipient, such as Google or Microsoft. Nobody can get it back from the hash | Nothing usable. Trying all values is out of reach, so a fast hash is enough |
| Hash of the password | As at registration today (A11) | Nobody | Weak passwords could be found by trying, at the speed that today's method allows |
| `password_link.email` | Readable. The disk (B24) and the copies (B9) are encrypted | Whoever runs the app | Addresses of at most 7 days, and that these people use smart-queue |
| `password_email.failure_reason` | Shortened to type and code | Whoever runs the app | Nothing about a person |

**Why not hash the address too?** For the limit it would be enough. But the job needs the address for sending, and a hash of an address is easy to reverse by trying known ones. It would hide little and cost the sending.

**Why no salt for the links?** A salt protects against lists of hashes of likely values. 32 random bytes aren't likely values, and with a salt the row couldn't be found by its hash.

## How long data is kept
A row lives 7 days in the product, and at most 30 more days in nightly copies. So after about 37 days nothing of a request is left in the database or its nightly copies. Two other places can hold rows within these 37 days. An image of the disk, made before an update of the server, lives 7 days, so its rows are at most about 14 days old (B10). The file for a person who asked for a copy lives 30 days, so its rows are at most about 37 days old (B9). Three things stay longer. Rows that were set aside on purpose as proof, after a leak or for an authority, stay for at most 12 months (B9). The record of what people type on the server can hold an address that was searched for, for 180 days (B22). And the access log keeps the time, path and network address of the call for 180 days, without the email address or the account (B18).

```mermaid
flowchart LR
  accTitle: After 37 days no nightly copy of a request is left
  a[Request<br/>row is written]:::service --> b[60 minutes<br/>the link ends]:::waiting
  b --> c[7 days<br/>the job deletes the row]:::service
  c --> d[Nightly copies<br/>30 days more]:::waiting
  d --> e[Day 37<br/>last copy is gone]:::good
```

| Data | In the product | After that | Reason | What deletes it |
| --- | --- | --- | --- | --- |
| `password_link` | 7 days from `requested_at` | 30 days in nightly copies | 60 minutes are needed for the link. The rest is for questions such as "I got no email" | The email job, once an hour |
| `password_email` | As its link: 7 days from the request | 30 days in nightly copies | As above, and failures have to outlive a weekend | The foreign key, together with the link |
| `account`: `session_version` | As long as the account | 30 days in nightly copies | It has to outlast every login | Deleting the account |
| Counting lines of the reset in the log | 180 days in CloudWatch | Nothing | Finding attacks and faults, and counting how many people finish or get stuck. They hold nothing about a person | A rule of CloudWatch (B18) |
| Access log of the web server, with network addresses | 180 days in CloudWatch | Nothing | Clearing up an attack, and seeing how long calls take. In India, a rule on keeping logs for 180 days may count here; to be confirmed (D4) | A rule of CloudWatch (B18) |
| Record of what people type on the server | 180 days | Nothing | Tracing every look at real data. It can hold an address or an account number that stood in a statement | The time set for the record (B22) |
| Record of who read, wrote or deleted a file in the second AWS account, and of each use of a main login | 180 days in a bucket of its own in the second AWS account | Nothing | Noticing that a nightly copy was stolen. It names the login, the time and the file, and holds nothing about a person who uses the app | A rule of that bucket (B25) |
| List of erasures: date and account number | 30 days in the folder `erasures/` of the second AWS account | Nothing | To erase a person again after a copy was loaded. As long as the copies live, and no longer | A rule of the bucket (B9) |
| Nightly copies | 30 days | Nothing | A fault that is noticed late can still be repaired | A rule of the bucket (B9) |
| Image of the disk, made before an update of the server | 7 days | Nothing | Going back if the update fails. The nightly copies of the same day stay longer, so the image doesn't change the 37 days | Whoever runs the app, by the written steps (B10) |
| File with the rows of a person who asked for a copy of their data | 30 days in the folder `requests/` of the second AWS account | Nothing | The rows could be deleted before it is clear who asks. 30 days is also the longest time for the answer (D4) | A rule of the bucket (B9) |
| Proof set aside after a leak, or for a request from an authority | Until the case is closed, at most 12 months | Nothing | Without it nobody could show later what happened. It stays longer than the rows, because a case can take months | The client's management, by hand (B9) |
| The email itself | In the mailbox of the person, as long as they like | Out of our reach | It is theirs | The person |

```sql
delete from password_link where requested_at < :now_minus_7_days;
```

**How one sees that it worked:** each minute the job writes the age of the oldest row. Above 8 days an alarm goes off (B7, B8). All times are suggestions that the data protection adviser confirms (D4).

## Erasure, correction and copies
Deleting the account removes every row of the reset that belongs to it. One thing has to be done by hand: rows with the address of the person but without an account.

| Table or place | When a person is erased | When a customer leaves |
| --- | --- | --- |
| `account` | The row is deleted or made anonymous, as the app does today. The code map doesn't describe it | The accounts of its staff and admins are deleted. Those of visitors stay, because they aren't tied to one organization |
| `password_link` | Rows with this account go by the foreign key, rows with only the address by the statement below | Goes with the accounts, and otherwise after 7 days |
| `password_email` | Goes with the link, and with the account of the recipient | Goes with the accounts, and otherwise after 7 days |
| Logs | The lines of the reset hold nothing about the person. Network addresses stay until 180 days are over, and so does the record of what was typed for the erasure, with the address in it (B22) | The same |
| Nightly copies, and a file in `requests/` if the person asked for a copy before | Stay until 30 days are over. The erasure is noted, and repeated if a nightly copy is loaded (B10) | The same |
| Mailboxes of admins | A notice with the name of a staff member stays there. The organization decides about it | It is the organization's own |

"Customer" in the last column means an organization, such as a hospital.

**The steps for an erasure** are done by whoever runs the app, with the login `smartqueue_migrate`:

1. Make sure that the request comes from the person, for example with an email from the address of the account.
2. Give back or close an open token, as the app does today.
3. Delete the rows with the address, then the account:

```sql
delete from password_link where email = :address or account_id = :account_id;
```

4. Count: both tables have no row left with this account or address.
5. Note the date and the number of the account on the list of erasures, and answer the person. The list is the folder `erasures/` in the second AWS account, with one small file for each erasure (B9). The account number stands inside the file and not in its name, because the record of who read the copies keeps names of files for 180 days (B25). It lies there because it has to survive the loss of the database and of the server. A rule deletes each file after 30 days, when the last nightly copy with this person is gone too.

If the app makes an account anonymous instead of deleting it, the foreign key doesn't fire. Step 3 deletes the rows all the same. Notices that the person got as an admin are deleted with `delete from password_email where recipient_account_id = :account_id`.

**A correction** of an address changes the account. A link that was sent to the old address then stops working, because both addresses have to be equal. 

**A copy** for a person is the result of the three queries below, with a sentence that explains each column. The first one searches by the account and by the address, so that it also finds requests without an account. The query in "History of changes" isn't enough for this, because it looks for the account only.

```sql
-- Requests, links and emails of this person
select l.email, l.requested_at, l.used_at, e.kind, e.status, e.finished_at
  from password_link l
  left join password_email e on e.password_link_id = l.id
        and (e.recipient_account_id is null or e.recipient_account_id = :account_id)
 where l.account_id = :account_id or l.email = :address
 order by l.id, e.id;

-- Notices that this person got as an admin, without the name of the staff member
select e.kind, e.created_at, e.status, e.finished_at
  from password_email e
 where e.recipient_account_id = :account_id and e.kind = 'ADMIN_NOTICE'
 order by e.id;

-- The login number. It goes up with each reset and also by hand, so it proves no reset
select session_version from account where id = :account_id;
```

The first query leaves out which admins got a notice, because that is data about other people. The first two run with `smartqueue_read`. The third needs `smartqueue_migrate`, because `smartqueue_read` can't read the account table. The rows of the first two disappear after 7 days, while the login number stays as long as the account.

What has to stay: tokens and ratings for the numbers of the organization. They belong to the existing app, and this release doesn't touch them.

## Indexes
An index is only made for a query that runs often or has to be fast, and each one has to name its query. The two tables together have seven: four come with a key or a unique rule, and three are made for a query.

| Index | Table and columns | Serves | Why this order of columns |
| --- | --- | --- | --- |
| Key | `password_link (id)` | Foreign key of `password_email` | One column |
| Limit | `password_link (email, requested_at)` | `request`: count the last 60 minutes of one address | The address is exact, the time is a range. So at most a few rows are read |
| Newest link | `password_link (account_id, id)` | `check` and `complete`: is there a newer link? Also deleting with an account | The account is exact, and the highest `id` stands at the end |
| Hash | `password_link (token_hash)`, unique | `check` and `complete`: find the link | One column |
| Key and one notice each | `password_email (id)`, and unique `(password_link_id, kind, recipient_account_id)` | No notice twice. Deleting with a link | The link comes first, so that the deletion finds its emails |
| Waiting | `password_email (status, id)` | The job: what waits, in which order? | `status` is exact, so only the few waiting rows are read. Putting notices before links is a sort of these few rows, and `id` gives the order inside each group |

```sql
create index password_link_limit   on password_link (email, requested_at);
create index password_link_newest  on password_link (account_id, id);
create index password_email_queue  on password_email (status, id);
```

**Left out on purpose:**

- `password_link (requested_at)` for the hourly deletion: it reads 140 to 420 rows once an hour, in under 1 ms. After a flood with 6 million rows it would read all of them in a few seconds, and nobody waits for it.
- `password_email (recipient_account_id)` for deleting an account: at most 840 rows are read, a few times a month.
- `account (session_version)`: it is always read through the key of the account.

## Size
The new tables stay under half a megabyte even after three years, because they lose as many rows as they gain. Nobody needs to plan disk space for them.

| Table | New rows a day | Bytes a row | After one year | After three years | Basis |
| --- | --- | --- | --- | --- | --- |
| `password_link` | 20, later 30 and 60 | 400 with indexes | 210 rows, 84 KB | 420 rows, 168 KB | 500 requests a month / 25 days (A5), 7 days kept |
| `password_email` | 40, later 60 and 120 | 250 with indexes | 420 rows, 105 KB | 840 rows, 210 KB | 20 links and 20 notices a day, 7 days kept |
| `account`, only the new column | About 8 new accounts | 4 more in each row | 7,500 rows, 30 KB | 15,000 rows, 60 KB | 2,500 new accounts in the first year / 300 days (A2) |

```text
password_link    28 row header + 8 id + 30 email + 8 + 8 + 65 hash + 8 = 155
                 indexes: 20 + 55 + 30 + 85 = 190      together 345, with room 400
password_email   28 + 8 + 13 + 8 + 8 + 8 + 8 + 8 = 89
                 indexes: 20 + 50 + 30 = 100           together 189, with room 250
After 3 years    168 + 210 + 60 = 438 KB
```

History adds nothing, as there is none. Updated rows leave old versions behind until PostgreSQL cleans up. With 40 emails a day and two changes each, that is 80 small rows.

**In a flood** of 10 requests a second, 864,000 rows a day come into each of the two tables: 864,000 x 650 bytes = 562 MB a day, and 3.9 GB in 7 days. The disk of 40 GB (A10) holds that. The alarm comes after 6 minutes at the latest (B8).

## Load and heavy queries
The only query of the reset that runs often is the check of the login number: 26 times a second at the busiest moment, and 78 after three years. It reads one row by its key.

| Query or job | How often | Rows it touches | May take | How it stays fast |
| --- | --- | --- | --- | --- |
| Login check: `session_version` of one account | 26 a second at the busiest moment, later 78 | 1 | 5 ms for the call, under 1 ms in the database | Key of `account`. The 15,000 rows fit into memory |
| Count for the limit | 20 a day | At most 5 | 5 ms | Index `(email, requested_at)`. Since a 6th request isn't saved, there are never more than 5 in the 60 minutes |
| Next email of the job | Every 5 seconds, 17,280 a day, plus once after each email | 1 to 20 that wait | 5 ms | Index `(status, id)`. Nearly always it finds nothing |
| Account for an address | 20 a day | 1 | 10 ms | The way in which the login finds an account |
| Does the link work? | About 60 a day: one `check`, and two looks in `complete` | At most 10 | 10 ms | Unique hash, then `(account_id, id)` |
| Transaction of a new password | 19 a day | At most 10 | 50 ms | The hash of the password is computed before it (B3) |
| Hourly deletion | 24 a day | 140 to 420 read, about 1 to 3 deleted | 100 ms | Few rows, because it runs every hour |

**Reads and writes of the reset at the busiest moment:** 26 reads a second for the login check, and far under 1 write a second. In the load test, 20 people save at once: 20 transactions of 50 ms one after the other, because of the queue lock, so 1 second. They overlap with the computing of the hashes, which also takes 1 second on two cores. This is why the last person waits about 1.05 seconds by our estimate (R11).

**What gets slow first** isn't in these tables. It would be the charts and busy hours of the admin screens over 1.4 GB of visits (A16). The reset adds nothing to them.

```sql
select id, kind, password_link_id, recipient_account_id
  from password_email
 where status = 'WAITING'
 order by case when kind = 'LINK' then 1 else 0 end, id
 limit 1;
```

## Splitting and archiving large tables
No table has to be split. The two new ones don't grow without end, since each row leaves after 7 days.

| Table | Split by | From which size | What happens with old parts |
| --- | --- | --- | --- |
| `password_link` | By day, on `requested_at` | 10 million rows, so about 1.4 million requests a day. We expect 60 | A whole day is dropped instead of deleting its rows |
| `password_email` | Together with its link | As above | As above |
| `account` | Not at all | One row for each person. Millions are no trouble for a key | Nothing |

If it were ever needed, it would cost no more than the pause of an ordinary release, about 2 minutes, and no rows would have to be moved. The release makes new tables beside the old ones and sends new requests there, while links in the old ones still work. After 7 days the old ones are empty, and a later release drops them. Nothing is archived: a record that is worth keeping belongs in the history of D5.

## Server and connections
PostgreSQL 16 runs on the same server as the app, with about 1 GB of memory (A10). At most 14 of its 100 connections are in use at one time.

```mermaid
flowchart TB
  accTitle: At most 14 of 97 usable connections are taken at one time
  accDescr: The migration connects only while the app is stopped.
  app[smart-queue<br/>1 copy, pool of 10]:::service --> db
  mig[Migration<br/>1, while the app is stopped]:::service --> db
  bak[Nightly copy<br/>2, at 02:00]:::service --> db
  ops([Whoever runs the app<br/>at most 2]):::people --> db
  db[(PostgreSQL 16<br/>100, of these 3 reserved)]
```

| Who connects | How many copies | Connections each | Together |
| --- | --- | --- | --- |
| smart-queue, with the email job inside | 1, since a second can't run | 10 in the pool, the standard value of Spring Boot | 10 |
| Migration | 1, while the app is stopped | 1 | 1 |
| Nightly copy | 1, at 02:00, or by hand before a release | 2: `pg_dump`, and the session that holds the snapshot and counts the rows (B9) | 2 |
| Whoever runs the app | At most 2 people | 1 | 2 |
| Most at one time: app, nightly copy and two people | As above | 10 + 2 + 2 | 14 of 97 |

The migration never adds to the 14, because it connects only while the app is stopped. Then at most 1 + 2 + 2 = 5 connections are open. 97 = 100 connections, the standard value, minus 3 that PostgreSQL keeps for its administrator. The waiting-time service gets its figures from the app and, as far as we know, has no connection of its own. M1 checks that.

The pool has room: 26 calls a second x 20 ms in the database = 0.5 connections in use, and 1.6 after three years. The danger is another one. If ten threads each held a connection and waited for the queue lock, the thread with the lock would get none. So no thread holds a connection while it waits for a lock (B4). In Spring Boot, the setting `spring.jpa.open-in-view` has to be looked at for this, because it can keep a connection for a whole call.

| Setting | Value | Reason |
| --- | --- | --- |
| `statement_timeout` for `smartqueue_app` | 30 seconds (B16) | A lost query mustn't block a connection for ever. Long enough for the charts of today |
| `idle_in_transaction_session_timeout` for `smartqueue_app` | 60 seconds (B16) | A forgotten transaction would keep the lock on an account |
| `lock_timeout` for `smartqueue_migrate` | 5 seconds (B16) | A migration gives up instead of queueing in front of everybody |
| Time limit of the two new transactions | 5 seconds, in the app (B4) | Shorter than the general limit, because counters wait for the queue lock |
| `log_min_duration_statement` | 500 ms (B16) | Shows slow queries |
| `log_parameter_max_length` | 0 (B16) | Otherwise a slow query would write the address or the hash into the log |
| `log_error_verbosity` | `terse` (B16) | Otherwise an error about a double value would show that value |
| `password_encryption` | `scram-sha-256` | The passwords of the database logins are never stored readably. It is the standard value of version 16 |

If D3 is decided for a managed database, a db.t4g.small with 2 GB of memory takes its place. The other values stay.

## Caches and read copies
There is no cache and no read copy, and the reset doesn't need either. The value that is read most often, the login number, has to be right at once.

| What | Where | How old it may be | Thrown away when |
| --- | --- | --- | --- |
| Login number | Nowhere. It is read on every call | 0 seconds: REQ-8 says "at once" | Doesn't arise |
| Whether email is on | In the memory of the app, read at its start | Until the next start | The app restarts |
| Pages with a secret | Not in the browser either (B5) | 0 seconds | Doesn't arise |

The first cache would be one for the login number in the memory of the app, emptied by the reset itself. Since only one copy of the app runs, that would even be exact. It would be worth it at about 1,000 calls a second, which this app can't reach (A12).

## Changing the database
This release only adds things, so the old version of the app works with the changed database. The app stands still for about 2 minutes, because two copies can't run at once.

**The migrations of this release, in order:**

1. `session_version` in the account table. PostgreSQL 16 does that without rewriting the table, in well under a second.
2. `password_link`, with its two indexes.
3. `password_email`, with its index and the check rules (B23).

```sql
alter table account add column session_version integer default 0 not null;
```

Step 1 can go live with M1, and steps 2 and 3 go live with M4. Everybody who is logged in stays so, because a login without a number counts as 0.

**A change that would break the old version** is cut in two releases. The drawing shows it with an example that isn't planned: giving `session_version` another name.

```mermaid
flowchart LR
  accTitle: Going back works at every moment if a change is cut in two
  a[Add the new column<br/>copy the values]:::service --> b[First release<br/>writes both, reads old]:::service
  b --> c[Wait two weeks<br/>going back is possible]:::waiting
  c --> d[Later release<br/>uses only the new one]:::service
  d --> e[Drop the old column<br/>after two more weeks]:::good
```

| Change | First release | Later release |
| --- | --- | --- |
| Add a column or a table, as now | Add it with a default, or empty | Nothing |
| Rename a column | Add the new one, write both | Read the new one, then drop the old one |
| Make an empty column required | Write it always, and fill old rows | Add the rule "not empty". In the two new tables, waiting 7 days fills them by itself |
| Take away a value, such as a `status` | Stop writing it | Change the check rule, when no row has the value any more |
| Drop the two new tables | Switch email off, take out the calls | Drop them. `session_version` stays as long as the login check uses it |

| Kind of change | Who approves | How it is undone |
| --- | --- | --- |
| Adds something | Second developer, then the client's management with the release | Not at all: it stays and does no harm |
| Changes values | The same, and a nightly copy is made by hand just before | A second migration that was tried beforehand, or the copy |
| Drops something | The same, at least two weeks after the last use | Only from a nightly copy |
| A repair of data by hand in production, such as copying a deleted row back. The written steps of B10 for ending logins and for a whole recovery aren't repairs in this sense | Client's management, for one statement that a second person has read | The statement runs in a transaction. The number of rows is compared before it is saved |

## Backup and getting data back
Every night at 02:00 the whole database is copied to a second AWS account in Hyderabad, and the copy stays for 30 days (B9). So at most 24 hours are lost. Nothing of this is known to exist today.

| What | How | How often | Kept for | Where |
| --- | --- | --- | --- | --- |
| The whole database | `pg_dump` as `smartqueue_backup`, packed and encrypted. Beside it lies a list with the number of rows in each table at the same moment. People go on working | Every night at 02:00, and before each release | 30 days | Bucket in the second AWS account, region Hyderabad. The app server can write, but not read, change or delete |
| List of erasures | One small file for each, with the date and the account number (B10) | With every erasure | 30 days | Folder `erasures/` in the same bucket |
| Set-up of the server and settings | Files in the repository, without secrets | With every change | As long as the repository | GitHub |
| Secrets | AWS Secrets Manager (B21) | With every change | As long as they count | Region Mumbai. After the loss of the region they are made new |

The list of rows is right only if it shows the same moment as the copy. So a second session counts in a snapshot that it shares with `pg_dump`, and stays open until the copy is finished:

```text
session 1   begin isolation level repeatable read;
            select pg_export_snapshot();        -- gives the name of the snapshot
            select count(*) from ...;           -- once for each table
session 2   pg_dump --snapshot=<name> ...       -- while session 1 is still open
session 1   commit;
```

Look at the fourth step of a recovery: nobody gets in before the old logins are ended and the erased people are erased again.

```mermaid
flowchart LR
  accTitle: Logins are ended before anybody can use the restored data
  a[Alarm, a person looks<br/>30 minutes]:::bad --> b[Set up an empty<br/>database, 30 minutes]:::service
  b --> c[Load the copy<br/>20 minutes]:::service
  c --> d[End logins, empty links<br/>repeat erasures, 10 minutes]:::entry
  d --> e[Compare counts, try<br/>25 minutes]:::waiting
  e --> f[Open the app<br/>5 minutes]:::good
```

Whoever runs the app does all of these steps. Together they take 30 + 30 + 20 + 10 + 25 + 5 = 120 minutes by our estimate, and we promise 4 hours until it was practised. The first 30 minutes are 5 until the alarm "The job is silent" and 25 for looking and deciding.

| What was lost | How it comes back | Takes | Practised |
| --- | --- | --- | --- |
| One row | Load the copy into a second database on the server, copy the row after a yes from the client's management ("Changing the database"), compare the count, and drop the second database the same day (B10) | 2 hours | Once a year |
| One table | The same, with `pg_restore --table`. Then look whether its foreign keys still fit | 2 hours | With the whole database |
| One organization | The same, with a statement for each table. The existing tables have to be known for this, so the steps are written in M3 | 4 hours, estimated | Not yet |
| Everything | The steps of the drawing | 4 hours | Once in M3, then twice a year |
| `password_link` and `password_email` alone | They don't come back. They are emptied, or made again empty with the SQL of the migration, and people ask for a new link (B10). Notices that hadn't gone out are lost, and so is the history of the last 7 days, except for what the nightly copies still show | 5 minutes | With the whole database |

**Before the app opens** on a restored database, whoever runs the app carries out three things (B10):

```sql
update account set session_version = session_version + 1000;
delete from password_link;
```

Third, the erasures on the list of the last 30 days that are younger than the copy are done again. The list is read from the folder `erasures/` (B9). Without the first statement, a login that was ended during the day could match the older number of the copy. People who changed their password after 02:00 have the old one again. They can't be told one by one, because that list is lost too. So the login page or the organizations tell everybody.

**Comparing the counts** means: each table has as many rows as the list beside the copy says (B9). Two tables differ on purpose, `password_link` and `password_email`, because they were emptied. `account` may have fewer rows, by the number of erasures that were done again, and so may existing tables whose rows hang on these accounts. What was added after 02:00 is lost, so nothing can be compared with it.

**Why not a copy every hour?** It would cost little, but it wouldn't save the queue of the day. That queue changes every minute: in a copy that is an hour old, people wait who were served long ago, and others are missing. The counters would have to sort it out by hand, as they do after the copy of 02:00. That one holds no open tokens of the day before, because the app already cancels all open tokens at midnight (code map, "Tokens"). The real step up is the managed database, which can go back to any minute (D3).

## Who can reach the database
Four logins do the work, and each can do only its job (B16). The administrator login `postgres`, which every PostgreSQL has, is used only to make these four and to change the settings of the server. Their passwords lie in AWS Secrets Manager, in two secrets: one that the server may read, and one for people only (B21). The database has no port that is open to the internet (B17).

| Login | Used by | May | May not |
| --- | --- | --- | --- |
| `smartqueue_app` | The app, with the email job | Read, add, change and delete rows | Make, change or drop tables. Make logins |
| `smartqueue_migrate` | A release, and whoever runs the app for the written steps (B10) | Everything in this one database | Reach other databases, make logins |
| `smartqueue_backup` | The nightly copy | Read everything | Change anything |
| `smartqueue_read` | Whoever runs the app, when looking for a failure | Read `password_email`, and `password_link` without the hash | Read `token_hash` or the account table, change anything |
| `postgres` | Whoever runs the app, at the set-up and for settings of the server | Everything | Be used by the app, by a release or for daily work. That is a rule, and the record of access shows who broke it (B22) |

```sql
-- PostgreSQL only. H2 on a developer's computer has one login.
grant select, insert, update, delete on all tables in schema public to smartqueue_app;
grant usage on all sequences in schema public to smartqueue_app;
alter default privileges for role smartqueue_migrate in schema public
  grant select, insert, update, delete on tables to smartqueue_app;
alter default privileges for role smartqueue_migrate in schema public
  grant usage on sequences to smartqueue_app;

grant pg_read_all_data to smartqueue_backup;

grant usage on schema public to smartqueue_read;
grant select on password_email to smartqueue_read;
grant select (id, email, requested_at, account_id, used_at)
  on password_link to smartqueue_read;

alter role smartqueue_app     set statement_timeout = '30s';
alter role smartqueue_app     set idle_in_transaction_session_timeout = '60s';
alter role smartqueue_migrate set lock_timeout = '5s';
alter system set log_min_duration_statement = '500ms';
alter system set log_parameter_max_length = 0;
alter system set log_error_verbosity = 'terse';
```

`smartqueue_migrate` owns the tables. If the app creates its tables by itself at the start, as Spring Boot can, that has to be switched off in production. M1 checks it (R9).

| Threat | Answer here |
| --- | --- |
| Somebody puts SQL into the address field | Every value is a parameter of a prepared statement. The address is checked for its form first. A test sends quotation marks and semicolons |
| The app is taken over | `smartqueue_app` can't drop tables or read the copies. But it can read and change all rows: this is the largest remaining danger |
| Somebody steals a nightly copy | It is encrypted, and lies in another account. Inside, links and passwords are hashes: no link can be used, but weak passwords could be guessed by trying. Each read of a copy is recorded, and the client's management sees it in the monthly list (B25) |
| Somebody deletes or encrypts the database for ransom | The server can't touch the copies, so the last one is at most 24 hours old |
| A person with access looks up who visits a hospital | `smartqueue_read` shows only the addresses of the last 7 days. Whoever runs the app can also open the nightly copies, which reach back about 37 days. Each access is given for a reason. Work on the server is recorded (B22), and so is each read of a copy (B25) |
| The password of a login gets out | The port can't be reached from outside. The password is changed in PostgreSQL and in AWS Secrets Manager (B21). If it is that of `smartqueue_app`, the app is restarted |
| Somebody fills the disk with requests | Alarm after 6 minutes at the latest (B8). 10 requests a second need 562 MB a day, so there is time |
| The log shows addresses | Parameters and values are kept out of the log by two settings |

## Reports and data for others
Nothing is exported, and no report of the app uses the new tables. Whoever runs the app takes two figures a week from the database for the measures after the start, and looks at the reasons of failed emails. All three queries run with the login `smartqueue_read`.

```sql
-- Emails of the last 7 days, by kind and state
select kind, status, count(*) from password_email group by kind, status;

-- Middle time from the request to the new password (PostgreSQL only)
select percentile_cont(0.5) within group (order by used_at - requested_at)
  from password_link where used_at is not null;

-- Failed emails with time and reason, newest first
select id, kind, created_at, finished_at, failure_reason
  from password_email
 where status = 'FAILED'
 order by id desc;
```

All three read fewer than 1,000 rows and take a few milliseconds, so they slow nothing down. The shares of people who finish and who get stuck are counted from the log, not from these tables. The first of them is taken once a month.

Addresses, account numbers and hashes of these tables must not leave the database, apart from the emails of the reset themselves and these cases:

- **An answer to the person themselves,** without the hash ("Erasure, correction and copies"). The rows for it lie for 30 days in the folder `requests/` of the second AWS account (B9).
- **The nightly copy,** encrypted, in the second AWS account (B9). An image of the disk and the day of a practised recovery belong here too.
- **The list of erasures:** the date and the account number of each erased person, for 30 days in the folder `erasures/` of the second AWS account (B9). It has to lie outside the database, because it is needed when the database is lost.
- **The record of access:** it keeps what a person types on the server for 180 days, and so an address or an account number that stands in a statement (B22).
- **Proof after a leak:** both tables are copied to the second account before they are emptied (B10).
- **A request from an authority** that the client's management has checked, and only the rows that were asked for.

"Data protection and security" has the steps for the last two. An organization that asks "which of our staff reset their password?" gets no list: its admins have the notices.

## Looking after it
The regular looks take about a quarter of an hour a week by our estimate. The monthly update and the two practised recoveries a year come on top. Nearly all of it belongs to whoever runs the app, since there is no separate person for databases. The development team reads one list each month, and PostgreSQL cleans up by itself.

| Task | How often | Who | With what |
| --- | --- | --- | --- |
| Look at failed emails and their reasons | Once a week, in the first week every morning | Whoever runs the app | `smartqueue_read`, the query "Failed emails with time and reason" in "Reports and data for others" |
| Look whether the newest copy is there, and how large it is | Once a week | Whoever runs the app | List of the bucket. Much smaller than the last one is a warning |
| Bring back a copy on the test installation | Twice a year | Whoever runs the app. The development team helps with the steps and doesn't see the data (B11) | The written steps (B10) |
| Update PostgreSQL within version 16 | Once a month. For a hole that is High within 7 days, for a Critical one within 2 | Whoever runs the app | Test installation first |
| Look at slow queries and the size of tables | Once a month | Whoever runs the app takes the list out of production, and the development team reads it. So no developer needs access for this | Log of slow queries of `smartqueue_app`, which holds no values, and `pg_total_relation_size` |
| Change the passwords of the logins | Once a year, and when somebody leaves who knew one | Whoever runs the app | `alter role`, and then the new value in AWS Secrets Manager, where all of them lie (B21). For `smartqueue_app`, the app is restarted outside opening hours |
| Clean up old versions of rows | By itself | PostgreSQL (autovacuum, standard values) | Nothing to do |
| Look whether each erasure of the last 30 days has its file on the list. Without it, the person would come back with a loaded copy | Once a month | Whoever runs the app | Folder `erasures/` (B9), against the requests that the client's management has answered. Old files go by themselves |

| Value | Warning at | Alarm at | First step |
| --- | --- | --- | --- |
| Age of the oldest waiting email | 60 seconds | 120 seconds | Look whether the mail server is slow or the job hangs |
| Failed emails | 1 in a week | 5 in 10 minutes | Read `failure_reason` |
| Age of the oldest row in `password_link` | 7 days and 2 hours | 8 days | Look for errors of the hourly deletion |
| Disk in use | 80% | 90% | Find the largest table, look for a flood |
| Age of the newest copy | 25 hours | 26 hours | Make a copy by hand |

A warning is seen in the weekly look. Only an alarm sends a message (B8).

## Risks and open points
The data itself is small and short-lived. The risks lie in going back, and in what we don't know about the existing tables. The numbers are those of the solution design.

| No | Risk or open point | Severity | What we do about it | Owner |
| --- | --- | --- | --- | --- |
| R8 | After a nightly copy was loaded or the old version started, ended logins work again | High | Written steps end all logins before the app opens (B10). Practised twice a year | Whoever runs the app |
| R9 | The code differs from what the design assumes, for example in how a login is kept, and the work grows | Medium | M1 starts with a look at the code against A6, A7 and A11, and reports before anything is built | Development team |
| R10 | After 37 days at the latest, nobody can tell any more who reset a password, unless the rows were set aside as proof in time: the rows live 7 days, and nightly copies hold them for up to 30 more | Medium | D5 asks for a lasting history. Until then, the emails to owners and admins are the only lasting trace | Client's management |
| R13 | A lost database loses up to 24 hours of work, because copies are made at night | Medium | D3 offers a managed database that can go back to any minute | Client's management |
| R16 | The migration works in H2 but fails in PostgreSQL | Low | Each change runs it on both (B12) | Development team |

**To be looked at in M1:** the name and key of the account table, how an address is compared at login, whether the app makes its tables by itself, whether deleting an account really deletes the row, and which tool runs the migrations.

## Words used
These are the terms of this document that somebody from another field may not know.

| Term | Meaning |
| --- | --- |
| Hash | A fingerprint of a value. It can be compared, but not turned back |
| Salt | A random addition before hashing, so that equal passwords get different hashes |
| Foreign key | A rule that a row belongs to an existing row of another table. Here it also deletes the row together with the other one |
| Index | A sorted list beside a table, with which the database finds rows without reading all of them |
| Transaction | Several changes that are saved together or not at all |
| Migration | A step that changes the structure of the database at a release |
| Pool | The connections that the app keeps open and shares out |
| Nightly copy | The file that `pg_dump` makes at 02:00. It holds the whole database as it was at that moment |
| H2 | A small database inside the app, used only for development |
| `timestamptz` | A point in time that is the same everywhere, whatever the time zone |
| Row-level security | A rule in PostgreSQL that hides rows from a login |
