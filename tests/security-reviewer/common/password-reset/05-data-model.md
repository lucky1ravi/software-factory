# Data: Choose a new password by yourself

## Tables
### account (changed)
The code map doesn't name this table. It's the one that holds the logins of customers, staff and admins.

| Column | Type | Rules |
| --- | --- | --- |
| session_version | integer | Not empty, starts at 0. Goes up by 1 at each reset. A login remembers the number it started with, and is refused when the numbers differ. A login without a number counts as 0 |

### password_link (new)
One row for each request within the limit, also for an address without an account.

| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key, goes up. The highest one with a `token_hash` is the newest link of an account |
| email | varchar(254) | Not empty. Trimmed and in lower case |
| requested_at | timestamptz | Not empty. The 60 minutes start here |
| account_id | Same as the account's key | Empty until the job finds an active account. Points to the account, and the row is deleted with it |
| token_hash | varchar(64) | SHA-256 of the secret in the link. Unique. Empty if no link was made |
| used_at | timestamptz | Empty until a password was changed with it |

Indexes: `email, requested_at` for the limit, and `account_id, id` for the newest link.

### password_email (new)
One row for each email to handle. It also is the record of failures.

| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key |
| kind | varchar(20) | LINK, OWNER_NOTICE or ADMIN_NOTICE |
| password_link_id | bigint | Not empty. Points to `password_link`, and the row is deleted with it. Leads to the account whose password was changed |
| recipient_account_id | Same as the account's key | The owner or the admin. Empty for LINK, which goes to the address in `password_link`. The row is deleted with the account |
| created_at | timestamptz | Not empty |
| status | varchar(20) | WAITING, SENDING, SENT, FAILED, or NOT_NEEDED when there's no active account |
| finished_at | timestamptz | When it was sent or failed |
| failure_reason | varchar(200) | Only for FAILED. Never holds the link or an address |

Unique: `password_link_id, kind, recipient_account_id` for notices, so nobody gets the same one twice. Index: `status, id` for the job.

## Migration
1. Add `session_version` to the account table, with 0 as its default. The old version ignores it, and new accounts that it saves get 0.
2. Create `password_link`. The old version doesn't know the table, so nothing changes for it.
3. Create `password_email`. The old version doesn't know this table either.

Everyone who is logged in stays logged in, because a login without a number counts as 0. The steps must also work in H2, for development.

## Going back
The old version works with the new column and tables, and nothing has to be deleted. New passwords stay valid. Links that were already sent stop working, because their page is gone.

The old version doesn't check the login number. If logins survive a restart of the app, end all of them when going back. Otherwise a login that was ended by a reset would work again.

## Personal data
- The email address that someone typed, and when, even if it has no account. Deleted after 7 days.
- Who changed a password with a link, and when. Deleted after 7 days.
- Which emails were sent to whom, and which failed. Deleted after 7 days. The log keeps failures as long as the installation keeps its logs, without an address or a link.
- The new password is stored only as a hash, in the same way as today. The secret in a link is stored only as a hash too.

The email job deletes old rows once an hour.
